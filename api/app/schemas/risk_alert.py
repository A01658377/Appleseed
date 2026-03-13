from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class AlertaRiesgoOut(BaseModel):
    id: int
    donante_id: Optional[int] = None
    donativo_id: Optional[int] = None
    tipo_alerta: str
    severidad: str
    regla_disparada: str
    descripcion: str
    estatus: str
    resuelto_por: Optional[str] = None
    fecha_resolucion: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AlertaRiesgoResolver(BaseModel):
    resuelto_por: str
    comentario: Optional[str] = None