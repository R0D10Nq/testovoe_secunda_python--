from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import require_api_key
from app.db.session import get_db
from app.models import Building
from app.schemas import BuildingOut

router = APIRouter(prefix="/buildings", tags=["Здания"], dependencies=[Depends(require_api_key)])


@router.get("/", response_model=List[BuildingOut])
def list_buildings(db: Session = Depends(get_db)):
    """Список зданий, отсортированных по адресу."""
    return db.query(Building).order_by(Building.address.asc()).all()
