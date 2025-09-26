from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

import models
import schemas
from security import get_password_hash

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
        nombre=user.nombre,
        hashed_password=hashed_password
    )
    
    # Añade el nuevo usuario a la "sesión" y lo guarda en la BD
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user