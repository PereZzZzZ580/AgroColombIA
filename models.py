from sqlalchemy import Column, Date, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    fincas = relationship("Finca", back_populates="owner", cascade="all, delete-orphan")

    @property
    def nombre(self):
        return self.name


class Finca(Base):
    __tablename__ = "fincas"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    ubicacion = Column(String, nullable=False)
    area_hectareas = Column(Float, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    owner = relationship("User", back_populates="fincas")
    lotes = relationship("Lote", back_populates="finca", cascade="all, delete-orphan")


class Lote(Base):
    __tablename__ = "lotes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    area_hectareas = Column(Float, nullable=False)
    tipo_suelo = Column(String, nullable=False)
    finca_id = Column(Integer, ForeignKey("fincas.id"), nullable=False)

    finca = relationship("Finca", back_populates="lotes")
    cultivos = relationship("Cultivo", back_populates="lote", cascade="all, delete-orphan")


class Cultivo(Base):
    __tablename__ = "cultivos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, nullable=False)
    fecha_siembra = Column(Date, nullable=False)
    area_hectareas = Column(Float, nullable=False)
    estado = Column(String, nullable=False, default="siembra")
    humedad_suelo = Column(Float, nullable=True)
    temperatura_promedio = Column(Float, nullable=True)
    precipitacion_semana = Column(Float, nullable=True)
    lote_id = Column(Integer, ForeignKey("lotes.id"), nullable=False)

    lote = relationship("Lote", back_populates="cultivos")
