from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

import models
import schemas
import crud
from database import engine, SessionLocal

# Crea la instancia de la aplicación
app = FastAPI()

# Evento de inicio para crear las tablas
@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)

# --- NUEVA FUNCIÓN: Dependencia para la sesión de BD ---
async def get_db():
    """Crea una sesión de base de datos por cada petición."""
    async with SessionLocal() as session:
        yield session

# --- NUEVO ENDPOINT: Registro de Usuario ---
@app.post("/usuarios/", response_model=schemas.User)
async def create_user_endpoint(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = await crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")
    return await crud.create_user(db=db, user=user)


# Endpoint principal (modificado para ser asíncrono)
@app.get("/")
async def read_root():
    return {"status": "Servidor del backend funcionando!"}

# Endpoint de cultivos (aún no funcional con BD)
@app.post("/cultivos")
def crear_cultivo(cultivo: schemas.Cultivo): # Usamos el schema de Cultivo
    return {"status": "Cultivo recibido!", "data": cultivo}