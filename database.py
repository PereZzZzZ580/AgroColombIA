from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

# URL de conexión para SQLite.
# aiosqlite es el driver que funciona con asyncio.
# ./agro_app.db es el nombre del archivo que se creará.
DATABASE_URL = "sqlite+aiosqlite:///./agro_app.db"

# El "motor" de la base de datos
engine = create_async_engine(DATABASE_URL, echo=True)

# Creador de sesiones para interactuar con la BD
SessionLocal = async_sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base para nuestros modelos de datos (las tablas)
Base = declarative_base()