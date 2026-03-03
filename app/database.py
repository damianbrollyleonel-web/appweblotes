from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./database.db" #sqlite://: motor de base de datos, /database.db base de datos que creamos

engine = create_engine( #Motor de Comunicacion con la base de datos, abrimos conexiones, ejecuta queris, maneja transacciones
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False, #Nada se guarda hasta que yo lo confirme
    autoflush=False, #No envia cambios automaticamente antes de consultar
    bind=engine #Usa el motor que creamos
)

Base = declarative_base()