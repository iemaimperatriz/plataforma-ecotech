from src.infrastructure.db.extensions import db
from src.infrastructure.db.models import Disposal, Item


class RegisterDisposalUseCase:
    def execute(
        self,
        *,
        user_id: int,
        item_id: int,
        collection_point_id: int,
        quantity: int,
        user_latitude: float | None,
        user_longitude: float | None,
    ) -> Disposal:
        item = Item.query.get_or_404(item_id)
        points_awarded = item.points * quantity

        disposal = Disposal(
            user_id=user_id,
            item_id=item_id,
            collection_point_id=collection_point_id,
            quantity=quantity,
            points_awarded=points_awarded,
            user_latitude=user_latitude,
            user_longitude=user_longitude,
        )
        db.session.add(disposal)
        db.session.commit()
        return disposal
