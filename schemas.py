from pydantic import BaseModel
from datetime import date 

# Modelo para los datos de un cultivo
class Cultivo(BaseModel):
    nombre: str
    fecha_siembra: date
    ubicacion: str

# Este es el "molde" para los datos que el usuario enviará al registrarse
class UserCreate(BaseModel):
    email: str
    nombre: str
    password: str

# Este es el "molde" para los datos que devolveremos al usuario (sin la contraseña)
class User(BaseModel):
    id: int
    email: str
    nombre: str

    class Config:
        from_attributes = True # Antes se llamaba orm_mode