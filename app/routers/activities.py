from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.deps import get_db, verify_api_key

router = APIRouter(prefix="/activities", tags=["Activities"])

MAX_DEPTH = 3


def _get_depth(db: Session, parent_id: int | None) -> int:
    """Return the depth of a node given its parent_id (root = 1)."""
    depth = 1
    current_id = parent_id
    while current_id is not None:
        parent = db.get(models.Activity, current_id)
        if parent is None:
            break
        depth += 1
        current_id = parent.parent_id
    return depth


@router.get(
    "/",
    response_model=list[schemas.ActivityOut],
    dependencies=[Depends(verify_api_key)],
)
def list_activities(db: Session = Depends(get_db)):
    """Return all root activities with nested children."""
    return db.query(models.Activity).filter(models.Activity.parent_id.is_(None)).all()


@router.post(
    "/",
    response_model=schemas.ActivityOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_api_key)],
)
def create_activity(payload: schemas.ActivityCreate, db: Session = Depends(get_db)):
    depth = _get_depth(db, payload.parent_id)
    if depth > MAX_DEPTH:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Maximum nesting depth is {MAX_DEPTH} levels.",
        )
    activity = models.Activity(**payload.model_dump())
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity
