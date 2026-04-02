from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select
from contextlib import asynccontextmanager
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

# Importar desde db.py
from db import crear_tablas, get_session, Usuario, Libro

# ========== ESQUEMAS PYDANTIC (para validación) ==========
class UsuarioBase(BaseModel):
    nombre: str
    email: str

class UsuarioCreate(UsuarioBase):
    pass

class UsuarioResponse(UsuarioBase):
    id: int
    fecha_registro: datetime

    class Config:
        from_attributes = True

class LibroBase(BaseModel):
    titulo: str
    autor: str
    anio_publicacion: int

class LibroCreate(LibroBase):
    usuario_id: Optional[int] = None

class LibroResponse(LibroBase):
    id: int
    usuario_id: Optional[int] = None

    class Config:
        from_attributes = True

# ========== INICIALIZAR FASTAPI ==========
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al iniciar: crear tablas
    crear_tablas()
    print("✅ Base de datos conectada y tablas creadas")
    yield
    # Al cerrar
    print("🔄 Cerrando aplicación...")

app = FastAPI(
    title="API de Usuarios y Libros",
    description="CRUD completo con FastAPI y RDS PostgreSQL",
    version="1.0.0",
    lifespan=lifespan
)

# ========== RUTAS PARA USUARIOS ==========
@app.get("/usuarios/", response_model=List[UsuarioResponse])
def listar_usuarios(session: Session = Depends(get_session)):
    """Obtener todos los usuarios"""
    usuarios = session.exec(select(Usuario)).all()
    return usuarios

@app.get("/usuarios/{usuario_id}", response_model=UsuarioResponse)
def obtener_usuario(usuario_id: int, session: Session = Depends(get_session)):
    """Obtener un usuario por ID"""
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario

@app.post("/usuarios/", response_model=UsuarioResponse, status_code=201)
def crear_usuario(usuario: UsuarioCreate, session: Session = Depends(get_session)):
    """Crear un nuevo usuario"""
    # Verificar si el email ya existe
    existe = session.exec(select(Usuario).where(Usuario.email == usuario.email)).first()
    if existe:
        raise HTTPException(status_code=400, detail="Email ya registrado")
    
    db_usuario = Usuario(**usuario.model_dump())
    session.add(db_usuario)
    session.commit()
    session.refresh(db_usuario)
    return db_usuario

@app.put("/usuarios/{usuario_id}", response_model=UsuarioResponse)
def actualizar_usuario(usuario_id: int, usuario: UsuarioCreate, session: Session = Depends(get_session)):
    """Actualizar un usuario existente"""
    db_usuario = session.get(Usuario, usuario_id)
    if not db_usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    db_usuario.nombre = usuario.nombre
    db_usuario.email = usuario.email
    session.commit()
    session.refresh(db_usuario)
    return db_usuario

@app.delete("/usuarios/{usuario_id}", status_code=204)
def eliminar_usuario(usuario_id: int, session: Session = Depends(get_session)):
    """Eliminar un usuario"""
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    session.delete(usuario)
    session.commit()
    return None

# ========== RUTAS PARA LIBROS ==========
@app.get("/libros/", response_model=List[LibroResponse])
def listar_libros(session: Session = Depends(get_session)):
    """Obtener todos los libros"""
    libros = session.exec(select(Libro)).all()
    return libros

@app.get("/libros/{libro_id}", response_model=LibroResponse)
def obtener_libro(libro_id: int, session: Session = Depends(get_session)):
    """Obtener un libro por ID"""
    libro = session.get(Libro, libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro

@app.get("/usuarios/{usuario_id}/libros/", response_model=List[LibroResponse])
def listar_libros_de_usuario(usuario_id: int, session: Session = Depends(get_session)):
    """Obtener todos los libros de un usuario específico"""
    libros = session.exec(select(Libro).where(Libro.usuario_id == usuario_id)).all()
    return libros

@app.post("/libros/", response_model=LibroResponse, status_code=201)
def crear_libro(libro: LibroCreate, session: Session = Depends(get_session)):
    """Crear un nuevo libro"""
    # Si se asigna a un usuario, verificar que existe
    if libro.usuario_id:
        usuario = session.get(Usuario, libro.usuario_id)
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    db_libro = Libro(**libro.model_dump())
    session.add(db_libro)
    session.commit()
    session.refresh(db_libro)
    return db_libro

@app.put("/libros/{libro_id}", response_model=LibroResponse)
def actualizar_libro(libro_id: int, libro: LibroCreate, session: Session = Depends(get_session)):
    """Actualizar un libro existente"""
    db_libro = session.get(Libro, libro_id)
    if not db_libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    # Si se asigna a un usuario, verificar que existe
    if libro.usuario_id:
        usuario = session.get(Usuario, libro.usuario_id)
        if not usuario:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    db_libro.titulo = libro.titulo
    db_libro.autor = libro.autor
    db_libro.anio_publicacion = libro.anio_publicacion
    db_libro.usuario_id = libro.usuario_id
    session.commit()
    session.refresh(db_libro)
    return db_libro

@app.delete("/libros/{libro_id}", status_code=204)
def eliminar_libro(libro_id: int, session: Session = Depends(get_session)):
    """Eliminar un libro"""
    libro = session.get(Libro, libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    
    session.delete(libro)
    session.commit()
    return None

# ========== RUTAS ADICIONALES ==========
@app.get("/")
def root():
    return {
        "message": "API de Usuarios y Libros funcionando",
        "docs": "/docs",
        "endpoints": {
            "usuarios": "/usuarios/",
            "libros": "/libros/"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "OK", "database": "conectada"}