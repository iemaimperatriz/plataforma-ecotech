from typing import Protocol


class CollectionPointReader(Protocol):
    def list_active_with_coordinates(self):
        ...
