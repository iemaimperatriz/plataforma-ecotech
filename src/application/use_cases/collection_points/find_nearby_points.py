from __future__ import annotations

from math import asin, cos, radians, sin, sqrt

from src.domain.entities.nearby_collection_point import NearbyCollectionPoint


class FindNearbyCollectionPointsUseCase:
    def __init__(self, collection_point_reader):
        self.collection_point_reader = collection_point_reader

    @staticmethod
    def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        earth_radius_km = 6371
        dlat = radians(lat2 - lat1)
        dlon = radians(lon2 - lon1)
        a = (
            sin(dlat / 2) ** 2
            + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
        )
        c = 2 * asin(sqrt(a))
        return earth_radius_km * c

    def execute(self, user_latitude: float, user_longitude: float, limit: int = 20):
        points = self.collection_point_reader.list_active_with_coordinates()
        mapped_points = []
        for point in points:
            distance_km = self._haversine_km(
                user_latitude,
                user_longitude,
                point.latitude,
                point.longitude,
            )
            mapped_points.append(
                NearbyCollectionPoint(
                    id=point.id,
                    name=point.name,
                    address=point.address,
                    latitude=point.latitude,
                    longitude=point.longitude,
                    distance_km=round(distance_km, 2),
                )
            )

        mapped_points.sort(key=lambda item: item.distance_km)
        return mapped_points[:limit]
