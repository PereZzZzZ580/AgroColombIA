# AgroColombIA Backend

Backend inicial en FastAPI para apoyar a agricultores con registro de usuarios y autenticación JWT.

## Requisitos

- Python 3.13+
- Poetry

## Ejecutar

```bash
poetry install
poetry run uvicorn main:app --reload
```

## Endpoints principales

- `GET /` estado del servidor
- `POST /usuarios/` registro de usuario
- `POST /token` login y entrega de token JWT
- `GET /usuarios/me` perfil del usuario autenticado

## Fase 2 (MVP agrícola)

Todos estos endpoints requieren `Authorization: Bearer <token>`:

- `POST /fincas/` crear finca
- `GET /fincas/` listar fincas del usuario
- `POST /lotes/` crear lote dentro de una finca del usuario
- `GET /lotes/` listar lotes del usuario
- `POST /cultivos/` crear cultivo en un lote del usuario
- `GET /cultivos/` listar cultivos del usuario
- `GET /cultivos/{cultivo_id}/recomendaciones` recomendaciones por reglas (riego/sanidad/nutrición)
