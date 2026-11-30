# ADR-007: Elegir los adaptadores por configuración

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

Cambiar de adaptador significa no editar ningún archivo de código (RT-04, EAC-01, EAC-02, PA-06), y agregar uno no debe modificar el núcleo.

## Alternativas consideradas

- **A) Condicionales en `main.py`.** Simple, pero cada adaptador nuevo edita código existente.
- **B) Registro de nombres en una fábrica.** Ordenado, pero también se edita al agregar uno.
- **C) Ruta de la clase en la configuración.** El adaptador se carga por su ruta; agregar uno solo crea archivos nuevos. Los errores de escritura aparecen al arrancar.

## Decisión

Se elige la opción C. Las variables de entorno, leídas de `.env` al arrancar con `python-dotenv`, indican la clase de cada adaptador:

| Variable | Puerto |
|----------|--------|
| `PASARELAS` y `PASARELA_ACTIVA` | `PasarelaPago` |
| `MENSAJERIA` | `ServicioMensajeria` |
| `SIA` | `ConsultaSia` |
| `RELOJ` | `Reloj` |
| `DATABASE_URL` | Conexión de persistencia |

`configuracion/` valida al arrancar que cada clase exista e implemente su puerto. Mensajerías iniciales: consola y archivo de registro. El QR se genera con las bibliotecas `qrcode` y `Pillow` detrás del puerto `GeneradorQr`, y los códigos con `secrets` detrás de `GeneradorCodigos` (128 bits, EAC-06).

## Consecuencias

### Positivas

- Agregar un proveedor son archivos nuevos y una línea de configuración.

### Negativas y costos aceptados

- La configuración es menos legible que un nombre corto.

### Riesgos asumidos

- Una ruta mal escrita impide arrancar. Mitigación: mensaje de error con la variable y el valor.

### Vistas que modifica

[Desarrollo](../vistas/03-desarrollo.md).
