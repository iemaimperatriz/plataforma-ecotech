from dataclasses import dataclass


@dataclass(frozen=True)
class GeoLocation:
    latitude: float
    longitude: float

    def as_tuple(self) -> tuple[float, float]:
        return (self.latitude, self.longitude)
