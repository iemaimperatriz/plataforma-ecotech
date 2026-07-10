from src.infrastructure.db.models import CollectionPoint


class SQLAlchemyCollectionPointRepository:
    def list_active_with_coordinates(self):
        return (
            CollectionPoint.query.filter_by(is_active=True)
            .order_by(CollectionPoint.name.asc())
            .all()
        )
