from pydantic import BaseModel, ConfigDict, EmailStr, Field
from datetime import date 

# Este es el "molde" para los datos que el usuario enviará al registrarse
class UserCreate(BaseModel):
    email: EmailStr
    nombre: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=128)

# Este es el "molde" para los datos que devolveremos al usuario (sin la contraseña)
class User(BaseModel):
    id: int
    email: EmailStr
    nombre: str

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str


class FincaCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    ubicacion: str = Field(min_length=2, max_length=160)
    area_hectareas: float = Field(gt=0, le=50000)


class Finca(BaseModel):
    id: int
    nombre: str
    ubicacion: str
    area_hectareas: float

    model_config = ConfigDict(from_attributes=True)


class LoteCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    area_hectareas: float = Field(gt=0, le=10000)
    tipo_suelo: str = Field(min_length=2, max_length=80)
    finca_id: int


class Lote(BaseModel):
    id: int
    nombre: str
    area_hectareas: float
    tipo_suelo: str
    finca_id: int

    model_config = ConfigDict(from_attributes=True)


class CultivoCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    fecha_siembra: date
    area_hectareas: float = Field(gt=0, le=10000)
    estado: str = Field(default="siembra", min_length=2, max_length=60)
    humedad_suelo: float | None = Field(default=None, ge=0, le=100)
    temperatura_promedio: float | None = Field(default=None, ge=-20, le=60)
    precipitacion_semana: float | None = Field(default=None, ge=0, le=2000)
    lote_id: int


class Cultivo(BaseModel):
    id: int
    nombre: str
    fecha_siembra: date
    area_hectareas: float
    estado: str
    humedad_suelo: float | None
    temperatura_promedio: float | None
    precipitacion_semana: float | None
    lote_id: int

    model_config = ConfigDict(from_attributes=True)


class Recomendacion(BaseModel):
    categoria: str
    prioridad: str
    mensaje: str
