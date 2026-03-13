from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.risk_alert import AlertaRiesgo
from app.schemas.risk_alert import AlertaRiesgoOut, AlertaRiesgoResolver

router = APIRouter()


@router.get("/", response_model=list[AlertaRiesgoOut])
def listar_alertas(
    estatus: Optional[str] = Query(default=None),
    severidad: Optional[str] = Query(default=None),
    donante_id: Optional[int] = Query(default=None),
    donativo_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(AlertaRiesgo)

    if estatus:
        query = query.filter(AlertaRiesgo.estatus == estatus.strip().upper())

    if severidad:
        query = query.filter(AlertaRiesgo.severidad == severidad.strip().upper())

    if donante_id is not None:
        query = query.filter(AlertaRiesgo.donante_id == donante_id)

    if donativo_id is not None:
        query = query.filter(AlertaRiesgo.donativo_id == donativo_id)

    return query.order_by(AlertaRiesgo.id.desc()).limit(100).all()


@router.get("/{alerta_id}", response_model=AlertaRiesgoOut)
def obtener_alerta(alerta_id: int, db: Session = Depends(get_db)):
    alerta = db.query(AlertaRiesgo).filter(AlertaRiesgo.id == alerta_id).first()

    if not alerta:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")

    return alerta


@router.patch("/{alerta_id}/resolve", response_model=AlertaRiesgoOut)
def resolver_alerta(
    alerta_id: int,
    payload: AlertaRiesgoResolver,
    db: Session = Depends(get_db),
):
    alerta = db.query(AlertaRiesgo).filter(AlertaRiesgo.id == alerta_id).first()

    if not alerta:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")

    if alerta.estatus == "RESUELTA":
        return alerta

    alerta.estatus = "RESUELTA"
    alerta.resuelto_por = payload.resuelto_por.strip()

    comentario = payload.comentario.strip() if payload.comentario else None
    if comentario:
        alerta.descripcion = f"{alerta.descripcion} | Resolución: {comentario}"

    alerta.fecha_resolucion = datetime.now(timezone.utc)
    alerta.updated_at = datetime.now(timezone.utc)

    db.add(alerta)
    db.commit()
    db.refresh(alerta)
    return alerta


@router.patch("/{alerta_id}/dismiss", response_model=AlertaRiesgoOut)
def descartar_alerta(
    alerta_id: int,
    payload: AlertaRiesgoResolver,
    db: Session = Depends(get_db),
):
    alerta = db.query(AlertaRiesgo).filter(AlertaRiesgo.id == alerta_id).first()

    if not alerta:
        raise HTTPException(status_code=404, detail="Alerta no encontrada")

    if alerta.estatus == "DESCARTADA":
        return alerta

    alerta.estatus = "DESCARTADA"
    alerta.resuelto_por = payload.resuelto_por.strip()

    comentario = payload.comentario.strip() if payload.comentario else None
    if comentario:
        alerta.descripcion = f"{alerta.descripcion} | Descartada: {comentario}"

    alerta.fecha_resolucion = datetime.now(timezone.utc)
    alerta.updated_at = datetime.now(timezone.utc)

    db.add(alerta)
    db.commit()
    db.refresh(alerta)
    return alerta