# Backend

Backend FastAPI del Proyecto 9. La documentacion completa de instalacion, ejecucion, endpoints, configuracion de base de datos y flujo tecnico se encuentra en el `README.md` principal del repositorio.

## Ejecucion rapida

```bash
cd backend
python -m pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

La API queda disponible en:

- `http://localhost:8000`
- `http://localhost:8000/docs`
- `http://localhost:8000/health`
