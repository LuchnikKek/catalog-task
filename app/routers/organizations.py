import logging
import math
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload

from app import models, schemas
from app.deps import get_db, verify_api_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/organizations", tags=["Organizations"])


def _base_query(db: Session):
    return db.query(models.Organization).options(
        selectinload(models.Organization.building),
        selectinload(models.Organization.phones),
        selectinload(models.Organization.activities).selectinload(
            models.Activity.children
        ),
    )


def _collect_activity_ids(db: Session, root_id: int) -> list[int]:
    """Recursively collect IDs of the activity subtree (BFS)."""
    ids: list[int] = []
    queue: list[int] = [root_id]
    while queue:
        current = queue.pop()
        ids.append(current)
        children = (
            db.query(models.Activity.id)
            .filter(models.Activity.parent_id == current)
            .all()
        )
        queue.extend(c.id for c in children)
    return ids


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.asin(math.sqrt(a))


# ----------------------------------------------------------------
# Endpoints
# ----------------------------------------------------------------


@router.get(
    "/building/{building_id}",
    response_model=list[schemas.OrganizationOut],
    summary="Список организаций в здании",
    dependencies=[Depends(verify_api_key)],
)
def orgs_by_building(building_id: int, db: Session = Depends(get_db)):
    """Все организации, находящиеся в указанном здании."""
    return _base_query(db).filter(models.Organization.building_id == building_id).all()


@router.get(
    "/activity/{activity_id}",
    response_model=list[schemas.OrganizationOut],
    summary="Список организаций по виду деятельности (с рекурсией)",
    dependencies=[Depends(verify_api_key)],
)
def orgs_by_activity(
    activity_id: int,
    recursive: bool = Query(True, description="Включить дочерние виды деятельности"),
    db: Session = Depends(get_db),
):
    """
    Возвращает организации, связанные с указанным видом деятельности.
    При recursive=true включаются все вложенные виды деятельности.
    """
    if recursive:
        ids = _collect_activity_ids(db, activity_id)
    else:
        ids = [activity_id]

    return (
        _base_query(db)
        .join(models.Organization.activities)
        .filter(models.Activity.id.in_(ids))
        .distinct()
        .all()
    )


@router.get(
    "/nearby",
    response_model=list[schemas.OrganizationOut],
    summary="Организации в радиусе или прямоугольной области",
    dependencies=[Depends(verify_api_key)],
)
def orgs_nearby(
    lat: float = Query(..., description="Широта центральной точки"),
    lon: float = Query(..., description="Долгота центральной точки"),
    radius_km: Optional[float] = Query(None, description="Радиус поиска (км)"),
    lat_min: Optional[float] = Query(
        None, description="Минимальная широта прямоугольника"
    ),
    lat_max: Optional[float] = Query(
        None, description="Максимальная широта прямоугольника"
    ),
    lon_min: Optional[float] = Query(
        None, description="Минимальная долгота прямоугольника"
    ),
    lon_max: Optional[float] = Query(
        None, description="Максимальная долгота прямоугольника"
    ),
    db: Session = Depends(get_db),
):
    """
    Поиск организаций по географии.
    **Режим 1** — радиус: `lat`, `lon`, `radius_km`.
    **Режим 2** — прямоугольник: `lat`, `lon`, `lat_min`, `lat_max`, `lon_min`, `lon_max`.
    """
    if radius_km is None and any(
        p is None for p in [lat_min, lat_max, lon_min, lon_max]
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Укажите radius_km ИЛИ все четыре параметра прямоугольника (lat_min/lat_max/lon_min/lon_max).",
        )

    buildings = db.query(models.Building).all()

    if radius_km is not None:
        building_ids = [
            b.id
            for b in buildings
            if _haversine_km(lat, lon, b.latitude, b.longitude) <= radius_km
        ]
    else:
        building_ids = [
            b.id
            for b in buildings
            if lat_min <= b.latitude <= lat_max and lon_min <= b.longitude <= lon_max
        ]

    if not building_ids:
        return []

    return (
        _base_query(db).filter(models.Organization.building_id.in_(building_ids)).all()
    )


@router.get(
    "/search",
    response_model=list[schemas.OrganizationOut],
    summary="Поиск организации по названию",
    dependencies=[Depends(verify_api_key)],
)
def search_by_name(
    q: str = Query(..., min_length=1, description="Подстрока для поиска в названии"),
    db: Session = Depends(get_db),
):
    logger.info("got query: %s", q)
    return (
        _base_query(db)
        .filter(func.lower(models.Organization.name).contains(q.lower()))
        .all()
    )


@router.get(
    "/{org_id}",
    response_model=schemas.OrganizationOut,
    summary="Информация об организации по ID",
    dependencies=[Depends(verify_api_key)],
)
def get_organization(org_id: int, db: Session = Depends(get_db)):
    org = _base_query(db).filter(models.Organization.id == org_id).first()
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Organization not found"
        )
    return org


@router.post(
    "/",
    response_model=schemas.OrganizationOut,
    status_code=status.HTTP_201_CREATED,
    summary="Создать организацию",
    dependencies=[Depends(verify_api_key)],
)
def create_organization(
    payload: schemas.OrganizationCreate, db: Session = Depends(get_db)
):
    activities = (
        db.query(models.Activity)
        .filter(models.Activity.id.in_(payload.activity_ids))
        .all()
    )
    org = models.Organization(name=payload.name, building_id=payload.building_id)
    org.phones = [models.Phone(number=n) for n in payload.phones]
    org.activities = activities
    db.add(org)
    db.commit()
    db.refresh(org)
    return _base_query(db).filter(models.Organization.id == org.id).first()
