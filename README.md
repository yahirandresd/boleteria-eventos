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

### 3. Levantar PostgreSQL

```powershell
docker compose up -d --wait
```

La primera vez, el contenedor crea la base y aplica `src/datos/esquema.sql`. Usa el puerto **5433** del equipo para no chocar con un PostgreSQL instalado localmente, y solo acepta conexiones desde el propio equipo.

### 4. Cargar los datos de demostración

```powershell
python src/datos/cargar_demostracion.py
```

Carga los eventos de demostración y las reservas que necesitan los escenarios. Se puede ejecutar todas las veces que haga falta: borra y vuelve a cargar solo los eventos `demo-...`. Los estudiantes y egresados del SIA simulado están en `src/adaptadores/salida/sia/datos_sia.json`.

### 5. Ejecutar la aplicación

```powershell
uvicorn main:app --app-dir src --reload
```

| Pantalla | Dirección |
|----------|-----------|
| Cartelera | http://127.0.0.1:8000/cartelera |
| Reservar boletas | http://127.0.0.1:8000/reserva |
| Reloj de demostración (solo con `RelojControlable`) | http://127.0.0.1:8000/demostracion/reloj |

Los datos de demostración están pensados para el **10 de diciembre de 2026 a las 10:00** (hora de Colombia). Antes de probar los escenarios, adelanta el reloj a esa hora en la pantalla de demostración. El reloj controlable vive en memoria: si se adelantó, se reinicia la aplicación y se vuelve a ejecutar el paso 4.

### Volver a empezar

```powershell
docker compose down -v
docker compose up -d --wait
python src/datos/cargar_demostracion.py
```

`down -v` borra la base. Es necesario cuando cambia `src/datos/esquema.sql`, porque no hay migraciones (DT-06).
