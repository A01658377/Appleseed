from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class DonativoCreate(BaseModel):
    # Consentimiento
    aviso_privacidad_aceptado: bool

    # Datos básicos del donativo
    donor_nombre: str
    donor_email: Optional[str] = None
    monto: float
    moneda: str = "MXN"
    tipo_cambio: Optional[float] = 1.0

    forma_pago: Optional[str] = None
    tipo_donativo: Optional[str] = None
    referencia_bancaria: Optional[str] = None
    concepto: Optional[str] = None
    pais_origen: Optional[str] = "MEXICO"
    origen_donativo: Optional[str] = "DONANTE"

    fecha_emision: Optional[date] = None
    fecha_recepcion: Optional[date] = None

    # Datos del donante / KYC
    tipo_persona: Optional[str] = "FISICA"
    rfc: Optional[str] = None
    curp: Optional[str] = None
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
    pais: Optional[str] = "MEXICO"

    es_pep: Optional[bool] = None
    origen_recursos: Optional[str] = None

    # Persona moral / empresa
    razon_social: Optional[str] = None
    empresa_tipo: Optional[str] = None  # NACIONAL / INTERNACIONAL
    regimen_fiscal: Optional[str] = None
    cif_url: Optional[str] = None

    tax_id_extranjero: Optional[str] = None
    pais_constitucion: Optional[str] = None
    direccion_fiscal_completa: Optional[str] = None
    documento_registro_url: Optional[str] = None
    representante_legal: Optional[str] = None


class DonativoOut(BaseModel):
    id: int
    donor_nombre: str
    donor_email: Optional[str] = None
    monto: float
    moneda: str
    creado_en: datetime
    donante_id: Optional[int] = None

    forma_pago: Optional[str] = None
    tipo_donativo: Optional[str] = None
    referencia_bancaria: Optional[str] = None
    concepto: Optional[str] = None
    pais_origen: Optional[str] = None
    origen_donativo: Optional[str] = None

    fecha_emision: Optional[date] = None
    uuid_donativo: Optional[str] = None
    folio_interno: Optional[str] = None

    monto_mxn: Optional[float] = None
    uma_vigente: Optional[float] = None
    monto_uma: Optional[float] = None
    acumulado_anual_mxn: Optional[float] = None
    acumulado_anual_uma: Optional[float] = None

    requiere_identificacion: bool
    requiere_aviso: bool
    actividad_vulnerable: bool
    actividad_vulnerable_motivo: Optional[str] = None
    estatus_revision: str

    class Config:
        from_attributes = True