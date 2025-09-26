from passlib.context import CryptContext

# Creamos el "contexto" de encriptación, especificando el algoritmo (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """Genera el hash de una contraseña en texto plano."""
    return pwd_context.hash(password)