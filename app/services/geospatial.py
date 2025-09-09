from __future__ import annotations

import math
from typing import Iterable, Tuple


EARTH_RADIUS_KM = 6371.0088


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Считает расстояние между двумя точками на Земле по сфере (км)."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def bbox_from_point(lat: float, lon: float, radius_km: float) -> Tuple[float, float, float, float]:
    """Грубый bbox вокруг точки для заданного радиуса (км), чтобы быстро отсечь лишнее."""
    delta_lat = (radius_km / EARTH_RADIUS_KM) * (180 / math.pi)
    delta_lon = (radius_km / (EARTH_RADIUS_KM * math.cos(math.radians(lat)))) * (180 / math.pi)

    return (lat - delta_lat, lat + delta_lat, lon - delta_lon, lon + delta_lon)
