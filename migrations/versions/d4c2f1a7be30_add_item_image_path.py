"""add item image path

Revision ID: d4c2f1a7be30
Revises: a91e4d2f6c13
Create Date: 2026-07-08 22:40:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "d4c2f1a7be30"
down_revision = "a91e4d2f6c13"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("items", schema=None) as batch_op:
        batch_op.add_column(sa.Column("image_path", sa.String(length=255), nullable=True))


def downgrade():
    with op.batch_alter_table("items", schema=None) as batch_op:
        batch_op.drop_column("image_path")
