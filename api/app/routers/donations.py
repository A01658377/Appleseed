from datetime import date, datetime, time, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.donation import Donativo
from app.models.donor import Donante
from app.models.risk_alert import AlertaRiesgo
from app.schemas.donation import DonativoCreate, DonativoOut

router = APIRouter()

# UMA diaria 2026
UMA_VIGENTE_DEFAULT = 117.31

UMBRAL_IDENTIFICACION_UMA = 1605
UMBRAL_AVISO_UMA = 3210

UMBRAL_IDENTIFICACION = UMBRAL_IDENTIFICACION_UMA * UMA_VIGENTE_DEFAULT
UMBRAL_AVISO = UMBRAL_AVISO_UMA * UMA_VIGENTE_DEFAULT

VENTANA_FRACCIONAMIENTO_DIAS = 7
MIN_DONATIVOS_FRACCIONAMIENTO = 2

PALABRAS_ACTIVIDAD_VULNERABLE = [
    "juego",
    "apuesta",
    "blindaje",
    "joyeria",
    "joyería",
    "arte",
    "vehiculo",
    "vehículo",
    "inmueble",
    "tarjeta de servicio",
    "tarjeta de credito",
    "tarjeta de crédito",
    "tarjeta prepagada",
    "cheque de viajero",
    "mutuo",
    "prestamo",
    "préstamo",
    "construccion",
    "construcción",
    "fe publica",
    "fe pública",
    "notaria",
    "notaría",
]


def clean_str(value: str | None, upper: bool = False, lower: bool = False) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if value == "":
        return None
    if upper:
        value = value.upper()
    if lower:
        value = value.lower()
    return value


def alerta_ya_existe(
    db: Session,
    donante_id: int | None,
    donativo_id: int | None,
    tipo_alerta: str,
) -> bool:
    return (
        db.query(AlertaRiesgo)
        .filter(
            AlertaRiesgo.donante_id == donante_id,
            AlertaRiesgo.donativo_id == donativo_id,
            AlertaRiesgo.tipo_alerta == tipo_alerta,
        )
        .first()
        is not None
    )


def construir_alerta_si_no_existe(
    db: Session,
    alertas: list,
    donante_id: int | None,
    donativo_id: int | None,
    tipo_alerta: str,
    severidad: str,
    regla_disparada: str,
    descripcion: str,
):
    if not alerta_ya_existe(db, donante_id, donativo_id, tipo_alerta):
        alertas.append(
            AlertaRiesgo(
                donante_id=donante_id,
                donativo_id=donativo_id,
                tipo_alerta=tipo_alerta,
                severidad=severidad,
                regla_disparada=regla_disparada,
                descripcion=descripcion,
                estatus="ABIERTA",
            )
        )


def obtener_datetime_utc_desde_date(valor: date | None) -> datetime | None:
    if valor is None:
        return None
    return datetime.combine(valor, time.min).replace(tzinfo=timezone.utc)


def evaluar_actividad_vulnerable(ocupacion_actividad: str | None, concepto: str | None) -> tuple[bool, str | None]:
    texto = " ".join([x for x in [ocupacion_actividad, concepto] if x]).lower()

    if not texto:
        return False, None

    coincidencias = [p for p in PALABRAS_ACTIVIDAD_VULNERABLE if p in texto]
    if coincidencias:
        motivo = (
            "Coincidencias detectadas en actividad/concepto: "
            + ", ".join(sorted(set(coincidencias)))
            + ". Requiere revisión manual conforme al Art. 17 LFPIORPI."
        )
        return True, motivo

    return False, None


