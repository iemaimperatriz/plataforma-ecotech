"""add environmental impact to items

Revision ID: a91e4d2f6c13
Revises: f12d4c8a9b77
Create Date: 2026-07-08 22:10:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "a91e4d2f6c13"
down_revision = "f12d4c8a9b77"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("items", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "environmental_impact",
                sa.Float(),
                nullable=False,
                server_default="0",
            )
        )


def downgrade():
    with op.batch_alter_table("items", schema=None) as batch_op:
        batch_op.drop_column("environmental_impact")
