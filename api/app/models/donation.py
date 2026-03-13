from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Donativo(Base):
    __tablename__ = "donativos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    donor_nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    donor_email: Mapped[str | None] = mapped_column(String(160), nullable=True, index=True)

    monto: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    moneda: Mapped[str] = mapped_column(String(8), nullable=False, default="MXN")

    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    donante_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("donantes.id", ondelete="SET NULL"),
        nullable=True
    )

    tipo_cambio: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True, default=1)
    monto_mxn: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    fecha_recepcion: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    forma_pago: Mapped[str | None] = mapped_column(String(50), nullable=True)
    referencia_bancaria: Mapped[str | None] = mapped_column(String(120), nullable=True)
    concepto: Mapped[str | None] = mapped_column(String(200), nullable=True)
    pais_origen: Mapped[str] = mapped_column(String(80), nullable=False, default="MEXICO")
    requiere_identificacion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    requiere_aviso: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    estatus_revision: Mapped[str] = mapped_column(String(30), nullable=False, default="PENDIENTE")
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Nuevos campos de cumplimiento final
    aviso_privacidad_aceptado: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    origen_donativo: Mapped[str | None] = mapped_column(String(30), nullable=True)  # EMPRESA / DONANTE / OTRO

    uuid_donativo: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True)
    folio_interno: Mapped[str | None] = mapped_column(String(50), nullable=True, unique=True)

    fecha_emision: Mapped[date | None] = mapped_column(Date, nullable=True)
    tipo_donativo: Mapped[str | None] = mapped_column(String(30), nullable=True)  # EFECTIVO / TRANSFERENCIA / ESPECIE / CHEQUE

    uma_vigente: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    monto_uma: Mapped[float | None] = mapped_column(Numeric(14, 4), nullable=True)

    acumulado_anual_mxn: Mapped[float | None] = mapped_column(Numeric(14, 2), nullable=True)
    acumulado_anual_uma: Mapped[float | None] = mapped_column(Numeric(14, 4), nullable=True)
    anio_acumulacion: Mapped[int | None] = mapped_column(Integer, nullable=True)

    actividad_vulnerable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    actividad_vulnerable_motivo: Mapped[str | None] = mapped_column(Text, nullable=True)

    expediente_conservar_hasta: Mapped[date | None] = mapped_column(Date, nullable=True)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )