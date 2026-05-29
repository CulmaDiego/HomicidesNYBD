from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ASSETS = DOCS / "assets"
OUTPUT = DOCS / "Informe_Proyecto9.docx"

BLUE = "0F2A44"
ALT_ROW = "F7FAFC"
CODE_BG = "F5F7FA"


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def format_header_cell(cell) -> None:
    shade(cell, BLUE)
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)


def style_table(table) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row_index, row in enumerate(table.rows):
        for cell in row.cells:
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if row_index == 0:
                format_header_cell(cell)
            elif row_index % 2 == 0:
                shade(cell, ALT_ROW)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(2)
                paragraph.paragraph_format.space_before = Pt(2)
                for run in paragraph.runs:
                    run.font.size = Pt(9)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for index, header in enumerate(headers):
        table.rows[0].cells[index].text = header
    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cells[index].text = value
    style_table(table)


def add_code(doc: Document, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    shade(cell, CODE_BG)
    run = cell.paragraphs[0].add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(31, 45, 61)


def add_bullet(doc: Document, text: str) -> None:
    doc.add_paragraph(text, style="List Bullet")


def add_number(doc: Document, text: str) -> None:
    doc.add_paragraph(text, style="List Number")


def add_caption(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(90, 90, 90)


def configure(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

    styles = doc.styles
    styles["Normal"].font.name = "Calibri"
    styles["Normal"].font.size = Pt(10.5)
    for name, size in [
        ("Title", 22),
        ("Heading 1", 16),
        ("Heading 2", 13),
        ("Heading 3", 11),
    ]:
        styles[name].font.name = "Calibri"
        styles[name].font.size = Pt(size)
        styles[name].font.bold = True
        styles[name].font.color.rgb = RGBColor.from_string(BLUE)

    footer = section.footer.paragraphs[0]
    footer.text = "Proyecto 9 - Analisis espacial de homicidios y estaciones de metro"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Pt(8)
    footer.runs[0].font.color.rgb = RGBColor(100, 100, 100)


def add_cover(doc: Document) -> None:
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Informe tecnico del proyecto")
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(BLUE)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("Analisis espacial de homicidios alrededor de estaciones de metro")
    run.font.size = Pt(17)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(BLUE)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run(
        "Aplicacion web academica con PostgreSQL/PostGIS, FastAPI, JavaScript y Leaflet"
    ).font.size = Pt(12)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run("Fecha: 29 de mayo de 2026").font.size = Pt(11)

    image = ASSETS / "interfaz_consulta_proyecto9.png"
    if image.exists():
        doc.add_paragraph()
        picture = doc.add_paragraph()
        picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
        picture.add_run().add_picture(str(image), width=Inches(6.6))
        add_caption(doc, "Figura 1. Interfaz principal con consulta espacial ejecutada.")

    doc.add_page_break()


def add_contents(doc: Document) -> None:
    doc.add_heading("Contenido del informe", level=1)
    for item in [
        "1. Resumen ejecutivo",
        "2. Objetivo del proyecto",
        "3. Arquitectura general",
        "4. Estructura de carpetas y archivos",
        "5. Base de datos y funciones SQL consumidas",
        "6. Backend FastAPI",
        "7. Frontend web con Leaflet",
        "8. Flujo funcional de la aplicacion",
        "9. Ejecucion local del proyecto",
        "10. Validaciones, manejo de errores y seguridad",
        "11. Pruebas realizadas y conclusiones",
    ]:
        add_bullet(doc, item)


def add_architecture(doc: Document) -> None:
    doc.add_heading("1. Resumen ejecutivo", level=1)
    doc.add_paragraph(
        "El proyecto implementa una aplicacion web para analizar espacialmente "
        "homicidios ocurridos alrededor de estaciones de metro en Nueva York. "
        "La solucion permite cargar estaciones y homicidios en un mapa, buscar "
        "una estacion, definir un radio de influencia y consultar cuantos "
        "homicidios se encuentran dentro de esa distancia."
    )
    doc.add_paragraph(
        "El procesamiento espacial se apoya en funciones SQL existentes dentro "
        "de PostgreSQL/PostGIS. El backend actua como capa REST y el frontend "
        "presenta la experiencia interactiva al usuario."
    )

    doc.add_heading("2. Objetivo del proyecto", level=1)
    for item in [
        "Visualizar estaciones de metro y homicidios sobre un mapa interactivo.",
        "Buscar estaciones mediante autocompletado.",
        "Seleccionar una estacion y definir un radio en metros.",
        "Consultar el total de homicidios alrededor de la estacion seleccionada.",
        "Representar visualmente la estacion, el buffer de consulta y los homicidios cercanos.",
        "Mantener una arquitectura simple y entendible basada en backend, frontend y base de datos espacial.",
    ]:
        add_bullet(doc, item)

    doc.add_heading("3. Arquitectura general", level=1)
    doc.add_paragraph(
        "La arquitectura se divide en tres capas principales: base de datos "
        "espacial, API backend y cliente frontend. Cada capa tiene una "
        "responsabilidad definida, lo que facilita mantenimiento, pruebas y "
        "explicacion del sistema."
    )
    add_table(
        doc,
        ["Capa", "Tecnologia", "Responsabilidad"],
        [
            [
                "Base de datos",
                "PostgreSQL + PostGIS",
                "Almacena datos espaciales y ejecuta funciones SQL para devolver GeoJSON, conteos y consultas por radio.",
            ],
            [
                "Backend",
                "FastAPI + SQLAlchemy + psycopg",
                "Publica endpoints REST, valida parametros, consulta funciones SQL y normaliza respuestas JSON.",
            ],
            [
                "Frontend",
                "HTML + CSS + JavaScript",
                "Construye la interfaz de usuario, consume la API y gestiona la interaccion del usuario.",
            ],
            [
                "Mapa",
                "Leaflet + OpenStreetMap",
                "Renderiza capas de estaciones, homicidios, buffers y elementos resaltados.",
            ],
        ],
    )
    doc.add_paragraph("Flujo simplificado de datos:")
    add_code(
        doc,
        "Usuario -> Frontend JavaScript -> Backend FastAPI -> PostgreSQL/PostGIS -> Backend FastAPI -> Frontend Leaflet -> Mapa interactivo",
    )


def add_structure(doc: Document) -> None:
    doc.add_heading("4. Estructura de carpetas y archivos", level=1)
    add_code(
        doc,
        "proyecto/\n"
        "|-- backend/\n"
        "|   |-- main.py\n"
        "|   |-- database.py\n"
        "|   |-- requirements.txt\n"
        "|   |-- Pipfile\n"
        "|   |-- .env.example\n"
        "|   `-- README_BACKEND.md\n"
        "|-- frontend/\n"
        "|   |-- index.html\n"
        "|   |-- style.css\n"
        "|   |-- app.js\n"
        "|   `-- README_FRONTEND.md\n"
        "|-- docs/\n"
        "|   |-- Informe_Proyecto9.docx\n"
        "|   `-- assets/\n"
        "|-- .gitignore\n"
        "`-- README.md",
    )
    add_table(
        doc,
        ["Ruta", "Descripcion"],
        [
            ["README.md", "Documento principal del repositorio con arquitectura, requisitos, ejecucion, endpoints, flujo y seguridad."],
            [".gitignore", "Evita versionar entornos virtuales, archivos .env, caches, logs y artefactos temporales."],
            ["backend/", "Carpeta de la API REST construida con FastAPI."],
            ["frontend/", "Carpeta de la interfaz web construida con HTML, CSS, JavaScript y Leaflet."],
            ["docs/", "Carpeta de documentacion entregable del proyecto."],
            ["docs/assets/", "Imagenes utilizadas por el informe, como capturas de la interfaz."],
        ],
    )

    doc.add_heading("4.1 Carpeta backend", level=2)
    add_table(
        doc,
        ["Archivo", "Funcion dentro del proyecto"],
        [
            ["backend/main.py", "Define la aplicacion FastAPI, configura CORS, declara modelos Pydantic, helpers internos y todos los endpoints REST."],
            ["backend/database.py", "Centraliza la conexion a PostgreSQL, carga DATABASE_URL, crea el engine SQLAlchemy y normaliza valores retornados por la base."],
            ["backend/requirements.txt", "Lista las dependencias Python necesarias para instalar y ejecutar la API."],
            ["backend/Pipfile", "Alternativa de manejo de dependencias con Pipenv."],
            ["backend/.env.example", "Plantilla de variable DATABASE_URL para configuracion local."],
            ["backend/README_BACKEND.md", "Referencia rapida del backend y del README principal."],
        ],
    )

    doc.add_heading("4.2 Carpeta frontend", level=2)
    add_table(
        doc,
        ["Archivo", "Funcion dentro del proyecto"],
        [
            ["frontend/index.html", "Estructura semantica de la pagina: encabezado, panel de consulta, resultado, leyenda y contenedor del mapa."],
            ["frontend/style.css", "Define diseno visual, colores, layout responsive, tarjetas, botones, leyenda y estados."],
            ["frontend/app.js", "Contiene logica del mapa, consumo de API, autocompletado, consulta por radio y renderizado de resultados."],
            ["frontend/README_FRONTEND.md", "Referencia rapida para servir el frontend localmente."],
        ],
    )


def add_database(doc: Document) -> None:
    doc.add_heading("5. Base de datos y funciones SQL consumidas", level=1)
    doc.add_paragraph(
        "La base de datos esperada se llama proyecto9_metro_homicidios y debe "
        "tener PostGIS habilitado. El backend no calcula la geometria manualmente: "
        "delega las operaciones espaciales a funciones SQL preparadas en el esquema api."
    )
    add_table(
        doc,
        ["Funcion SQL", "Uso en la aplicacion", "Endpoint relacionado"],
        [
            ["api.estaciones_geojson()", "Devuelve todas las estaciones de metro en formato GeoJSON.", "GET /stations"],
            ["api.homicidios_geojson()", "Devuelve todos los homicidios en formato GeoJSON.", "GET /homicides"],
            ["api.buscar_estaciones(p_texto, p_limite)", "Busca estaciones por texto y limita resultados.", "GET /stations/search"],
            ["api.contar_homicidios_estacion(p_station_id, p_radio_metros)", "Cuenta homicidios dentro del radio alrededor de una estacion.", "GET /stations/{station_id}/homicides/count"],
            ["api.homicidios_cerca_geojson(p_station_id, p_radio_metros)", "Devuelve estacion, buffer y homicidios cercanos.", "GET /stations/{station_id}/homicides/nearby"],
        ],
    )


def add_backend(doc: Document) -> None:
    doc.add_heading("6. Backend FastAPI", level=1)
    doc.add_paragraph(
        "El backend comunica el frontend con PostgreSQL/PostGIS. Recibe "
        "peticiones HTTP, valida parametros, ejecuta consultas SQL parametrizadas, "
        "maneja errores y devuelve respuestas JSON/GeoJSON limpias."
    )
    doc.add_heading("6.1 Dependencias del backend", level=2)
    add_table(
        doc,
        ["Dependencia", "Uso"],
        [
            ["fastapi", "Framework principal para definir la API REST."],
            ["uvicorn", "Servidor ASGI utilizado para ejecutar FastAPI en desarrollo."],
            ["sqlalchemy", "Crea el motor de conexion y ejecuta sentencias SQL parametrizadas."],
            ["psycopg[binary]", "Driver PostgreSQL usado por SQLAlchemy."],
            ["python-dotenv", "Carga variables de entorno desde un archivo .env si existe."],
            ["pydantic", "Define modelos de respuesta y validacion de datos."],
        ],
    )

    doc.add_heading("6.2 backend/database.py", level=2)
    add_table(
        doc,
        ["Elemento", "Descripcion"],
        [
            ["DEFAULT_DATABASE_URL", "Cadena de conexion local por defecto a PostgreSQL/PostGIS."],
            ["DATABASE_URL", "Variable efectiva de conexion. Usa el entorno si existe; si no, usa el valor por defecto."],
            ["engine", "Motor SQLAlchemy con pool_pre_ping para verificar conexiones antes de reutilizarlas."],
            ["test_connection()", "Ejecuta SELECT 1 para comprobar conexion real con PostgreSQL."],
            ["parse_json_value(value)", "Convierte respuestas de la base en dict/list cuando llegan como JSON serializado, bytes o memoryview."],
            ["_normalize_value(value)", "Convierte Decimal a int/float y normaliza estructuras anidadas."],
            ["row_to_dict(row)", "Transforma filas SQLAlchemy en diccionarios aptos para JSON."],
        ],
    )

    doc.add_heading("6.3 backend/main.py", level=2)
    add_table(
        doc,
        ["Elemento", "Descripcion"],
        [
            ["app", "Instancia principal de FastAPI con titulo, descripcion y version."],
            ["CORSMiddleware", "Permite que el frontend local consuma la API desde puertos como 5500, 5173 y 8000."],
            ["StationSearchResult", "Modelo Pydantic para resultados de busqueda de estaciones."],
            ["HomicideCountResponse", "Modelo Pydantic para la respuesta del conteo de homicidios."],
            ["_database_function_error(resource)", "Construye errores HTTP 500 legibles cuando una funcion SQL falla."],
            ["_first_value(row, *keys)", "Busca el primer campo disponible entre varios nombres posibles."],
            ["_station_id_candidates(station_id)", "Intenta consultar station_id como entero y como texto para tolerar tipos distintos."],
            ["_query_geojson(sql, resource)", "Ejecuta funciones GeoJSON y normaliza su respuesta."],
            ["_execute_station_radius_query(...)", "Ejecuta consultas que requieren station_id y radius, con manejo de errores SQL."],
        ],
    )

    doc.add_heading("6.4 Endpoints REST", level=2)
    add_table(
        doc,
        ["Metodo", "Ruta", "Funcion Python", "Descripcion"],
        [
            ["GET", "/", "root()", "Devuelve un mensaje simple que confirma que la API esta funcionando."],
            ["GET", "/health", "health()", "Prueba conexion real con PostgreSQL."],
            ["GET", "/stations", "get_stations()", "Ejecuta SELECT api.estaciones_geojson(); y devuelve GeoJSON."],
            ["GET", "/homicides", "get_homicides()", "Ejecuta SELECT api.homicidios_geojson(); y devuelve GeoJSON."],
            ["GET", "/stations/search", "search_stations()", "Busca estaciones por texto con q obligatorio y limit entre 1 y 50."],
            ["GET", "/stations/{station_id}/homicides/count", "count_homicides_near_station()", "Cuenta homicidios dentro del radio indicado, maximo 5000 m."],
            ["GET", "/stations/{station_id}/homicides/nearby", "get_nearby_homicides()", "Devuelve JSON completo con estacion, buffer y homicidios cercanos."],
        ],
    )


def add_frontend(doc: Document) -> None:
    doc.add_heading("7. Frontend web con Leaflet", level=1)
    doc.add_paragraph(
        "El frontend esta construido sin frameworks pesados. Usa HTML para la "
        "estructura, CSS para el diseno y JavaScript para la interaccion con la API y el mapa Leaflet."
    )
    doc.add_heading("7.1 index.html", level=2)
    add_table(
        doc,
        ["Seccion", "Responsabilidad"],
        [
            ["head", "Carga metadatos, Leaflet desde CDN, style.css y app.js."],
            ["header.app-header", "Muestra titulo y subtitulo del proyecto."],
            ["aside.control-panel", "Contiene buscador, radio, botones, indicador de carga, mensajes, resultado y leyenda."],
            ["section.map-shell", "Contiene el div #map donde Leaflet renderiza el mapa."],
            ["result-card", "Tarjeta que muestra estacion, total de homicidios, radio, distrito y rutas."],
        ],
    )

    doc.add_heading("7.2 style.css", level=2)
    add_table(
        doc,
        ["Grupo de estilos", "Funcion"],
        [
            [":root", "Define variables de color: azul oscuro, rojo, amarillo/naranja, grises y sombras."],
            [".app-header", "Da identidad visual al encabezado con fondo azul oscuro y borde amarillo."],
            [".app-layout", "Organiza panel lateral y mapa en grilla responsive."],
            [".control-panel", "Presenta el panel de consulta con fondo claro y scroll si es necesario."],
            [".query-section, .result-card, .legend", "Forman las tarjetas principales de la interfaz."],
            [".suggestions", "Muestra el panel flotante de autocompletado."],
            [".primary-button / .secondary-button", "Diferencian acciones principales y secundarias."],
            ["@media", "Ajusta layout y tamanos en pantallas medianas y pequenas."],
        ],
    )

    doc.add_heading("7.3 app.js", level=2)
    add_table(
        doc,
        ["Variable o capa", "Descripcion"],
        [
            ["API_BASE_URL", "URL base del backend: http://localhost:8000."],
            ["MAX_RADIUS_METERS", "Radio maximo permitido en el cliente: 5000 metros."],
            ["map", "Instancia Leaflet centrada inicialmente en Nueva York."],
            ["stationsLayer", "Capa GeoJSON para estaciones generales."],
            ["homicidesLayer", "Capa GeoJSON para homicidios generales."],
            ["bufferLayer", "Capa para el buffer/radio de consulta."],
            ["nearbyHomicidesLayer", "Capa para homicidios cercanos resaltados."],
            ["selectedStationLayer", "Capa para la estacion seleccionada resaltada."],
            ["selectedStation", "Estado global de la estacion elegida por el usuario."],
            ["searchTimer / searchController", "Controlan debounce y cancelacion de busquedas en autocompletado."],
        ],
    )

    doc.add_heading("7.4 Funciones JavaScript principales", level=2)
    add_table(
        doc,
        ["Funcion", "Responsabilidad"],
        [
            ["initialize()", "Carga estaciones y homicidios al iniciar la pagina y ajusta el mapa."],
            ["searchStations(query)", "Consulta /stations/search con debounce para alimentar sugerencias."],
            ["renderSuggestions(stations)", "Construye botones de sugerencia bajo el input de busqueda."],
            ["selectStation(station)", "Guarda la estacion seleccionada, centra el mapa y la resalta."],
            ["consultNearbyHomicides()", "Valida estacion/radio y consulta /homicides/nearby."],
            ["renderQueryResult(payload, radius)", "Pinta estacion, buffer e homicidios cercanos."],
            ["updateResult(payload, homicidesGeoJson, radius)", "Actualiza la tarjeta de resultado."],
            ["clearQuery()", "Limpia seleccion, buffer, homicidios cercanos y resultado."],
            ["clearMapQueryLayers()", "Borra capas temporales sin afectar capas generales."],
            ["fitQueryBounds(radius)", "Ajusta el zoom al area consultada."],
            ["addSelectedStationFallback()", "Dibuja la estacion desde lat/lon si la API no devuelve GeoJSON."],
            ["addRadiusFallback(radius)", "Dibuja un circulo Leaflet si la API no devuelve buffer."],
            ["bindStationPopup(feature, layer)", "Agrega popups y seleccion a estaciones."],
            ["bindHomicidePopup(feature, layer)", "Agrega popups a homicidios."],
            ["fetchJson(url, options)", "Centraliza fetch, parseo JSON y manejo de errores HTTP."],
            ["normalizeGeoJson(value)", "Convierte strings, geometries o arrays en GeoJSON utilizable por Leaflet."],
            ["extractProperties(value)", "Extrae propiedades de Feature o FeatureCollection."],
            ["countFeatures(geojson)", "Cuenta features cuando el total no viene explicito."],
            ["firstValue(source, keys)", "Obtiene el primer valor disponible entre nombres alternativos."],
            ["formatRoutes(routes)", "Convierte rutas en texto legible."],
            ["setLoading(isLoading)", "Muestra u oculta indicador de carga."],
            ["setStatus(message, type)", "Actualiza mensajes de estado y clases visuales."],
            ["escapeHtml(value)", "Evita inyectar HTML no deseado en popups."],
        ],
    )


def add_flow_and_run(doc: Document) -> None:
    doc.add_heading("8. Flujo funcional de la aplicacion", level=1)
    doc.add_paragraph("Carga inicial:")
    for item in [
        "El navegador abre el frontend desde http://localhost:5500 o desde index.html.",
        "initialize() solicita GET /stations y GET /homicides al backend.",
        "Leaflet pinta estaciones y homicidios generales en el mapa.",
        "El mapa ajusta el encuadre a las estaciones cargadas.",
    ]:
        add_number(doc, item)

    doc.add_paragraph("Busqueda, seleccion y consulta espacial:")
    for item in [
        "El usuario escribe al menos dos caracteres en el buscador.",
        "searchStations() consulta /stations/search?q=texto&limit=10.",
        "renderSuggestions() muestra coincidencias en una lista desplegable.",
        "Al seleccionar una estacion, selectStation() centra y resalta el punto.",
        "El usuario define un radio en metros.",
        "consultNearbyHomicides() valida estacion y radio.",
        "El frontend llama /stations/{station_id}/homicides/nearby?radius=radio.",
        "renderQueryResult() pinta estacion, buffer y homicidios cercanos.",
        "updateResult() muestra el total y metadatos en la tarjeta de resultado.",
    ]:
        add_number(doc, item)

    image = ASSETS / "interfaz_proyecto9.png"
    if image.exists():
        doc.add_paragraph()
        picture = doc.add_paragraph()
        picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
        picture.add_run().add_picture(str(image), width=Inches(6.6))
        add_caption(doc, "Figura 2. Pantalla inicial de la aplicacion web.")

    doc.add_heading("9. Ejecucion local del proyecto", level=1)
    doc.add_paragraph("La ejecucion recomendada usa dos terminales: una para la API y otra para servir el frontend.")
    doc.add_heading("9.1 Backend", level=2)
    add_code(
        doc,
        "cd backend\n"
        "python -m venv .venv\n"
        ".\\.venv\\Scripts\\Activate.ps1   # Windows PowerShell\n"
        "python -m pip install -r requirements.txt\n"
        "uvicorn main:app --reload --host 127.0.0.1 --port 8000",
    )
    doc.add_heading("9.2 Frontend", level=2)
    add_code(
        doc,
        "cd frontend\n"
        "python -m http.server 5500\n"
        "# Abrir http://localhost:5500 en el navegador",
    )


def add_validation_and_tests(doc: Document) -> None:
    doc.add_heading("10. Validaciones, manejo de errores y seguridad", level=1)
    doc.add_heading("10.1 Validaciones", level=2)
    for item in [
        "El parametro q de busqueda es obligatorio y no puede quedar vacio.",
        "limit tiene valor por defecto 20 y maximo 50 en el backend.",
        "radius debe ser entero positivo y no puede superar 5000 metros.",
        "El frontend valida seleccion de estacion antes de consultar homicidios cercanos.",
        "El frontend valida radio antes de llamar al backend.",
    ]:
        add_bullet(doc, item)

    doc.add_heading("10.2 Manejo de errores", level=2)
    for item in [
        "Si PostgreSQL no responde, /health retorna un error 503 con mensaje claro.",
        "Si una funcion SQL falla, el backend responde HTTP 500 sin exponer trazas internas.",
        "Si no hay estacion o resultado, el backend responde HTTP 404 con descripcion entendible.",
        "fetchJson() en el frontend interpreta errores HTTP y muestra el mensaje en la interfaz.",
    ]:
        add_bullet(doc, item)

    doc.add_heading("10.3 Seguridad", level=2)
    for item in [
        "La conexion se configura por DATABASE_URL.",
        "El archivo .env esta excluido por .gitignore.",
        "En produccion se recomienda usar un usuario PostgreSQL limitado, no el usuario postgres.",
        "escapeHtml() reduce riesgo de inyeccion HTML al construir popups desde datos externos.",
        "Las consultas SQL usan parametros de SQLAlchemy, no concatenacion directa de entradas del usuario.",
    ]:
        add_bullet(doc, item)

    doc.add_heading("11. Pruebas realizadas y conclusiones", level=1)
    doc.add_heading("11.1 Pruebas realizadas", level=2)
    add_table(
        doc,
        ["Prueba", "Resultado"],
        [
            ["Compilacion Python", "backend/main.py y backend/database.py compilaron correctamente con py_compile."],
            ["Validacion JavaScript", "frontend/app.js paso node --check sin errores de sintaxis."],
            ["Endpoint /health", "Respondio status ok y database connected con PostgreSQL activo."],
            ["Carga de estaciones", "GET /stations devolvio FeatureCollection con 491 estaciones."],
            ["Carga de homicidios", "GET /homicides devolvio FeatureCollection con 3982 homicidios."],
            ["Busqueda de estacion", "GET /stations/search?q=STA&limit=3 devolvio Stapleton como resultado."],
            ["Consulta por radio", "Para Stapleton con radio 500 m se obtuvo total_homicidios = 4."],
            ["Interfaz", "La busqueda, seleccion, consulta, resultado y ocultamiento del indicador de carga funcionaron correctamente."],
        ],
    )

    doc.add_heading("11.2 Conclusion", level=2)
    doc.add_paragraph(
        "El proyecto cumple el objetivo de integrar datos espaciales de "
        "PostgreSQL/PostGIS con una API FastAPI y un frontend web interactivo. "
        "La separacion entre backend, frontend y base de datos permite explicar "
        "claramente el flujo de informacion y facilita futuras mejoras."
    )
    doc.add_paragraph(
        "La aplicacion resultante es funcional para una entrega academica: "
        "permite visualizar capas generales, consultar homicidios cercanos a "
        "una estacion y presentar el resultado de forma clara tanto en mapa "
        "como en tarjeta de resumen."
    )


def main() -> None:
    doc = Document()
    configure(doc)
    add_cover(doc)
    add_contents(doc)
    add_architecture(doc)
    add_structure(doc)
    add_database(doc)
    add_backend(doc)
    add_frontend(doc)
    add_flow_and_run(doc)
    add_validation_and_tests(doc)
    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
