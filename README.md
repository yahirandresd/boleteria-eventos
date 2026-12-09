# Sistema de boletería para los eventos culturales de la universidad

Proyecto final de Arquitectura de Soluciones de Software, Universidad de Caldas.

Sistema web para publicar eventos culturales y reservar, pagar y recibir boletas en línea. Su arquitectura debe permitir cambiar la pasarela de pago y el servicio de mensajería sin modificar el dominio ni los casos de uso.

## Estructura

| Ruta | Contenido |
|------|-----------|
| `docs/` | Visión, drivers, arquitectura y declaración de uso de IA |
| `docs/adr/` | Registros de decisiones de arquitectura |
| `docs/vistas/` | Vistas 4+1 y diagramas de secuencia |
| `docs/equipo/` | Normas y roles TSPi |
| `docs/ceremonias/` | Actas de cada iteración |
| `specs/` | Una carpeta por caso de uso (`NNN-nombre/`) |
| `prompts/` | Prompts de la plantilla SDD del curso |
| `src/` | Código fuente |

## Instalación y ejecución

### Requisitos

- [Python 3.12](https://www.python.org/downloads/) (ADR-002).
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) con Docker Compose, para PostgreSQL 18 (ADR-011). Sin Docker, `DATABASE_URL` puede apuntar a otro PostgreSQL al que se le aplique `src/datos/esquema.sql`.
- Git.

Los comandos son para PowerShell en Windows y se ejecutan desde la raíz del repositorio.

### 1. Instalar las dependencias

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En Linux o macOS se activa con `source .venv/bin/activate`.

### 2. Configurar los adaptadores

```powershell
Copy-Item .env.example .env
```

`.env` indica la base de datos y qué adaptador usa cada puerto (ADR-007). Con los valores de ejemplo se usan el SIA simulado y el reloj controlable de la demostración. Para cambiar un adaptador se edita `.env`, sin tocar el código.

Genera una clave propia para firmar la sesión del organizador.

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Antes de arrancar la aplicación, abre `.env` y reemplaza `CAMBIAR-POR-UN-SECRETO-PROPIO` por el resultado. Si tu `.env` todavía no tiene esa variable, agrega `CLAVE_SESION=` seguido del resultado. La clave debe tener al menos 32 caracteres y la aplicación rechaza el marcador.

### 3. Levantar PostgreSQL

```powershell
docker compose up -d --wait
```

La primera vez, el contenedor crea la base y aplica `src/datos/esquema.sql`. Usa el puerto **5433** del equipo para no chocar con un PostgreSQL instalado localmente, y solo acepta conexiones desde el propio equipo.

### 4. Cargar los datos de demostración

```powershell
python src/datos/cargar_demostracion.py
```

Carga los eventos y las reservas de demostración, y crea o actualiza la cuenta ficticia `organizador.demo` con la contraseña `Demo-Ficticia-2026`. Al repetir la carga, se reemplazan los eventos `demo-...` y se restablece la cuenta de demostración. Los estudiantes y egresados del SIA simulado están en `src/adaptadores/salida/sia/datos_sia.json`.

### 5. Ejecutar la aplicación

```powershell
uvicorn main:app --app-dir src --reload
```

| Pantalla | Dirección |
|----------|-----------|
| Cartelera | http://127.0.0.1:8000/cartelera |
| Reservar boletas | http://127.0.0.1:8000/reserva |
| Ingreso del organizador | http://127.0.0.1:8000/ingreso |
| Reloj de demostración (solo con `RelojControlable`) | http://127.0.0.1:8000/demostracion/reloj |

Los datos de demostración están pensados para el **10 de diciembre de 2026 a las 10:00** (hora de Colombia). Antes de probar los escenarios, ingresa como organizador y adelanta el reloj a esa hora en la pantalla de demostración. El reloj controlable vive en memoria: si se adelantó, se reinicia la aplicación y se vuelve a ejecutar el paso 4.

### Recrear una base de demostración existente

Recrea la base de demostración cuando cambie `src/datos/esquema.sql`. Si el volumen se creó antes de CU-12, este paso incorpora la tabla `organizadores`. PostgreSQL aplica el esquema al crear un volumen nuevo y el proyecto no tiene migraciones (DT-06).

**`docker compose down -v` elimina el volumen y todos los datos de esa base.** Usa este procedimiento solo con una base de demostración que puedas descartar.

```powershell
docker compose down -v
docker compose up -d --wait
python src/datos/cargar_demostracion.py
```
