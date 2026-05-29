# Proyecto 9 - Análisis espacial de homicidios alrededor de estaciones de metro

Aplicacion web academica para consultar homicidios ocurridos alrededor de estaciones de metro en Nueva York usando PostgreSQL/PostGIS, FastAPI y Leaflet.

## Arquitectura

- **PostgreSQL/PostGIS**: almacena datos espaciales y expone funciones SQL en el esquema `api`.
- **FastAPI**: publica endpoints REST para consumir esas funciones.
- **Frontend HTML/CSS/JS**: interfaz web sin frameworks pesados.
- **Leaflet**: visualizacion interactiva de estaciones, homicidios y radios de consulta.

## Estructura

```text
proyecto/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── requirements.txt
│   ├── Pipfile
│   ├── .env.example
│   └── README_BACKEND.md
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── README_FRONTEND.md
└── README.md
```

## Requisitos

- Python 3.10 o superior
- PostgreSQL con PostGIS
- Base de datos local `proyecto9_metro_homicidios`
- Navegador moderno

## Ejecutar backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

La API quedara en `http://localhost:8000`.

## Abrir frontend

Abre directamente:

```text
frontend/index.html
```

O sirve la carpeta:

```bash
cd frontend
python -m http.server 5500
```

Luego entra a `http://localhost:5500`.

## Endpoints disponibles

- `GET /`
- `GET /health`
- `GET /stations`
- `GET /homicides`
- `GET /stations/search?q=texto&limit=20`
- `GET /stations/{station_id}/homicides/count?radius=500`
- `GET /stations/{station_id}/homicides/nearby?radius=500`

## Flujo general

1. El frontend solicita estaciones y homicidios al backend.
2. FastAPI ejecuta funciones SQL del esquema `api`.
3. PostgreSQL/PostGIS responde datos y GeoJSON.
4. Leaflet pinta la informacion en el mapa.
5. El usuario busca una estacion, define un radio y consulta homicidios cercanos.

## Seguridad

- En produccion no uses el usuario `postgres` para la API.
- En produccion no dejes contrasenas visibles ni valores sensibles en archivos versionados.
- Crea un usuario limitado con permisos solo sobre las funciones necesarias del esquema `api`.
