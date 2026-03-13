from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AlertaRiesgo(Base):
    __tablename__ = "alertas_riesgo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    donante_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("donantes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    donativo_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("donativos.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    tipo_alerta: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    severidad: Mapped[str] = mapped_column(String(20), nullable=False, default="MEDIA")
    regla_disparada: Mapped[str] = mapped_column(String(100), nullable=False)
    descripcion: Mapped[str] = mapped_column(Text, nullable=False)

    estatus: Mapped[str] = mapped_column(String(30), nullable=False, default="ABIERTA")
    resuelto_por: Mapped[str | None] = mapped_column(String(120), nullable=True)
    fecha_resolucion: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )