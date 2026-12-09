# Documento de arquitectura: Sistema de boletería para los eventos culturales

> Corte de entrega del 9 de diciembre de 2026. El documento enlaza las decisiones, las vistas y la evidencia del sistema al cierre de la iteración 2.

Este documento es el mapa del proyecto. Enlaza a los demás archivos y no los copia. Su estructura es una adaptación de arc42.

## 1. Introducción y objetivos

El sistema permite publicar eventos culturales y reservar, pagar y recibir boletas en línea. Los objetivos OB-01 a OB-05 buscan no sobrevender, evitar filas, cambiar de proveedor sin tocar el núcleo, reembolsar lo que no se puede cumplir y aplicar la tarifa correcta.

Detalle: [Visión](vision.md)

Funcionalidades: [catálogo de casos de uso](drivers.md#1-casos-de-uso-y-casos-de-uso-primarios) (CU-01 a CU-12).

Al cierre de la iteración 2, la aplicación compone el procesamiento de resultados de pago, la emisión de boletas, la cancelación con reembolsos, la edición de borradores, la consulta de reservas y el ingreso del organizador. La evidencia manual de los seis casos está enlazada en el [acta de cierre](ceremonias/iteracion-02/acta-cierre.md#evidencia-integrada). La [vista de desarrollo](vistas/03-desarrollo.md) identifica sus puertos y adaptadores.

## 2. Restricciones

Seis técnicas (RT-01 a RT-06), de origen docente, y tres del curso (RN-01 a RN-03).

Detalle: [Restricciones](drivers.md#3-restricciones)

## 3. Contexto del sistema

Dos personas usan el sistema: el comprador y el organizador. Se relaciona con tres sistemas externos: la pasarela de pago, el SIA y el servicio de mensajería. En esta etapa los tres son adaptadores simulados.

## 4. Estrategia de solución

| Driver | Enfoque | ADR |
|--------|---------|-----|
| PA-01, RT-01, EAC-01, EAC-02 | Arquitectura hexagonal en un solo proceso | [ADR-001](adr/ADR-001-estilo-arquitectonico.md) |
| RT-01, RT-05, RT-06, RN-01 | FastAPI como adaptador web | [ADR-002](adr/ADR-002-backend-fastapi.md) |
| RT-05, RT-06, RN-01 | Pantallas en el servidor con Jinja2 | [ADR-003](adr/ADR-003-frontend-jinja2.md) |
| RT-02, RT-06, EAC-03 | PostgreSQL | [ADR-004](adr/ADR-004-base-de-datos-postgresql.md) |
| PA-03, EAC-03, RT-02 | Repositorios, unidad de trabajo y bloqueo del evento | [ADR-005](adr/ADR-005-persistencia.md) |
| PA-04, EAC-01, EAC-04 | Puerto común con resultado asíncrono e idempotente | [ADR-006](adr/ADR-006-integracion-pasarelas.md) |
| PA-06, RT-04, EAC-01, EAC-02, EAC-06 | Clase del adaptador en la configuración | [ADR-007](adr/ADR-007-configuracion-adaptadores.md) |
| PA-05, RT-03, EAC-05 | Vigencia calculada con el puerto Reloj | [ADR-008](adr/ADR-008-reloj-y-vencimiento.md) |
| PA-02, EAC-06 | Comprador por sus datos y administración con sesión | [ADR-009](adr/ADR-009-identificacion-y-acceso.md) |
| PA-07, EAC-07 | Errores del núcleo y notificaciones con reintento | [ADR-010](adr/ADR-010-errores-y-notificaciones.md) |
| PA-08, PA-09, RN-01 | PostgreSQL en contenedor y datos por scripts | [ADR-011](adr/ADR-011-entorno-y-datos.md) |

## 5. Vistas (4+1)

[Lógica](vistas/01-logica.md) | [Procesos](vistas/02-procesos.md) | [Desarrollo](vistas/03-desarrollo.md) | [Física](vistas/04-fisica.md)

El [inventario de escenarios (+1)](drivers.md#6-escenarios-1) enlaza los seis diagramas de secuencia en el repositorio.

Las dos vistas y los seis diagramas registrados en los issues #234 a #241 forman parte del cierre documental de la Iteración 0. Su seguimiento está en el [hito de Iteración 0](https://github.com/yahirandresd/boleteria-eventos/milestone/3) y sus estimaciones quedan fuera de la carga de la Iteración 2.

### Matriz de cobertura

La marca ✓ indica que la vista documenta el elemento. Cuando una fila agrupa varios elementos, la celda identifica los que cubre esa vista.

| Driver o ADR | Lógica | Desarrollo | Procesos | Física |
|--------------|:------:|:----------:|:--------:|:------:|
| CU-04 a CU-09 (primarios) | ✓ | ✓ | CU-04 a CU-09 | CU-07 y CU-08 |
| EAC-01, EAC-02 | | ✓ | ✓ | ✓ |
| EAC-03 | ✓ | ✓ | ✓ | |
| EAC-04 | ✓ | ✓ | ✓ | |
| EAC-05 | ✓ | ✓ | ✓ | |
| EAC-06 | ✓ | ✓ | | |
| EAC-07 | ✓ | ✓ | ✓ | |
| RT-01, RT-04, RT-05 | | ✓ | | |
| RT-02 | | ✓ | | ✓ |
| RT-03 | ✓ | ✓ | ✓ | |
| ADR-001, ADR-006, ADR-008, ADR-009, ADR-010 | ✓ | ✓ | ADR-001 y ADR-008. Flujo inmediato de ADR-006 implementado en CU-05. | ADR-001 |
| ADR-002, ADR-003, ADR-004, ADR-005, ADR-007 | | ✓ | ADR-005 | ADR-002, ADR-003 y ADR-004 |
| ADR-011 | | ✓ | | ✓ |

RT-06, RN-01, RN-02 y RN-03 no tienen elemento en una vista: se verifican en los ADR y en el proceso.

## 6. Conceptos transversales

| Concepto | Cómo se resuelve | Dónde se ve |
|----------|------------------|-------------|
| Regla de dependencia | El núcleo no importa adaptadores ni bibliotecas | [Desarrollo](vistas/03-desarrollo.md) |
| Tiempo | Puerto `Reloj` | [ADR-008](adr/ADR-008-reloj-y-vencimiento.md) |
| Concurrencia | Bloqueo del evento dentro de `UnidadDeTrabajo` | [ADR-005](adr/ADR-005-persistencia.md) |
| Configuración | Variables de entorno con la clase del adaptador | [ADR-007](adr/ADR-007-configuracion-adaptadores.md) |
| Errores | Adaptadores los traducen a errores del núcleo | [ADR-010](adr/ADR-010-errores-y-notificaciones.md) |
| Acceso | Sesión del organizador y datos del comprador | [ADR-009](adr/ADR-009-identificacion-y-acceso.md) |
| Datos iniciales | Esquema SQL y script de demostración | [ADR-011](adr/ADR-011-entorno-y-datos.md) |

## 7. Decisiones de diseño

| ADR | Decisión | Estado | Drivers |
|-----|----------|--------|---------|
| [ADR-001](adr/ADR-001-estilo-arquitectonico.md) | Hexagonal | Aceptado | PA-01, RT-01, RT-04, EAC-01, EAC-02 |
| [ADR-002](adr/ADR-002-backend-fastapi.md) | FastAPI | Propuesto | RT-01, RT-04, RT-05, RT-06, RN-01 |
| [ADR-003](adr/ADR-003-frontend-jinja2.md) | Jinja2 | Propuesto | RT-05, RN-01 |
| [ADR-004](adr/ADR-004-base-de-datos-postgresql.md) | PostgreSQL | Propuesto | RT-02, EAC-03, EAC-04, EAC-06, PA-03 |
| [ADR-005](adr/ADR-005-persistencia.md) | Repositorios y bloqueo del evento | Propuesto | RT-01, RT-02, EAC-03, PA-03 |
| [ADR-006](adr/ADR-006-integracion-pasarelas.md) | Pasarelas con resultado asíncrono | Propuesto | RT-04, EAC-01, EAC-04, PA-04 |
| [ADR-007](adr/ADR-007-configuracion-adaptadores.md) | Adaptadores por configuración | Propuesto | RT-04, EAC-01, EAC-02, EAC-06, PA-06 |
| [ADR-008](adr/ADR-008-reloj-y-vencimiento.md) | Vigencia con el Reloj | Propuesto | RT-03, EAC-05, PA-05 |
| [ADR-009](adr/ADR-009-identificacion-y-acceso.md) | Identificación y sesión | Propuesto | EAC-06, PA-02 |
| [ADR-010](adr/ADR-010-errores-y-notificaciones.md) | Errores y reintentos | Propuesto | EAC-07, PA-07 |
| [ADR-011](adr/ADR-011-entorno-y-datos.md) | Entorno y datos | Propuesto | PA-08, PA-09, RN-01 |

## 8. Requisitos de calidad

| EAC | Atributo | Prioridad | ADR | Se verifica en |
|-----|----------|-----------|-----|----------------|
| EAC-01 | Modificabilidad de la pasarela | Alta | ADR-001, ADR-006, ADR-007 | Spec de CU-05 y revisión del historial |
| EAC-02 | Modificabilidad de la mensajería | Alta | ADR-001, ADR-007 | Spec de CU-07 y revisión del historial |
| EAC-03 | Integridad del cupo | Alta | ADR-004, ADR-005 | Spec de CU-04 |
| EAC-04 | Pagos repetidos o tardíos | Alta | ADR-006 | Specs de CU-05 y CU-06 |
| EAC-05 | Tiempo controlable | Alta | ADR-008 | Specs de CU-03, CU-04, CU-05 y CU-08 |
| EAC-06 | Códigos y administración | Alta | ADR-007, ADR-009 | Specs de CU-07 y CU-12 |
| EAC-07 | Falla de la mensajería | Media | ADR-010 | Spec de CU-07 |

## 9. Riesgos y deuda técnica

Los riesgos R-01 a R-06 están en [vision.md](vision.md#6-supuestos-y-riesgos-iniciales).

| ID | Deuda | Origen | Impacto | Respuesta |
|----|-------|--------|---------|-----------|
| DT-01 | El pago puede quedar pendiente si el proceso cae entre el cobro y el registro del resultado. | ADR-006 y acuerdo de iteración en PR #105 | Puede quedar un cobro aprobado en la pasarela mientras el sistema muestra el pago como pendiente. | [CU-06](../specs/006-procesar-resultado-pago/spec.md) aplica las confirmaciones recibidas. Ante una aprobación tardía, reevalúa la compra y solicita un reembolso con aviso si no se puede cumplir. La conciliación automática queda fuera del alcance. |
| DT-02 | Las confirmaciones simuladas no están firmadas | ADR-006 | Alguien podría enviar una falsa | Se acepta con simuladas; obligatorio con una pasarela real |
| DT-03 | No hay recuperación de contraseña del organizador | ADR-009 | Se restablece con el script | Se acepta en esta etapa |
| DT-04 | El comprador no demuestra ser titular del documento | Enunciado, ADR-009 | Uso indebido de un descuento | La impone el enunciado |
| DT-05 | Una notificación que agota sus intentos requiere atención manual | ADR-010 | El comprador no recibe el mensaje | Puede ver sus boletas al consultar la reserva (CU-11) |
| DT-06 | El esquema no tiene migraciones | ADR-011 | Cambiarlo obliga a recrear la base | Se acepta durante el proyecto |
| DT-07 | El reloj controlable no se conserva al reiniciar | ADR-008 | Solo afecta la demostración | Se acepta |
| DT-08 | Las pantallas de registrar y publicar eventos funcionaban sin sesión en la iteración 1 | ADR-009, [plan de CU-01](../specs/001-registrar-evento/plan.md), [plan de CU-02](../specs/002-publicar-evento/plan.md) | Cualquiera podía registrar un evento y ponerlo a la venta | Resuelta en la iteración 2. La [validación de CU-12](../specs/012-ingresar-organizador/validacion.md) comprobó el rechazo de los GET y POST de ambas rutas sin sesión válida. |

## 10. Glosario

| Término | Definición | Nombre en el código |
|---------|------------|---------------------|
| Evento | Concierto, obra o conferencia que se vende | `Evento` |
| Estado del evento | Borrador, publicado o cancelado | `EstadoEvento` |
| Localidad | Zona del escenario con aforo y precio | `Localidad` |
| Aforo | Cantidad máxima de boletas de una localidad | `aforo` |
| Cupo disponible | Aforo menos boletas pagadas y en reservas vigentes | `cupo_disponible` |
| Cartelera | Eventos publicados | `ConsultarCartelera` |
| Comprador | Persona identificada por documento, correo y celular | `Comprador` |
| Organizador | Quien administra los eventos | `Organizador` |
| Reserva | De 1 a 4 boletas apartadas por 10 minutos | `Reserva` |
| Estado de la reserva | Vigente, pagada, vencida o anulada | `EstadoReserva` |
| Tipo de público | Estudiante, egresado o general | `TipoPublico` |
| Tarifa | Descuento que aplica al tipo de público | `Tarifa` |
| Pago | Un intento de pagar una reserva | `Pago` |
| Estado del pago | Pendiente, aprobado, rechazado, reembolso pendiente o reembolsado | `EstadoPago` |
| Confirmación tardía | Aprobación que llega con la reserva vencida | `ProcesarResultadoPago` |
| Boleta | Derecho de ingreso con código único y QR | `Boleta` |
| Notificación | Mensaje al comprador | `Notificacion` |
| Pasarela de pago | Sistema externo que cobra y reembolsa | `PasarelaPago` |
| Servicio de mensajería | Sistema externo que entrega notificaciones | `ServicioMensajeria` |
| SIA | Sistema de Información Académica | `ConsultaSia` |
| Reloj | Puerto que entrega la hora | `Reloj` |