def validar_campos_identificacion(payload: DonativoCreate, donante: Donante | None = None) -> list[str]:
    faltantes = []

    def valor_payload_o_modelo(nombre_campo: str):
        valor_payload = getattr(payload, nombre_campo, None)
        if valor_payload not in (None, ""):
            return valor_payload
        if donante is not None:
            return getattr(donante, nombre_campo, None)
        return None

    campos_base = {
        "tipo_persona": "tipo_persona",
        "telefono": "telefono",
        "pais": "pais",
        "estado": "estado",
        "municipio": "municipio",
        "colonia": "colonia",
        "cp": "cp",
        "domicilio_calle": "domicilio_calle",
        "ocupacion_actividad": "ocupacion_actividad",
        "origen_recursos": "origen_recursos",
    }

    for campo, etiqueta in campos_base.items():
        valor = valor_payload_o_modelo(campo)
        if valor is None or (isinstance(valor, str) and valor.strip() == ""):
            faltantes.append(etiqueta)

    tipo_persona = clean_str(valor_payload_o_modelo("tipo_persona"), upper=True)

    if tipo_persona == "FISICA":
        if not valor_payload_o_modelo("rfc"):
            faltantes.append("rfc")
    elif tipo_persona == "MORAL":
        if not valor_payload_o_modelo("razon_social"):
            faltantes.append("razon_social")

        empresa_tipo = clean_str(valor_payload_o_modelo("empresa_tipo"), upper=True)

        if empresa_tipo == "NACIONAL":
            for campo in ["rfc", "regimen_fiscal", "ocupacion_actividad", "cif_url"]:
                if not valor_payload_o_modelo(campo):
                    faltantes.append(campo)

        elif empresa_tipo == "INTERNACIONAL":
            for campo in [
                "razon_social",
                "tax_id_extranjero",
                "pais_constitucion",
                "direccion_fiscal_completa",
                "documento_registro_url",
                "representante_legal",
                "ocupacion_actividad",
            ]:
                if not valor_payload_o_modelo(campo):
                    faltantes.append(campo)

    return sorted(set(faltantes))


def generar_folio_interno(row_id: int, fecha_emision: date | None) -> str:
    anio = fecha_emision.year if fecha_emision else datetime.now(timezone.utc).year
    return f"DON-{anio}-{row_id:06d}"


def determinar_nivel_riesgo(
    requiere_identificacion: bool,
    requiere_aviso: bool,
    es_pep: bool,
    pais_origen: str,
    actividad_vulnerable: bool,
) -> str:
    if requiere_aviso or es_pep:
        return "ALTO"
    if requiere_identificacion or pais_origen != "MEXICO" or actividad_vulnerable:
        return "MEDIO"
    return "BAJO"


