from pydantic import BaseModel, Field
from datetime import date, datetime
from typing import Literal


class MovimientoBase(BaseModel):
    responsable: str = Field(..., min_length=1, max_length=100)
    codigo_material: str
    unidades_por_caja: int
    lote: str
    fecha_fabricacion: date
    fecha_vencimiento: date
    cantidad: int = Field(..., gt=0)
    tipo_movimiento: Literal["INGRESO", "SALIDA"]


class MovimientoCreate(MovimientoBase):
    pass


class MovimientoResponse(MovimientoBase):
    id: int
    fecha_registro: datetime

    class Config:
        from_attributes = True