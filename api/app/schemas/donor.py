from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class DonanteOut(BaseModel):
    id: int
    tipo_persona: Optional[str] = None
    nombre: Optional[str] = None
    apellido_paterno: Optional[str] = None
    apellido_materno: Optional[str] = None
    razon_social: Optional[str] = None

    rfc: Optional[str] = None
    curp: Optional[str] = None

    correo: Optional[str] = None
    telefono: Optional[str] = None

    fecha_nacimiento: Optional[date] = None
    nacionalidad: Optional[str] = None
    ocupacion_actividad: Optional[str] = None

    domicilio_calle: Optional[str] = None
    domicilio_num_ext: Optional[str] = None
    domicilio_num_int: Optional[str] = None
    colonia: Optional[str] = None
    municipio: Optional[str] = None
    estado: Optional[str] = None
    cp: Optional[str] = None
    pais: str

    es_pep: bool
    origen_recursos: Optional[str] = None
    estatus_identificacion: str
    nivel_riesgo: str

    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DonanteUpdate(BaseModel):
    tipo_persona: Optional[str] = None
    nombre: Optional[str] = None
    apellido_paterno: Optional[str] = None
    apellido_materno: Optional[str] = None
    razon_social: Optional[str] = None

    rfc: Optional[str] = None
    curp: Optional[str] = None

    correo: Optional[str] = None
    telefono: Optional[str] = None

    fecha_nacimiento: Optional[date] = None
    nacionalidad: Optional[str] = None
    ocupacion_actividad: Optional[str] = None

    domicilio_calle: Optional[str] = None
    domicilio_num_ext: Optional[str] = None
    domicilio_num_int: Optional[str] = None
    colonia: Optional[str] = None
    municipio: Optional[str] = None
    estado: Optional[str] = None
    cp: Optional[str] = None
    pais: Optional[str] = None

    es_pep: Optional[bool] = None
    origen_recursos: Optional[str] = None
    estatus_identificacion: Optional[str] = None
    nivel_riesgo: Optional[str] = None

class DonanteRiskProfileOut(BaseModel):
    donante_id: int
    nombre: Optional[str] = None
    correo: Optional[str] = None
    es_pep: bool
    nivel_riesgo: str

    total_donativos: int
    monto_total_mxn: float

    alertas_abiertas: int
    alertas_totales: int
    alertas_altas: int