@router.post("/", response_model=DonativoOut)
def crear_donativo(payload: DonativoCreate, db: Session = Depends(get_db)):
    if not payload.aviso_privacidad_aceptado:
        raise HTTPException(
            status_code=400,
            detail="Debe aceptar el aviso de privacidad para registrar el donativo.",
        )

    donor_nombre = clean_str(payload.donor_nombre)
    donor_email = clean_str(payload.donor_email, lower=True)
    tipo_persona = clean_str(payload.tipo_persona, upper=True) or "FISICA"
    rfc = clean_str(payload.rfc, upper=True)
    curp = clean_str(payload.curp, upper=True)
    telefono = clean_str(payload.telefono)
    nacionalidad = clean_str(payload.nacionalidad, upper=True)
    ocupacion_actividad = clean_str(payload.ocupacion_actividad)
    domicilio_calle = clean_str(payload.domicilio_calle)
    domicilio_num_ext = clean_str(payload.domicilio_num_ext)
    domicilio_num_int = clean_str(payload.domicilio_num_int)
    colonia = clean_str(payload.colonia)
    municipio = clean_str(payload.municipio)
    estado = clean_str(payload.estado)
    cp = clean_str(payload.cp)
    pais = clean_str(payload.pais, upper=True) or "MEXICO"
    pais_origen = clean_str(payload.pais_origen, upper=True) or "MEXICO"

    forma_pago = clean_str(payload.forma_pago, upper=True)
    tipo_donativo = clean_str(payload.tipo_donativo, upper=True) or forma_pago or "TRANSFERENCIA"
    referencia_bancaria = clean_str(payload.referencia_bancaria)
    concepto = clean_str(payload.concepto)
    origen_recursos = clean_str(payload.origen_recursos)
    origen_donativo = clean_str(payload.origen_donativo, upper=True) or "DONANTE"

    razon_social = clean_str(payload.razon_social)
    empresa_tipo = clean_str(payload.empresa_tipo, upper=True)
    regimen_fiscal = clean_str(payload.regimen_fiscal)
    cif_url = clean_str(payload.cif_url)
    tax_id_extranjero = clean_str(payload.tax_id_extranjero, upper=True)
    pais_constitucion = clean_str(payload.pais_constitucion, upper=True)
    direccion_fiscal_completa = clean_str(payload.direccion_fiscal_completa)
    documento_registro_url = clean_str(payload.documento_registro_url)
    representante_legal = clean_str(payload.representante_legal)

    if not donor_nombre:
        raise HTTPException(status_code=400, detail="donor_nombre es obligatorio")

    if payload.monto <= 0:
        raise HTTPException(status_code=400, detail="monto debe ser mayor a 0")

    if payload.moneda.upper() != "MXN" and (payload.tipo_cambio is None or payload.tipo_cambio <= 0):
        raise HTTPException(
            status_code=400,
            detail="tipo_cambio es obligatorio y debe ser mayor a 0 cuando la moneda no es MXN.",
        )

    tipo_cambio = 1.0 if payload.moneda.upper() == "MXN" else float(payload.tipo_cambio)
    monto_mxn = round(float(payload.monto) * tipo_cambio, 2)
    uma_vigente = UMA_VIGENTE_DEFAULT
    monto_uma = round(monto_mxn / uma_vigente, 4)

    requiere_identificacion = monto_uma >= UMBRAL_IDENTIFICACION_UMA
    requiere_aviso = monto_uma > UMBRAL_AVISO_UMA

    fecha_emision = payload.fecha_emision or date.today()
    fecha_recepcion_date = payload.fecha_recepcion or date.today()
    fecha_recepcion_dt = obtener_datetime_utc_desde_date(fecha_recepcion_date)
    expediente_conservar_hasta = date(fecha_recepcion_date.year + 10, fecha_recepcion_date.month, fecha_recepcion_date.day)

    actividad_vulnerable, actividad_vulnerable_motivo = evaluar_actividad_vulnerable(
        ocupacion_actividad=ocupacion_actividad,
        concepto=concepto,
    )

    donante = None

    if donor_email:
        donante = (
            db.query(Donante)
            .filter(func.lower(Donante.correo) == donor_email)
            .first()
        )

    if not donante and rfc:
        donante = db.query(Donante).filter(Donante.rfc == rfc).first()

    if not donante and tax_id_extranjero:
        donante = db.query(Donante).filter(Donante.tax_id_extranjero == tax_id_extranjero).first()

    if not donante:
        donante = (
            db.query(Donante)
            .filter(
                or_(
                    Donante.nombre == donor_nombre,
                    Donante.razon_social == razon_social,
                )
            )
            .first()
        )

    if not donante:
        donante = Donante(
            nombre=donor_nombre,
            correo=donor_email,
            tipo_persona=tipo_persona,
            razon_social=razon_social,
            rfc=rfc,
            curp=curp,
            telefono=telefono,
            fecha_nacimiento=payload.fecha_nacimiento,
            nacionalidad=nacionalidad,
            ocupacion_actividad=ocupacion_actividad,
            domicilio_calle=domicilio_calle,
            domicilio_num_ext=domicilio_num_ext,
            domicilio_num_int=domicilio_num_int,
            colonia=colonia,
            municipio=municipio,
            estado=estado,
            cp=cp,
            pais=pais,
            es_pep=payload.es_pep if payload.es_pep is not None else False,
            origen_recursos=origen_recursos,
            empresa_tipo=empresa_tipo,
            regimen_fiscal=regimen_fiscal,
            cif_url=cif_url,
            tax_id_extranjero=tax_id_extranjero,
            pais_constitucion=pais_constitucion,
            direccion_fiscal_completa=direccion_fiscal_completa,
            documento_registro_url=documento_registro_url,
            representante_legal=representante_legal,
        )
        db.add(donante)
        db.flush()
    else:
        if tipo_persona and not donante.tipo_persona:
            donante.tipo_persona = tipo_persona
        if donor_email and not donante.correo:
            donante.correo = donor_email
        if razon_social and not donante.razon_social:
            donante.razon_social = razon_social
        if rfc and not donante.rfc:
            donante.rfc = rfc
        if curp and not donante.curp:
            donante.curp = curp
        if telefono and not donante.telefono:
            donante.telefono = telefono
        if payload.fecha_nacimiento and not donante.fecha_nacimiento:
            donante.fecha_nacimiento = payload.fecha_nacimiento
        if nacionalidad and not donante.nacionalidad:
            donante.nacionalidad = nacionalidad
        if ocupacion_actividad and not donante.ocupacion_actividad:
            donante.ocupacion_actividad = ocupacion_actividad
        if domicilio_calle and not donante.domicilio_calle:
            donante.domicilio_calle = domicilio_calle
        if domicilio_num_ext and not donante.domicilio_num_ext:
            donante.domicilio_num_ext = domicilio_num_ext
        if domicilio_num_int and not donante.domicilio_num_int:
            donante.domicilio_num_int = domicilio_num_int
        if colonia and not donante.colonia:
            donante.colonia = colonia
        if municipio and not donante.municipio:
            donante.municipio = municipio
        if estado and not donante.estado:
            donante.estado = estado
        if cp and not donante.cp:
            donante.cp = cp
        if pais and not donante.pais:
            donante.pais = pais
        if origen_recursos and not donante.origen_recursos:
            donante.origen_recursos = origen_recursos
        if empresa_tipo and not donante.empresa_tipo:
            donante.empresa_tipo = empresa_tipo
        if regimen_fiscal and not donante.regimen_fiscal:
            donante.regimen_fiscal = regimen_fiscal
        if cif_url and not donante.cif_url:
            donante.cif_url = cif_url
        if tax_id_extranjero and not donante.tax_id_extranjero:
            donante.tax_id_extranjero = tax_id_extranjero
        if pais_constitucion and not donante.pais_constitucion:
            donante.pais_constitucion = pais_constitucion
        if direccion_fiscal_completa and not donante.direccion_fiscal_completa:
            donante.direccion_fiscal_completa = direccion_fiscal_completa
        if documento_registro_url and not donante.documento_registro_url:
            donante.documento_registro_url = documento_registro_url
        if representante_legal and not donante.representante_legal:
            donante.representante_legal = representante_legal
        if payload.es_pep is not None:
            donante.es_pep = payload.es_pep

    if requiere_identificacion:
        faltantes = validar_campos_identificacion(payload, donante)
        if faltantes:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": "Faltan datos de identificación del donante para registrar este donativo.",
                    "campos_faltantes": faltantes,
                },
            )
        donante.estatus_identificacion = "COMPLETA"

    anio = fecha_recepcion_date.year
    inicio_anio = datetime(anio, 1, 1, tzinfo=timezone.utc)
    inicio_siguiente_anio = datetime(anio + 1, 1, 1, tzinfo=timezone.utc)

    acumulado_previo = (
        db.query(func.coalesce(func.sum(Donativo.monto_mxn), 0))
        .filter(
            Donativo.donante_id == donante.id,
            Donativo.fecha_recepcion >= inicio_anio,
            Donativo.fecha_recepcion < inicio_siguiente_anio,
        )
        .scalar()
    )

    acumulado_anual_mxn = round(float(acumulado_previo or 0) + monto_mxn, 2)
    acumulado_anual_uma = round(acumulado_anual_mxn / uma_vigente, 4)

    requiere_identificacion_acumulado = acumulado_anual_uma >= UMBRAL_IDENTIFICACION_UMA
    requiere_aviso_acumulado = acumulado_anual_uma > UMBRAL_AVISO_UMA

    row = Donativo(
        donor_nombre=donor_nombre,
        donor_email=donor_email,
        monto=payload.monto,
        moneda=payload.moneda.upper(),
        donante_id=donante.id,
        tipo_cambio=tipo_cambio,
        monto_mxn=monto_mxn,
        fecha_recepcion=fecha_recepcion_dt,
        forma_pago=forma_pago,
        referencia_bancaria=referencia_bancaria,
        concepto=concepto,
        pais_origen=pais_origen,
        requiere_identificacion=requiere_identificacion or requiere_identificacion_acumulado,
        requiere_aviso=requiere_aviso or requiere_aviso_acumulado,
        estatus_revision="PENDIENTE",
        aviso_privacidad_aceptado=payload.aviso_privacidad_aceptado,
        origen_donativo=origen_donativo,
        fecha_emision=fecha_emision,
        tipo_donativo=tipo_donativo,
        uma_vigente=uma_vigente,
        monto_uma=monto_uma,
        acumulado_anual_mxn=acumulado_anual_mxn,
        acumulado_anual_uma=acumulado_anual_uma,
        anio_acumulacion=anio,
        actividad_vulnerable=actividad_vulnerable,
        actividad_vulnerable_motivo=actividad_vulnerable_motivo,
        expediente_conservar_hasta=expediente_conservar_hasta,
        uuid_donativo=str(uuid4()),
    )

    db.add(row)
    db.flush()

    row.folio_interno = generar_folio_interno(row.id, fecha_emision)

    alertas = []

    if requiere_identificacion:
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="UMBRAL_IDENTIFICACION_INDIVIDUAL",
            severidad="MEDIA",
            regla_disparada="MONTO_IGUAL_O_MAYOR_A_1605_UMA",
            descripcion=(
                f"El donativo {row.id} equivale a {monto_uma} UMA "
                f"({monto_mxn} MXN) y supera el umbral individual de identificación."
            ),
        )

    if requiere_aviso:
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="UMBRAL_AVISO_INDIVIDUAL",
            severidad="ALTA",
            regla_disparada="MONTO_MAYOR_A_3210_UMA",
            descripcion=(
                f"El donativo {row.id} equivale a {monto_uma} UMA "
                f"({monto_mxn} MXN) y supera el umbral individual de aviso."
            ),
        )

    if requiere_identificacion_acumulado:
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="UMBRAL_IDENTIFICACION_ACUMULADO",
            severidad="MEDIA",
            regla_disparada="ACUMULADO_ANUAL_IGUAL_O_MAYOR_A_1605_UMA",
            descripcion=(
                f"El donante {donante.id} acumula {acumulado_anual_uma} UMA "
                f"({acumulado_anual_mxn} MXN) en el año natural {anio}."
            ),
        )

    if requiere_aviso_acumulado:
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="UMBRAL_AVISO_ACUMULADO",
            severidad="ALTA",
            regla_disparada="ACUMULADO_ANUAL_MAYOR_A_3210_UMA",
            descripcion=(
                f"El donante {donante.id} acumula {acumulado_anual_uma} UMA "
                f"({acumulado_anual_mxn} MXN) en el año natural {anio}, "
                f"por arriba del umbral de aviso."
            ),
        )

    if forma_pago == "EFECTIVO" or tipo_donativo == "EFECTIVO":
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="FORMA_PAGO_SENSIBLE",
            severidad="MEDIA",
            regla_disparada="DONATIVO_EN_EFECTIVO",
            descripcion=f"El donativo {row.id} fue registrado como EFECTIVO.",
        )

    if pais_origen != "MEXICO":
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="PAIS_ORIGEN_EXTRANJERO",
            severidad="MEDIA",
            regla_disparada="PAIS_ORIGEN_NO_MEXICO",
            descripcion=f"El donativo {row.id} tiene país de origen {pais_origen}.",
        )

    if donante.empresa_tipo == "INTERNACIONAL":
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="DONANTE_INTERNACIONAL",
            severidad="MEDIA",
            regla_disparada="EXPEDIENTE_EMPRESA_INTERNACIONAL",
            descripcion=f"El donante {donante.id} fue registrado como empresa internacional.",
        )

    if actividad_vulnerable:
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="ACTIVIDAD_VULNERABLE",
            severidad="ALTA",
            regla_disparada="REVISION_ART_17_LFPIORPI",
            descripcion=actividad_vulnerable_motivo or "Actividad vulnerable detectada.",
        )

    if donante.es_pep:
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="DONANTE_PEP",
            severidad="ALTA",
            regla_disparada="DONANTE_MARCADO_COMO_PEP",
            descripcion=f"El donante {donante.id} está marcado como PEP.",
        )

    ahora_utc = datetime.now(timezone.utc)
    fecha_inicio_ventana = ahora_utc - timedelta(days=VENTANA_FRACCIONAMIENTO_DIAS)

    donativos_recientes = (
        db.query(Donativo)
        .filter(
            Donativo.donante_id == donante.id,
            Donativo.creado_en >= fecha_inicio_ventana,
        )
        .all()
    )

    cantidad_donativos = len(donativos_recientes)
    monto_acumulado_7d = sum(float(d.monto_mxn or 0) for d in donativos_recientes)

    if (
        cantidad_donativos >= MIN_DONATIVOS_FRACCIONAMIENTO
        and monto_acumulado_7d >= UMBRAL_AVISO
    ):
        construir_alerta_si_no_existe(
            db=db,
            alertas=alertas,
            donante_id=donante.id,
            donativo_id=row.id,
            tipo_alerta="FRACCIONAMIENTO_DONATIVOS",
            severidad="ALTA",
            regla_disparada="MULTIPLES_DONATIVOS_ACUMULADOS_EN_7_DIAS",
            descripcion=(
                f"El donante {donante.id} acumula {cantidad_donativos} donativos "
                f"en los últimos {VENTANA_FRACCIONAMIENTO_DIAS} días por un total de "
                f"{monto_acumulado_7d} MXN, lo que podría indicar fraccionamiento."
            ),
        )

    donante.nivel_riesgo = determinar_nivel_riesgo(
        requiere_identificacion=row.requiere_identificacion,
        requiere_aviso=row.requiere_aviso,
        es_pep=donante.es_pep,
        pais_origen=pais_origen,
        actividad_vulnerable=actividad_vulnerable,
    )

    for alerta in alertas:
        db.add(alerta)

    db.add(donante)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/", response_model=list[DonativoOut])
def listar_donativos(db: Session = Depends(get_db)):
    return db.query(Donativo).order_by(Donativo.id.desc()).limit(100).all()