"""expand final compliance fields"""

from alembic import op
import sqlalchemy as sa


revision = "5f3c9f3e1a11"
down_revision = "ccd7fad0a803"
branch_labels = None
depends_on = None


def upgrade():
    # ===== donantes =====
    op.add_column("donantes", sa.Column("empresa_tipo", sa.String(length=20), nullable=True))
    op.add_column("donantes", sa.Column("regimen_fiscal", sa.String(length=80), nullable=True))
    op.add_column("donantes", sa.Column("cif_url", sa.Text(), nullable=True))
    op.add_column("donantes", sa.Column("tax_id_extranjero", sa.String(length=120), nullable=True))
    op.add_column("donantes", sa.Column("pais_constitucion", sa.String(length=120), nullable=True))
    op.add_column("donantes", sa.Column("direccion_fiscal_completa", sa.Text(), nullable=True))
    op.add_column("donantes", sa.Column("documento_registro_url", sa.Text(), nullable=True))
    op.add_column("donantes", sa.Column("representante_legal", sa.String(length=200), nullable=True))

    op.create_index("ix_donantes_tax_id_extranjero", "donantes", ["tax_id_extranjero"], unique=False)

    # ===== donativos =====
    op.add_column(
        "donativos",
        sa.Column("aviso_privacidad_aceptado", sa.Boolean(), nullable=False, server_default=sa.text("false"))
    )
    op.add_column("donativos", sa.Column("origen_donativo", sa.String(length=30), nullable=True))
    op.add_column("donativos", sa.Column("uuid_donativo", sa.String(length=64), nullable=True))
    op.add_column("donativos", sa.Column("folio_interno", sa.String(length=50), nullable=True))
    op.add_column("donativos", sa.Column("fecha_emision", sa.Date(), nullable=True))
    op.add_column("donativos", sa.Column("tipo_donativo", sa.String(length=30), nullable=True))
    op.add_column("donativos", sa.Column("uma_vigente", sa.Numeric(12, 2), nullable=True))
    op.add_column("donativos", sa.Column("monto_uma", sa.Numeric(14, 4), nullable=True))
    op.add_column("donativos", sa.Column("acumulado_anual_mxn", sa.Numeric(14, 2), nullable=True))
    op.add_column("donativos", sa.Column("acumulado_anual_uma", sa.Numeric(14, 4), nullable=True))
    op.add_column("donativos", sa.Column("anio_acumulacion", sa.Integer(), nullable=True))
    op.add_column(
        "donativos",
        sa.Column("actividad_vulnerable", sa.Boolean(), nullable=False, server_default=sa.text("false"))
    )
    op.add_column("donativos", sa.Column("actividad_vulnerable_motivo", sa.Text(), nullable=True))
    op.add_column("donativos", sa.Column("expediente_conservar_hasta", sa.Date(), nullable=True))

    op.create_unique_constraint("uq_donativos_uuid_donativo", "donativos", ["uuid_donativo"])
    op.create_unique_constraint("uq_donativos_folio_interno", "donativos", ["folio_interno"])

    # Backfill básico para registros existentes
    op.execute("""
        UPDATE donativos
        SET aviso_privacidad_aceptado = false
        WHERE aviso_privacidad_aceptado IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET origen_donativo = 'DONANTE'
        WHERE origen_donativo IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET fecha_emision = (fecha_recepcion AT TIME ZONE 'UTC')::date
        WHERE fecha_emision IS NULL AND fecha_recepcion IS NOT NULL
    """)

    op.execute("""
        UPDATE donativos
        SET tipo_donativo = COALESCE(forma_pago, 'TRANSFERENCIA')
        WHERE tipo_donativo IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET uma_vigente = 117.31
        WHERE uma_vigente IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET monto_uma = ROUND((monto_mxn / 117.31)::numeric, 4)
        WHERE monto_mxn IS NOT NULL AND monto_uma IS NULL
    """)

    op.execute("""
        UPDATE donativos
        SET anio_acumulacion = EXTRACT(YEAR FROM fecha_recepcion)
        WHERE fecha_recepcion IS NOT NULL AND anio_acumulacion IS NULL
    """)


def downgrade():
    op.drop_constraint("uq_donativos_folio_interno", "donativos", type_="unique")
    op.drop_constraint("uq_donativos_uuid_donativo", "donativos", type_="unique")

    op.drop_column("donativos", "expediente_conservar_hasta")
    op.drop_column("donativos", "actividad_vulnerable_motivo")
    op.drop_column("donativos", "actividad_vulnerable")
    op.drop_column("donativos", "anio_acumulacion")
    op.drop_column("donativos", "acumulado_anual_uma")
    op.drop_column("donativos", "acumulado_anual_mxn")
    op.drop_column("donativos", "monto_uma")
    op.drop_column("donativos", "uma_vigente")
    op.drop_column("donativos", "tipo_donativo")
    op.drop_column("donativos", "fecha_emision")
    op.drop_column("donativos", "folio_interno")
    op.drop_column("donativos", "uuid_donativo")
    op.drop_column("donativos", "origen_donativo")
    op.drop_column("donativos", "aviso_privacidad_aceptado")

    op.drop_index("ix_donantes_tax_id_extranjero", table_name="donantes")
    op.drop_column("donantes", "representante_legal")
    op.drop_column("donantes", "documento_registro_url")
    op.drop_column("donantes", "direccion_fiscal_completa")
    op.drop_column("donantes", "pais_constitucion")
    op.drop_column("donantes", "tax_id_extranjero")
    op.drop_column("donantes", "cif_url")
    op.drop_column("donantes", "regimen_fiscal")
    op.drop_column("donantes", "empresa_tipo")