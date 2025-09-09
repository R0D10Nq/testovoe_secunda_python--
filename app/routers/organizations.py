from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session, selectinload

from app.core.security import require_api_key
from app.db.session import get_db
from app.models import Activity, Building, Organization
from app.schemas import OrganizationDetail, OrganizationListItem
from app.services.activities import get_activity_descendant_ids
from app.services.geospatial import bbox_from_point, haversine_km
from app.services.encoding import fix_cyrillic_mojibake, normalize_cyrillic_param

router = APIRouter(prefix="/organizations", tags=["Организации"], dependencies=[Depends(require_api_key)])


# роут по id держим ниже, чтобы не перехватывать статические пути вроде /nearby


@router.get("/", response_model=List[OrganizationListItem])
def list_organizations(
    request: Request,
    building_id: Optional[int] = Query(default=None, description="фильтр по id здания"),
    activity_id: Optional[int] = Query(default=None, description="фильтр по id вида деятельности"),
    activity_name: Optional[str] = Query(default=None, description="фильтр по названию вида деятельности точное совпадение без учета регистра"),
    include_descendants: bool = Query(default=True, description="включать потомков по дереву"),
    name: Optional[str] = Query(default=None, description="подстрока в названии без учета регистра"),
    db: Session = Depends(get_db),
):
    """Список организаций. Фильтры: здание, активность, подстрока имени. Регистр игнорим."""
    # Нормализуем кириллицу в query (чиним cp1251-месиво и т. п.)
    activity_name = normalize_cyrillic_param(request, "activity_name", activity_name)
    name = normalize_cyrillic_param(request, "name", name)

    q = db.query(Organization)

    if building_id is not None:
        q = q.filter(Organization.building_id == building_id)

    if activity_id is not None:
        if include_descendants:
            ids = get_activity_descendant_ids(db, activity_id)
            q = q.join(Organization.activities).filter(Activity.id.in_(ids))
        else:
            q = q.join(Organization.activities).filter(Activity.id == activity_id)

    if activity_name:
        # SQLite косит с ILIKE/NOCASE по кириллице, поэтому сравниваем на питоне по casefold
        target = activity_name.casefold()
        candidates = db.query(Activity).order_by(Activity.level.asc()).all()
        root = next((a for a in candidates if a.name.casefold() == target), None)
        if not root:
            return []
        if include_descendants:
            ids = get_activity_descendant_ids(db, root.id)
            q = q.join(Organization.activities).filter(Activity.id.in_(ids))
        else:
            q = q.join(Organization.activities).filter(Activity.id == root.id)

    records = q.distinct().all()
    if name:
        name_cf = name.casefold()
        records = [o for o in records if name_cf in (o.name or "").casefold()]

    # Сортируем по имени (без кейса), чтобы выдача не прыгала
    records.sort(key=lambda o: (o.name or "").casefold())
    return records


@router.get("/search", response_model=List[OrganizationListItem])
def search_by_name(request: Request, query: str = Query(..., description="подстрока для поиска в названиях организаций"), db: Session = Depends(get_db)):
    """Поиск по подстроке в названии. Если БД не справилась с кириллицей, подстрахуемся на питоне."""
    query = normalize_cyrillic_param(request, "query", query) or query
    like = f"%{query}%"
    orgs = db.query(Organization).filter(Organization.name.ilike(like)).order_by(Organization.name.asc()).all()
    if not orgs:
        # Подстраховка на питоне для кириллицы, если БД ничего не нашла
        all_orgs = db.query(Organization).all()
        q_cf = query.casefold()
        orgs = [o for o in all_orgs if q_cf in (o.name or "").casefold()]
        orgs.sort(key=lambda o: (o.name or "").casefold())
    return orgs


@router.get("/nearby", response_model=List[OrganizationListItem])
def organizations_nearby(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(..., gt=0),
    db: Session = Depends(get_db),
):
    """Организации рядом с точкой в заданном радиусе (км)."""
    # Сначала отсекаем прямоугольник, чтобы не считать расстояние каждому подряд
    min_lat, max_lat, min_lon, max_lon = bbox_from_point(lat, lon, radius_km)

    orgs = (
        db.query(Organization)
        .join(Organization.building)
        .filter(
            Building.latitude >= min_lat,
            Building.latitude <= max_lat,
            Building.longitude >= min_lon,
            Building.longitude <= max_lon,
        )
        .all()
    )

    # Финальная фильтрация по хаверсину
    result: list[Organization] = []
    for org in orgs:
        d = haversine_km(lat, lon, org.building.latitude, org.building.longitude)
        if d <= radius_km:
            result.append(org)

    # Сортируем по дистанции, потом по имени, чтобы было стабильно
    result.sort(key=lambda o: (haversine_km(lat, lon, o.building.latitude, o.building.longitude), o.name.lower()))
    return result


@router.get("/within-rectangle", response_model=List[OrganizationListItem])
def organizations_within_rectangle(
    min_lat: float = Query(..., ge=-90, le=90),
    max_lat: float = Query(..., ge=-90, le=90),
    min_lon: float = Query(..., ge=-180, le=180),
    max_lon: float = Query(..., ge=-180, le=180),
    db: Session = Depends(get_db),
):
    """Организации внутри указанного прямоугольника."""
    if min_lat > max_lat or min_lon > max_lon:
        raise HTTPException(status_code=400, detail="Кривые границы прямоугольника")

    orgs = (
        db.query(Organization)
        .join(Organization.building)
        .filter(
            Building.latitude >= min_lat,
            Building.latitude <= max_lat,
            Building.longitude >= min_lon,
            Building.longitude <= max_lon,
        )
        .order_by(Organization.name.asc())
        .all()
    )
    return orgs


@router.get("/{org_id}", response_model=OrganizationDetail)
def get_by_id(org_id: int, db: Session = Depends(get_db)):
    """Отдаем организацию по id."""
    org = (
        db.query(Organization)
        .options(
            selectinload(Organization.building),
            selectinload(Organization.phones),
            selectinload(Organization.activities),
        )
        .filter(Organization.id == org_id)
        .first()
    )
    if not org:
        raise HTTPException(status_code=404, detail="Организация не найдена")
    return org
