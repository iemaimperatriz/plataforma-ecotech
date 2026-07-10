from dataclasses import dataclass


@dataclass(frozen=True)
class NearbyCollectionPoint:
    id: int
    name: str
    address: str
    latitude: float
    longitude: float
    distance_km: float
