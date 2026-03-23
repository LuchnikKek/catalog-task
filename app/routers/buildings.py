from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.deps import get_db, verify_api_key

router = APIRouter(prefix="/buildings", tags=["Buildings"])


@router.get(
    "/",
    response_model=list[schemas.BuildingOut],
    dependencies=[Depends(verify_api_key)],
)
def list_buildings(db: Session = Depends(get_db)):
    return db.query(models.Building).all()


@router.post(
    "/",
    response_model=schemas.BuildingOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
def create_building(payload: schemas.BuildingCreate, db: Session = Depends(get_db)):
    building = models.Building(**payload.model_dump())
    db.add(building)
    db.commit()
    db.refresh(building)
    return building
