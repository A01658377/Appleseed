"""add donors and compliance fields

Revision ID: REPLACE_WITH_NEW_REVISION
Revises: 0cd8db30eed0
Create Date: 2026-03-06
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# reemplaza este valor por el revision id que te genere alembic
revision: str = "0cd8db30eed0"
down_revision: Union[str, None] = "0001_init"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1) Crear tabla donantes
    op.create_table(
        "donantes",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("tipo_persona", sa.String(length=10), nullable=True),  # FISICA / MORAL
        sa.Column("nombre", sa.String(length=120), nullable=True),
        sa.Column("apellido_paterno", sa.String(length=120), nullable=True),
        sa.Column("apellido_materno", sa.String(length=120), nullable=True),
        sa.Column("razon_social", sa.String(length=200), nullable=True),
        sa.Column("rfc", sa.String(length=13), nullable=True),
        sa.Column("curp", sa.String(length=18), nullable=True),
        sa.Column("fecha_nacimiento", sa.Date(), nullable=True),
        sa.Column("nacionalidad", sa.String(length=80), nullable=True),
        sa.Column("ocupacion_actividad", sa.String(length=150), nullable=True),
        sa.Column("correo", sa.String(length=160), nullable=True),
        sa.Column("telefono", sa.String(length=30), nullable=True),
        sa.Column("domicilio_calle", sa.String(length=150), nullable=True),
        sa.Column("domicilio_num_ext", sa.String(length=30), nullable=True),
        sa.Column("domicilio_num_int", sa.String(length=30), nullable=True),
        sa.Column("colonia", sa.String(length=120), nullable=True),
        sa.Column("municipio", sa.String(length=120), nullable=True),
        sa.Column("estado", sa.String(length=120), nullable=True),
        sa.Column("cp", sa.String(length=10), nullable=True),
        sa.Column("pais", sa.String(length=80), nullable=True, server_default="MEXICO"),
        sa.Column("es_pep", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("origen_recursos", sa.String(length=200), nullable=True),
        sa.Column("estatus_identificacion", sa.String(length=30), nullable=False, server_default="PENDIENTE"),
        sa.Column("nivel_riesgo", sa.String(length=20), nullable=False, server_default="BAJO"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    op.create_index("ix_donantes_correo", "donantes", ["correo"], unique=False)
    op.create_index("ix_donantes_rfc", "donantes", ["rfc"], unique=False)

    # 2) Agregar columnas nuevas a donativos
    op.add_column("donativos", sa.Column("donante_id", sa.Integer(), nullable=True))
    op.add_column("donativos", sa.Column("tipo_cambio", sa.Numeric(12, 4), nullable=True, server_default="1"))
    op.add_column("donativos", sa.Column("monto_mxn", sa.Numeric(12, 2), nullable=True))
    op.add_column("donativos", sa.Column("fecha_recepcion", sa.DateTime(timezone=True), nullable=True))
    op.add_column("donativos", sa.Column("forma_pago", sa.String(length=50), nullable=True))
    op.add_column("donativos", sa.Column("referencia_bancaria", sa.String(length=120), nullable=True))
    op.add_column("donativos", sa.Column("concepto", sa.String(length=200), nullable=True))
    op.add_column("donativos", sa.Column("pais_origen", sa.String(length=80), nullable=True, server_default="MEXICO"))
    op.add_column("donativos", sa.Column("requiere_identificacion", sa.Boolean(), nullable=False, server_default=sa.text("false")))
    op.add_column("donativos", sa.Column("requiere_aviso", sa.Boolean(), nullable=False, server_default=sa.text("false")))
    op.add_column("donativos", sa.Column("estatus_revision", sa.String(length=30), nullable=False, server_default="PENDIENTE"))
    op.add_column("donativos", sa.Column("observaciones", sa.Text(), nullable=True))
    op.add_column("donativos", sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")))

    # 3) Crear donantes únicos a partir de los datos actuales
    op.execute("""
        INSERT INTO donantes (
            nombre,
            correo,
            tipo_persona,
            estatus_identificacion,
            nivel_riesgo
        )
        SELECT DISTINCT
            donor_nombre,
            donor_email,
            'FISICA',
            'PENDIENTE',
            'BAJO'
        FROM donativos
        WHERE donor_nombre IS NOT NULL
    """)

    # 4) Relacionar cada donativo con su donante
    op.execute("""
        UPDATE donativos d
        SET donante_id = dn.id
        FROM donantes dn
        WHERE d.donor_nombre = dn.nombre
          AND (
                (d.donor_email = dn.correo)
                OR (d.donor_email IS NULL AND dn.correo IS NULL)
              )
    """)

    # 5) Backfill de columnas nuevas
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

    # 6) Reglas iniciales simples para compliance
    # Nota: luego esto lo puedes mover a lógica de negocio en FastAPI/servicios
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

    # 7) Crear FK e índices
    op.create_foreign_key(
        "fk_donativos_donante_id",
        "donativos",
        "donantes",
        ["donante_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_index("ix_donativos_donante_id", "donativos", ["donante_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_donativos_donante_id", table_name="donativos")
    op.drop_constraint("fk_donativos_donante_id", "donativos", type_="foreignkey")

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
    op.drop_column("donativos", "donante_id")

    op.drop_index("ix_donantes_rfc", table_name="donantes")
    op.drop_index("ix_donantes_correo", table_name="donantes")
    op.drop_table("donantes")