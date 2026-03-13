from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Donante(Base):
    __tablename__ = "donantes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    tipo_persona: Mapped[str | None] = mapped_column(String(10), nullable=True)  # FISICA / MORAL
    nombre: Mapped[str | None] = mapped_column(String(120), nullable=True)
    apellido_paterno: Mapped[str | None] = mapped_column(String(120), nullable=True)
    apellido_materno: Mapped[str | None] = mapped_column(String(120), nullable=True)
    razon_social: Mapped[str | None] = mapped_column(String(200), nullable=True)

    rfc: Mapped[str | None] = mapped_column(String(13), nullable=True, index=True)
    curp: Mapped[str | None] = mapped_column(String(18), nullable=True, index=True)

    correo: Mapped[str | None] = mapped_column(String(160), nullable=True, index=True)
    telefono: Mapped[str | None] = mapped_column(String(30), nullable=True)

    fecha_nacimiento: Mapped[date | None] = mapped_column(Date, nullable=True)
    nacionalidad: Mapped[str | None] = mapped_column(String(80), nullable=True)
    ocupacion_actividad: Mapped[str | None] = mapped_column(String(150), nullable=True)

    domicilio_calle: Mapped[str | None] = mapped_column(String(150), nullable=True)
    domicilio_num_ext: Mapped[str | None] = mapped_column(String(30), nullable=True)
    domicilio_num_int: Mapped[str | None] = mapped_column(String(30), nullable=True)
    colonia: Mapped[str | None] = mapped_column(String(120), nullable=True)
    municipio: Mapped[str | None] = mapped_column(String(120), nullable=True)
    estado: Mapped[str | None] = mapped_column(String(120), nullable=True)
    cp: Mapped[str | None] = mapped_column(String(10), nullable=True)
    pais: Mapped[str] = mapped_column(String(80), nullable=False, default="MEXICO")

    es_pep: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    origen_recursos: Mapped[str | None] = mapped_column(String(200), nullable=True)
    estatus_identificacion: Mapped[str] = mapped_column(String(30), nullable=False, default="PENDIENTE")
    nivel_riesgo: Mapped[str] = mapped_column(String(20), nullable=False, default="BAJO")

    # Nuevos campos para expediente nacional / internacional
    empresa_tipo: Mapped[str | None] = mapped_column(String(20), nullable=True)  # NACIONAL / INTERNACIONAL
    regimen_fiscal: Mapped[str | None] = mapped_column(String(80), nullable=True)
    cif_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    tax_id_extranjero: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    pais_constitucion: Mapped[str | None] = mapped_column(String(120), nullable=True)
    direccion_fiscal_completa: Mapped[str | None] = mapped_column(Text, nullable=True)
    documento_registro_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    representante_legal: Mapped[str | None] = mapped_column(String(200), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )