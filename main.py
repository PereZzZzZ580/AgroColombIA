from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

import models
import schemas
import crud
from database import engine, SessionLocal
from security import ALGORITHM, SECRET_KEY, create_access_token, oauth2_scheme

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
@app.post("/usuarios/", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
async def create_user_endpoint(user: schemas.UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = await crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")
    return await crud.create_user(db=db, user=user)


@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    user = await crud.authenticate_user(db, email=form_data.username, password=form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña inválidos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    user = await crud.get_user_by_email(db, email=email)
    if not user:
        raise credentials_exception
    return user


@app.get("/usuarios/me", response_model=schemas.User)
async def read_users_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.post("/fincas/", response_model=schemas.Finca, status_code=status.HTTP_201_CREATED)
async def create_finca_endpoint(
    finca: schemas.FincaCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return await crud.create_finca(db=db, owner_id=current_user.id, finca=finca)


@app.get("/fincas/", response_model=list[schemas.Finca])
async def list_fincas_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return await crud.get_fincas_by_owner(db=db, owner_id=current_user.id)


@app.post("/lotes/", response_model=schemas.Lote, status_code=status.HTTP_201_CREATED)
async def create_lote_endpoint(
    lote: schemas.LoteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    finca = await crud.get_finca_by_id_and_owner(db=db, finca_id=lote.finca_id, owner_id=current_user.id)
    if not finca:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Finca no encontrada para el usuario autenticado",
        )
    return await crud.create_lote(db=db, lote=lote)


@app.get("/lotes/", response_model=list[schemas.Lote])
async def list_lotes_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return await crud.get_lotes_by_owner(db=db, owner_id=current_user.id)


# Endpoint principal (modificado para ser asíncrono)
@app.get("/")
async def read_root():
    return {"status": "Servidor del backend funcionando!"}


@app.post("/cultivos/", response_model=schemas.Cultivo, status_code=status.HTTP_201_CREATED)
async def create_cultivo_endpoint(
    cultivo: schemas.CultivoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    lote = await crud.get_lote_by_id_and_owner(db=db, lote_id=cultivo.lote_id, owner_id=current_user.id)
    if not lote:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lote no encontrado para el usuario autenticado",
        )
    return await crud.create_cultivo(db=db, cultivo=cultivo)


@app.get("/cultivos/", response_model=list[schemas.Cultivo])
async def list_cultivos_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return await crud.get_cultivos_by_owner(db=db, owner_id=current_user.id)


@app.get("/cultivos/{cultivo_id}/recomendaciones", response_model=list[schemas.Recomendacion])
async def get_recomendaciones_cultivo(
    cultivo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    cultivo = await crud.get_cultivo_by_id_and_owner(db=db, cultivo_id=cultivo_id, owner_id=current_user.id)
    if not cultivo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cultivo no encontrado para el usuario autenticado",
        )

    recomendaciones: list[schemas.Recomendacion] = []
    dias_desde_siembra = (date.today() - cultivo.fecha_siembra).days

    if cultivo.humedad_suelo is not None:
        if cultivo.humedad_suelo < 30:
            recomendaciones.append(
                schemas.Recomendacion(
                    categoria="riego",
                    prioridad="alta",
                    mensaje="Humedad de suelo baja. Programa riego en las próximas 24 horas.",
                )
            )
        elif cultivo.humedad_suelo > 85:
            recomendaciones.append(
                schemas.Recomendacion(
                    categoria="sanidad",
                    prioridad="media",
                    mensaje="Humedad alta. Revisa drenaje y monitorea riesgo de hongos.",
                )
            )

    if cultivo.temperatura_promedio is not None and cultivo.temperatura_promedio > 34:
        recomendaciones.append(
            schemas.Recomendacion(
                categoria="estrés térmico",
                prioridad="media",
                mensaje="Temperatura elevada. Prioriza riego temprano y cobertura de suelo.",
            )
        )

    if cultivo.precipitacion_semana is not None and cultivo.precipitacion_semana > 120:
        recomendaciones.append(
            schemas.Recomendacion(
                categoria="sanidad",
                prioridad="media",
                mensaje="Lluvia semanal alta. Incrementa monitoreo de plagas y enfermedades.",
            )
        )

    if dias_desde_siembra >= 30:
        recomendaciones.append(
            schemas.Recomendacion(
                categoria="nutrición",
                prioridad="baja",
                mensaje="Evalúa plan de fertilización de sostenimiento según análisis de suelo.",
            )
        )

    if not recomendaciones:
        recomendaciones.append(
            schemas.Recomendacion(
                categoria="seguimiento",
                prioridad="baja",
                mensaje="Condiciones estables. Mantén monitoreo semanal del lote.",
            )
        )

    return recomendaciones
