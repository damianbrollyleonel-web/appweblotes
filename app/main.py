from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from .database import engine, Base, SessionLocal
from . import models, schemas
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request

app = FastAPI()

# Crear tablas en la base de datos
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"mensaje": "Sistema de Control de Lotes funcionando"}

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

@app.get("/app", response_class=HTMLResponse)
def mostrar_formulario(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Dependencia para abrir y cerrar sesión de base de datos
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Endpoint para crear movimiento
@app.post("/movimientos", response_model=schemas.MovimientoResponse)
def crear_movimiento(
    movimiento: schemas.MovimientoCreate,
    db: Session = Depends(get_db)
):
    nuevo_movimiento = models.Movimiento(**movimiento.model_dump())

    db.add(nuevo_movimiento)
    db.commit()
    db.refresh(nuevo_movimiento)

    return nuevo_movimiento

from typing import Optional
from datetime import datetime
from fastapi import Query


@app.get("/movimientos", response_model=list[schemas.MovimientoResponse])
def listar_movimientos(
    tipo_movimiento: Optional[str] = Query(None),
    fecha_inicio: Optional[datetime] = Query(None),
    fecha_fin: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Movimiento)

    if tipo_movimiento:
        query = query.filter(models.Movimiento.tipo_movimiento == tipo_movimiento)

    if fecha_inicio:
        query = query.filter(models.Movimiento.fecha_registro >= fecha_inicio)

    if fecha_fin:
        query = query.filter(models.Movimiento.fecha_registro <= fecha_fin)

    movimientos = query.order_by(models.Movimiento.fecha_registro.desc()).all()

    return movimientos

import pandas as pd
from io import BytesIO
from fastapi.responses import StreamingResponse


@app.get("/movimientos/exportar")
def exportar_movimientos(
    tipo_movimiento: Optional[str] = Query(None),
    fecha_inicio: Optional[datetime] = Query(None),
    fecha_fin: Optional[datetime] = Query(None),
    db: Session = Depends(get_db)
):
    query = db.query(models.Movimiento)

    if tipo_movimiento:
        query = query.filter(models.Movimiento.tipo_movimiento == tipo_movimiento)

    if fecha_inicio:
        query = query.filter(models.Movimiento.fecha_registro >= fecha_inicio)

    if fecha_fin:
        query = query.filter(models.Movimiento.fecha_registro <= fecha_fin)

    movimientos = query.order_by(models.Movimiento.fecha_registro.desc()).all()

    # Convertir a lista de diccionarios
    data = [
        {
            "ID": m.id,
            "Responsable": m.responsable,
            "Código Material": m.codigo_material,
            "Unidades por Caja": m.unidades_por_caja,
            "Lote": m.lote,
            "Fecha Fabricación": m.fecha_fabricacion,
            "Fecha Vencimiento": m.fecha_vencimiento,
            "Cantidad": m.cantidad,
            "Tipo Movimiento": m.tipo_movimiento,
            "Fecha Registro": m.fecha_registro,
        }
        for m in movimientos
    ]

    df = pd.DataFrame(data)

    output = BytesIO()
    df.to_excel(output, index=False, engine="openpyxl")
    output.seek(0)

    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=movimientos.xlsx"
        },
    )