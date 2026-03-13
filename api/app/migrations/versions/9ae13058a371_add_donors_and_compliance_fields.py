"""add donors and compliance fields

Revision ID: 9ae13058a371
Revises: 0cd8db30eed0
Create Date: 2026-03-06
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9ae13058a371"
down_revision: Union[str, None] = "0cd8db30eed0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "donantes",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("tipo_persona", sa.String(length=10), nullable=True),
        sa.Column("nombre", sa.String(length=120), nullable=True),
        sa.Column("apellido_paterno", sa.String(length=120), nullable=True),
        sa.Column("apellido_materno", sa.String(length=120), nullable=True),
        sa.Column("razon_social", sa.String(length=200), nullable=True),
        sa.Column("rfc", sa.String(length=13), nullable=True),
        sa.Column("correo", sa.String(length=160), nullable=True),
        sa.Column("telefono", sa.String(length=30), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    op.create_index("ix_donantes_correo", "donantes", ["correo"], unique=False)
    op.create_index("ix_donantes_rfc", "donantes", ["rfc"], unique=False)

    op.add_column("donativos", sa.Column("donante_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_donativos_donante_id",
        "donativos",
        "donantes",
        ["donante_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint("fk_donativos_donante_id", "donativos", type_="foreignkey")
    op.drop_column("donativos", "donante_id")
    op.drop_index("ix_donantes_rfc", table_name="donantes")
    op.drop_index("ix_donantes_correo", table_name="donantes")
    op.drop_table("donantes")
