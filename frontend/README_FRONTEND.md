# Frontend - Proyecto 9 Metro y homicidios

Interfaz web en HTML, CSS y JavaScript puro para visualizar estaciones de metro, homicidios y consultas por radio en Leaflet.

## Requisitos

- Backend FastAPI ejecutandose en `http://localhost:8000`
- Navegador moderno con acceso a internet para cargar Leaflet desde CDN

## Uso

1. Inicia el backend:

```bash
cd backend
uvicorn main:app --reload
```

2. Abre `frontend/index.html` en el navegador.

Tambien puedes servir la carpeta con un servidor local, por ejemplo:

```bash
cd frontend
python -m http.server 5500
```

Y abrir `http://localhost:5500`.

## Flujo de la interfaz

- Al cargar, solicita `/stations` y `/homicides`.
- Al escribir en el buscador, solicita `/stations/search?q=texto&limit=10`.
- Al consultar, solicita `/stations/{station_id}/homicides/nearby?radius=radio`.
- Leaflet pinta estaciones, homicidios, estacion seleccionada, buffer y homicidios cercanos.
