from sqlalchemy import Column, Integer, String, Date, DateTime, CheckConstraint
from sqlalchemy.sql import func
from .database import Base


class Movimiento(Base):
    __tablename__ = "movimientos" #Nombre real de mi base de datos

    id = Column(Integer, primary_key=True, index=True) #Primera columna de mi base de datos que es id

    responsable = Column(String(100), nullable=False) #Segunda columna de mi base de datos
    #maximo 100 caracteres
    #No puede estar vacio (nullable)

    fecha_registro = Column(DateTime(timezone=True), 
                            server_default=func.now(), 
                            nullable=False)
    #Tercera columna de mi base de datos
    #DateTime: Fecha mas hora
    #server_default=func.now() el servidor genera fecha automaticamente
    #Aqui vamos a evitar que el usuario manipule hora, es decir cuando registre
    #la fecha y hora se autocomplete automaticamente cuando registre un nuevo material

    codigo_material = Column(String(50), nullable=False)
    #Maximo 50 caracteres
    #Como es codigo de material siempre debe estar en string NO numerico
    #nullable (No puede estar vacio)

    unidades_por_caja = Column(Integer, nullable=False)
    #Integer porque aqui caera automaticamente la cantidad de cajas por material al momento de leer el QR

    lote = Column(String(50), nullable=False)
    #Lote tambien debe estar en string

    fecha_fabricacion = Column(Date, nullable=False)
    #Tipo de dato "date" ya que en el QR esta como numerico, se cambia el formato

    fecha_vencimiento = Column(Date, nullable=False)
    #Tipo de dato "date" ya que en el QR esta como numerico, se cambia el formato

    cantidad = Column(Integer, nullable=False)
    #El operario anota manualmente la cantidad recibida

    tipo_movimiento = Column(String(10), nullable=False)
    #string porque determina si es entrada o salida

    __table_args__ = (
        CheckConstraint(
            "tipo_movimiento IN ('INGRESO','SALIDA')",
            name="check_tipo_movimiento"
        ),
    )