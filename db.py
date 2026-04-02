from sqlmodel import create_engine, SQLModel, Session, Field, Relationship
from typing import Optional, List
from datetime import datetime

# ========== CONFIGURACIÓN DE RDS ==========
# Cambia estos datos con los de tu RDS
DB_USER = "admin"
DB_PASSWORD = "TuPassword123!"
DB_HOST = "fastapi-db.xxxxxx.us-east-1.rds.amazonaws.com"
DB_PORT = "5432"
DB_NAME = "postgres"

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Crear motor de base de datos
engine = create_engine(DATABASE_URL, echo=True)

# ========== MODELOS ==========
class Usuario(SQLModel, table=True):
    __tablename__ = "usuarios"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str = Field(max_length=100)
    email: str = Field(unique=True, max_length=100)
    fecha_registro: datetime = Field(default_factory=datetime.now)
    
    # Relación con libros
    libros: List["Libro"] = Relationship(back_populates="usuario")

class Libro(SQLModel, table=True):
    __tablename__ = "libros"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    titulo: str = Field(max_length=200)
    autor: str = Field(max_length=100)
    anio_publicacion: int
    usuario_id: Optional[int] = Field(default=None, foreign_key="usuarios.id")
    
    # Relación inversa
    usuario: Optional[Usuario] = Relationship(back_populates="libros")

# ========== FUNCIONES ==========
def crear_tablas():
    """Crea todas las tablas en la base de datos"""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Devuelve una sesión de base de datos"""
    with Session(engine) as session:
        yield session