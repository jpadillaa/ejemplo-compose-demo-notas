# Tablero de notas

Aplicación web para crear, consultar y eliminar notas rápidas. Desarrollada con FastAPI y PostgreSQL.

## Funcionalidades

- Crear notas con contenido de hasta 300 caracteres
- Visualizar todas las notas en un tablero ordenado por fecha
- Eliminar notas individuales
- Inspeccionar la base de datos mediante Adminer

## Estructura del proyecto

```
notas/
├── app/
│   ├── main.py
│   └── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env
└── .gitignore
```

## Requisitos

- Python 3.12
- PostgreSQL 16

## Variables de entorno

El archivo `.env` debe contener las siguientes variables (no incluido en el repositorio por seguridad):

```
POSTGRES_USER=app
POSTGRES_PASSWORD=secreto123
POSTGRES_DB=notasdb
```
