"""add compliance fields to donors and donations"""

from alembic import op
import sqlalchemy as sa


revision = "181f1cc11617"
down_revision = "9ae13058a371"
branch_labels = None
depends_on = None


def upgrade():
    # ===== donantes =====
    op.add_column("donantes", sa.Column("curp", sa.String(length=18), nullable=True))
    op.add_column("donantes", sa.Column("fecha_nacimiento", sa.Date(), nullable=True))
    op.add_column("donantes", sa.Column("nacionalidad", sa.String(length=80), nullable=True))
    op.add_column("donantes", sa.Column("ocupacion_actividad", sa.String(length=150), nullable=True))
    op.add_column("donantes", sa.Column("domicilio_calle", sa.String(length=150), nullable=True))
    op.add_column("donantes", sa.Column("domicilio_num_ext", sa.String(length=30), nullable=True))
    op.add_column("donantes", sa.Column("domicilio_num_int", sa.String(length=30), nullable=True))
    op.add_column("donantes", sa.Column("colonia", sa.String(length=120), nullable=True))
    op.add_column("donantes", sa.Column("municipio", sa.String(length=120), nullable=True))
    op.add_column("donantes", sa.Column("estado", sa.String(length=120), nullable=True))
    op.add_column("donantes", sa.Column("cp", sa.String(length=10), nullable=True))
    op.add_column(
        "donantes",
        sa.Column("pais", sa.String(length=80), nullable=False, server_default="MEXICO")
    )
    op.add_column(
        "donantes",
        sa.Column("es_pep", sa.Boolean(), nullable=False, server_default=sa.text("false"))
    )
    op.add_column("donantes", sa.Column("origen_recursos", sa.String(length=200), nullable=True))
    op.add_column(
        "donantes",
        sa.Column("estatus_identificacion", sa.String(length=30), nullable=False, server_default="PENDIENTE")
    )
    op.add_column(
        "donantes",
        sa.Column("nivel_riesgo", sa.String(length=20), nullable=False, server_default="BAJO")
    )
    op.add_column(
        "donantes",
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    )

    op.create_index("ix_donantes_curp", "donantes", ["curp"], unique=False)

    # ===== donativos =====
    op.add_column(
        "donativos",
        sa.Column("tipo_cambio", sa.Numeric(12, 4), nullable=True, server_default="1")
    )
    op.add_column("donativos", sa.Column("monto_mxn", sa.Numeric(12, 2), nullable=True))
    op.add_column("donativos", sa.Column("fecha_recepcion", sa.DateTime(timezone=True), nullable=True))
    op.add_column("donativos", sa.Column("forma_pago", sa.String(length=50), nullable=True))
    op.add_column("donativos", sa.Column("referencia_bancaria", sa.String(length=120), nullable=True))
    op.add_column("donativos", sa.Column("concepto", sa.String(length=200), nullable=True))
    op.add_column(
        "donativos",
        sa.Column("pais_origen", sa.String(length=80), nullable=False, server_default="MEXICO")
    )
    op.add_column(
        "donativos",
        sa.Column("requiere_identificacion", sa.Boolean(), nullable=False, server_default=sa.text("false"))
    )
    op.add_column(
        "donativos",
        sa.Column("requiere_aviso", sa.Boolean(), nullable=False, server_default=sa.text("false"))
    )
    op.add_column(
        "donativos",
        sa.Column("estatus_revision", sa.String(length=30), nullable=False, server_default="PENDIENTE")
    )
    op.add_column("donativos", sa.Column("observaciones", sa.Text(), nullable=True))
    op.add_column(
        "donativos",
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()"))
    )

    # ===== backfill inicial =====
    op.execute("""
        UPDATE donativos
        SET monto_mxn = monto
        WHERE monto_mxn IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET fecha_recepcion = creado_en
        WHERE fecha_recepcion IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET requiere_identificacion = true
        WHERE monto_mxn >= 188282.55
    """)

    op.execute("""
        UPDATE donativos
        SET requiere_aviso = true
        WHERE monto_mxn >= 376565.10
    """)


def downgrade():
    # ===== donativos =====
    op.drop_column("donativos", "updated_at")
    op.drop_column("donativos", "observaciones")
    op.drop_column("donativos", "estatus_revision")
    op.drop_column("donativos", "requiere_aviso")
    op.drop_column("donativos", "requiere_identificacion")
    op.drop_column("donativos", "pais_origen")
    op.drop_column("donativos", "concepto")
    op.drop_column("donativos", "referencia_bancaria")
    op.drop_column("donativos", "forma_pago")
    op.drop_column("donativos", "fecha_recepcion")
    op.drop_column("donativos", "monto_mxn")
    op.drop_column("donativos", "tipo_cambio")

    # ===== donantes =====
    op.drop_index("ix_donantes_curp", table_name="donantes")
    op.drop_column("donantes", "updated_at")
    op.drop_column("donantes", "nivel_riesgo")
    op.drop_column("donantes", "estatus_identificacion")
    op.drop_column("donantes", "origen_recursos")
    op.drop_column("donantes", "es_pep")
    op.drop_column("donantes", "pais")
    op.drop_column("donantes", "cp")
    op.drop_column("donantes", "estado")
    op.drop_column("donantes", "municipio")
    op.drop_column("donantes", "colonia")
    op.drop_column("donantes", "domicilio_num_int")
    op.drop_column("donantes", "domicilio_num_ext")
    op.drop_column("donantes", "domicilio_calle")
    op.drop_column("donantes", "ocupacion_actividad")
    op.drop_column("donantes", "nacionalidad")
    op.drop_column("donantes", "fecha_nacimiento")
    op.drop_column("donantes", "curp")