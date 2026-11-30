# ADR-003: Generar las pantallas en el servidor con Jinja2

## Estado

Propuesto (2026-11-29). Pendiente de aceptación por el equipo.

## Contexto

Se exigen pantallas para organizador y comprador sobre el mismo núcleo (RT-05). El diseño visual no se evalúa y hay 3 personas (RN-01).

## Alternativas consideradas

- **A) Jinja2 en el servidor.** Un solo proyecto y un solo proceso; el adaptador web llama directamente a los puertos de entrada. Menos interactividad.
- **B) Aplicación separada (React o Angular).** Más interactiva, pero añade un segundo proyecto y un contrato de API que mantener.

## Decisión

Se elige la opción A. Los flujos son formularios y consultas, y no hay un driver de interacción avanzada que justifique un segundo proyecto.

## Consecuencias

### Positivas

- Menos código y una sola forma de ejecutar el sistema.

### Negativas y costos aceptados

- Cada acción recarga la página; el estado de un pago pendiente se consulta recargando.

### Riesgos asumidos

- Poner reglas de negocio en las plantillas. Mitigación: las plantillas solo muestran DTO de salida.

### Vistas que modifica

[Desarrollo](../vistas/03-desarrollo.md).
