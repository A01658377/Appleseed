"""create risk alerts table"""

from alembic import op
import sqlalchemy as sa

revision = 'ccd7fad0a803'
down_revision = '181f1cc11617'
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "alertas_riesgo",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("donante_id", sa.Integer(), nullable=True),
        sa.Column("donativo_id", sa.Integer(), nullable=True),
        sa.Column("tipo_alerta", sa.String(length=50), nullable=False),
        sa.Column("severidad", sa.String(length=20), nullable=False, server_default="MEDIA"),
        sa.Column("regla_disparada", sa.String(length=100), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=False),
        sa.Column("estatus", sa.String(length=30), nullable=False, server_default="ABIERTA"),
        sa.Column("resuelto_por", sa.String(length=120), nullable=True),
        sa.Column("fecha_resolucion", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["donante_id"], ["donantes.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["donativo_id"], ["donativos.id"], ondelete="SET NULL"),
    )

    op.create_index("ix_alertas_riesgo_donante_id", "alertas_riesgo", ["donante_id"], unique=False)
    op.create_index("ix_alertas_riesgo_donativo_id", "alertas_riesgo", ["donativo_id"], unique=False)
    op.create_index("ix_alertas_riesgo_estatus", "alertas_riesgo", ["estatus"], unique=False)
    op.create_index("ix_alertas_riesgo_tipo_alerta", "alertas_riesgo", ["tipo_alerta"], unique=False)


def downgrade():
    op.drop_index("ix_alertas_riesgo_tipo_alerta", table_name="alertas_riesgo")
    op.drop_index("ix_alertas_riesgo_estatus", table_name="alertas_riesgo")
    op.drop_index("ix_alertas_riesgo_donativo_id", table_name="alertas_riesgo")
    op.drop_index("ix_alertas_riesgo_donante_id", table_name="alertas_riesgo")
    op.drop_table("alertas_riesgo")