from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.donation import Donativo
from app.models.donor import Donante
from app.models.risk_alert import AlertaRiesgo
from app.schemas.donor import DonanteOut, DonanteRiskProfileOut, DonanteUpdate

router = APIRouter()


@router.get("/", response_model=list[DonanteOut])
def listar_donantes(db: Session = Depends(get_db)):
    return db.query(Donante).order_by(Donante.id.desc()).limit(100).all()


@router.get("/{donante_id}", response_model=DonanteOut)
def obtener_donante(donante_id: int, db: Session = Depends(get_db)):
    donante = db.query(Donante).filter(Donante.id == donante_id).first()
    if not donante:
        raise HTTPException(status_code=404, detail="Donante no encontrado")
    return donante


@router.get("/{donante_id}/risk-profile", response_model=DonanteRiskProfileOut)
def obtener_perfil_riesgo_donante(donante_id: int, db: Session = Depends(get_db)):
    donante = db.query(Donante).filter(Donante.id == donante_id).first()
    if not donante:
        raise HTTPException(status_code=404, detail="Donante no encontrado")

    total_donativos = (
        db.query(func.count(Donativo.id))
        .filter(Donativo.donante_id == donante_id)
        .scalar()
        or 0
    )

    monto_total_mxn = (
        db.query(func.coalesce(func.sum(Donativo.monto_mxn), 0))
        .filter(Donativo.donante_id == donante_id)
        .scalar()
        or 0
    )

    alertas_abiertas = (
        db.query(func.count(AlertaRiesgo.id))
        .filter(
            AlertaRiesgo.donante_id == donante_id,
            AlertaRiesgo.estatus == "ABIERTA",
        )
        .scalar()
        or 0
    )

    alertas_totales = (
        db.query(func.count(AlertaRiesgo.id))
        .filter(AlertaRiesgo.donante_id == donante_id)
        .scalar()
        or 0
    )

    alertas_altas = (
        db.query(func.count(AlertaRiesgo.id))
        .filter(
            AlertaRiesgo.donante_id == donante_id,
            AlertaRiesgo.severidad == "ALTA",
        )
        .scalar()
        or 0
    )

    nivel_riesgo_calculado = donante.nivel_riesgo

    if donante.es_pep or alertas_altas >= 2 or alertas_abiertas >= 3:
        nivel_riesgo_calculado = "ALTO"
    elif alertas_abiertas >= 1 or alertas_totales >= 2:
        nivel_riesgo_calculado = "MEDIO"
    else:
        nivel_riesgo_calculado = donante.nivel_riesgo or "BAJO"

    return DonanteRiskProfileOut(
        donante_id=donante.id,
        nombre=donante.nombre,
        correo=donante.correo,
        es_pep=donante.es_pep,
        nivel_riesgo=nivel_riesgo_calculado,
        total_donativos=int(total_donativos),
        monto_total_mxn=float(monto_total_mxn),
        alertas_abiertas=int(alertas_abiertas),
        alertas_totales=int(alertas_totales),
        alertas_altas=int(alertas_altas),
    )


@router.patch("/{donante_id}", response_model=DonanteOut)
def actualizar_donante(
    donante_id: int,
    payload: DonanteUpdate,
    db: Session = Depends(get_db),
):
    donante = db.query(Donante).filter(Donante.id == donante_id).first()
    if not donante:
        raise HTTPException(status_code=404, detail="Donante no encontrado")

    updates = payload.model_dump(exclude_unset=True)

    for field, value in updates.items():
        if isinstance(value, str):
            value = value.strip()

            if field == "correo":
                value = value.lower()

            if field in {"pais", "nacionalidad", "rfc", "curp"}:
                value = value.upper()

        setattr(donante, field, value)

    donante.updated_at = datetime.now(timezone.utc)

    db.add(donante)
    db.commit()
    db.refresh(donante)
    return donante