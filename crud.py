from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import and_

import models
import schemas
from security import get_password_hash, verify_password

async def get_user_by_email(db: AsyncSession, email: str):
    """Busca un usuario por su email."""
    result = await db.execute(select(models.User).filter(models.User.email == email))
    return result.scalars().first()

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    """Crea un nuevo usuario en la base de datos."""
    # Encripta la contraseña antes de guardarla
    hashed_password = get_password_hash(user.password)
    
    # Crea un nuevo objeto de usuario para la base de datos
    db_user = models.User(
        email=user.email,
        name=user.nombre,
        hashed_password=hashed_password
    )
    
    # Añade el nuevo usuario a la "sesión" y lo guarda en la BD
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user


async def authenticate_user(db: AsyncSession, email: str, password: str):
    """Valida credenciales de usuario."""
    user = await get_user_by_email(db, email=email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


async def create_finca(db: AsyncSession, owner_id: int, finca: schemas.FincaCreate):
    db_finca = models.Finca(
        nombre=finca.nombre,
        ubicacion=finca.ubicacion,
        area_hectareas=finca.area_hectareas,
        owner_id=owner_id,
    )
    db.add(db_finca)
    await db.commit()
    await db.refresh(db_finca)
    return db_finca


async def get_fincas_by_owner(db: AsyncSession, owner_id: int):
    result = await db.execute(select(models.Finca).filter(models.Finca.owner_id == owner_id))
    return result.scalars().all()


async def get_finca_by_id_and_owner(db: AsyncSession, finca_id: int, owner_id: int):
    result = await db.execute(
        select(models.Finca).filter(
            and_(models.Finca.id == finca_id, models.Finca.owner_id == owner_id)
        )
    )
    return result.scalars().first()


async def create_lote(db: AsyncSession, lote: schemas.LoteCreate):
    db_lote = models.Lote(
        nombre=lote.nombre,
        area_hectareas=lote.area_hectareas,
        tipo_suelo=lote.tipo_suelo,
        finca_id=lote.finca_id,
    )
    db.add(db_lote)
    await db.commit()
    await db.refresh(db_lote)
    return db_lote


async def get_lotes_by_owner(db: AsyncSession, owner_id: int):
    result = await db.execute(
        select(models.Lote)
        .join(models.Finca, models.Finca.id == models.Lote.finca_id)
        .filter(models.Finca.owner_id == owner_id)
    )
    return result.scalars().all()


async def get_lote_by_id_and_owner(db: AsyncSession, lote_id: int, owner_id: int):
    result = await db.execute(
        select(models.Lote)
        .join(models.Finca, models.Finca.id == models.Lote.finca_id)
        .filter(and_(models.Lote.id == lote_id, models.Finca.owner_id == owner_id))
    )
    return result.scalars().first()


async def create_cultivo(db: AsyncSession, cultivo: schemas.CultivoCreate):
    db_cultivo = models.Cultivo(
        nombre=cultivo.nombre,
        fecha_siembra=cultivo.fecha_siembra,
        area_hectareas=cultivo.area_hectareas,
        estado=cultivo.estado,
        humedad_suelo=cultivo.humedad_suelo,
        temperatura_promedio=cultivo.temperatura_promedio,
        precipitacion_semana=cultivo.precipitacion_semana,
        lote_id=cultivo.lote_id,
    )
    db.add(db_cultivo)
    await db.commit()
    await db.refresh(db_cultivo)
    return db_cultivo


async def get_cultivos_by_owner(db: AsyncSession, owner_id: int):
    result = await db.execute(
        select(models.Cultivo)
        .join(models.Lote, models.Lote.id == models.Cultivo.lote_id)
        .join(models.Finca, models.Finca.id == models.Lote.finca_id)
        .filter(models.Finca.owner_id == owner_id)
    )
    return result.scalars().all()


async def get_cultivo_by_id_and_owner(db: AsyncSession, cultivo_id: int, owner_id: int):
    result = await db.execute(
        select(models.Cultivo)
        .join(models.Lote, models.Lote.id == models.Cultivo.lote_id)
        .join(models.Finca, models.Finca.id == models.Lote.finca_id)
        .filter(and_(models.Cultivo.id == cultivo_id, models.Finca.owner_id == owner_id))
    )
    return result.scalars().first()
