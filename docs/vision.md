# Documento de visión: Sistema de boletería para los eventos culturales

> **Estado: borrador para revisión del equipo.** Las medidas de los objetivos de negocio y los supuestos son propuestas por validar.

> **Enunciado.** La universidad organiza conciertos, obras de teatro y conferencias abiertos a estudiantes, egresados y público general. Se requiere un sistema web para publicar eventos y reservar, pagar y recibir boletas en línea, en el que la pasarela de pago y el servicio de mensajería se puedan cambiar e integrar fácilmente.

## 1. Problema u oportunidad

Hoy las boletas se venden en efectivo en una taquilla y se controlan con listas impresas. Hay filas largas y se venden más boletas que cupos. La oportunidad es vender en línea, cobrar por medios electrónicos y controlar el cupo automáticamente, sin quedar atados a un proveedor de pagos ni de mensajería.

## 2. Objetivos de negocio

| ID | Objetivo de negocio | Atributo de calidad que implica |
|----|---------------------|---------------------------------|
| **OB-01** | No vender ni reservar boletas por encima del aforo: 0 boletas sobrevendidas por localidad. | Fiabilidad e integridad |
| **OB-02** | Reducir las filas: permitir la compra completa en línea, desde la cartelera hasta la boleta, sin pasar por la taquilla. | Capacidad de interacción |
| **OB-03** | Cambiar o integrar una pasarela de pago o un servicio de mensajería sin modificar el dominio ni los casos de uso. | Mantenibilidad (modificabilidad) |
| **OB-04** | No quedarse con dinero de compras que no se pueden cumplir: el 100 % de esos pagos se reembolsa y se notifica. | Fiabilidad |
| **OB-05** | Aplicar la tarifa correcta según el tipo de público, sin revisión manual de documentos. | Adecuación funcional |

## 3. Alcance

### Qué SÍ incluye

- Administración: registrar, editar en borrador, publicar, consultar y cancelar eventos con sus localidades.
- Cartelera y detalle de los eventos publicados.
- Reserva de 1 a 4 boletas con plazo de 10 minutos.
- Tarifas según la consulta al SIA.
- Pago con resultado aprobado, rechazado o pendiente, y confirmación tardía.
- Emisión de boletas con código único y QR, y entrega por notificación.
- Reembolso automático por confirmación tardía sin cupo o por cancelación del evento.
- Interfaz web para el organizador y para el comprador, sobre el mismo núcleo.

### Qué NO incluye

- Control de ingreso al evento ni lectura del QR en la puerta.
- Asientos numerados.
- Transferencia o cancelación voluntaria de boletas por el comprador.
- Cuentas de comprador con contraseña.
- Venta en efectivo en taquilla.
- Conexión con el SIA real: se usa un adaptador simulado.
- Reportes financieros y facturación electrónica.

## 4. Stakeholders

| Nombre / rol | Tipo | Preocupaciones | Poder / interés |
|--------------|------|----------------|-----------------|
| Universidad (patrocinador) | Negocio | Control del cupo, cobro correcto, no depender de un proveedor | Alto poder, alto interés |
| Organizador de eventos | Negocio | Publicar y cancelar eventos con facilidad | Alto poder, alto interés |
| Comprador (estudiante, egresado o público general) | Negocio | Comprar rápido, pagar lo correcto y recibir su boleta o su reembolso | Bajo poder, alto interés |
| Administrador del SIA | Técnico | Que se consulte solo lo necesario | Alto poder, bajo interés |
| Proveedores de pago y de mensajería | Técnico | Uso correcto de su integración | Bajo poder, bajo interés |
| Equipo de desarrollo | Técnico | Cambiar el sistema sin romperlo | Bajo poder, alto interés |
| Docente | Académico | Cumplimiento de las exigencias y trazabilidad | Alto poder, alto interés |

## 5. Restricciones

Las exigencias arquitectónicas son restricciones de origen docente y no se negocian.

| ID | Restricción | Quién la impone | Por qué |
|----|-------------|-----------------|---------|
| **RT-01** | Arquitectura hexagonal o Clean Architecture; el núcleo no depende de frameworks, base de datos, web ni proveedores y se comunica solo por puertos | Docente | Exigencia arquitectónica |
| **RT-02** | Persistencia en una base de datos relacional | Docente | Exigencia arquitectónica |
| **RT-03** | El tiempo es un puerto, con reloj del sistema y reloj controlable | Docente | Exigencia arquitectónica; permite demostrar plazos sin esperar |
| **RT-04** | Cambiar o integrar la pasarela y la mensajería agregando adaptadores y modificando configuración, sin tocar el núcleo | Docente y universidad | Ambos proveedores pueden cambiar |
| **RT-05** | Interfaz web con pantallas para el organizador y el comprador | Docente | Una API sola no basta |
| **RT-06** | Cada tecnología se justifica en un ADR frente a los drivers | Docente | Decisiones con criterio |
| **RN-01** | 3 integrantes y dos iteraciones de una semana (28 de noviembre al 11 de diciembre de 2026) | El curso | Calendario del proyecto |
| **RN-02** | Desarrollo con SDD: una carpeta por caso de uso y una sesión y un commit por tarea | El curso | Trazabilidad |
| **RN-03** | Proceso con roles TSPi, GitHub Projects y pull requests revisados | El curso | Trabajo en equipo verificable |

## 6. Supuestos y riesgos iniciales

### Supuestos

| ID | Lo que el enunciado no dice | Supuesto adoptado | Validar con |
|----|-----------------------------|-------------------|-------------|
| S-01 | Cómo ingresa el organizador | Con usuario y contraseña; la cuenta se crea con los datos de demostración | Docente |
| S-02 | Qué pasa si el SIA no responde | Tras 5 segundos no se crea la reserva y se pide intentar de nuevo, para no cobrar una tarifa equivocada | Docente |
| S-03 | Cómo se redondea el descuento | Al peso más cercano; medio peso, hacia arriba | Docente |
| S-04 | Qué pasa con el descuento si la reserva vence | Queda disponible otra vez para ese evento | Docente |
| S-05 | Qué pasa si una confirmación tardía hace superar 4 boletas por evento | El pago se reembolsa, como cuando no hay cupo | Docente |
| S-06 | Qué pasa si una confirmación tardía trae un descuento ya usado en otra compra del mismo evento | El pago se reembolsa, para no aplicar dos descuentos | Docente |
| S-07 | Qué pasa si se aprueba un pago de un evento cancelado | Se reembolsa y se notifica | Docente |
| S-08 | Zona horaria | Hora de Colombia (America/Bogota) | Equipo |
| S-09 | Qué pasa si falla la notificación | La compra se conserva y la notificación queda pendiente de reintento | Docente |
| S-10 | Por qué medio se notifica | Por el correo o el celular del comprador, según el adaptador de mensajería configurado | Docente |
| S-11 | Si el evento en borrador se puede editar | Sí, incluidas sus localidades, hasta publicarlo | Docente |
| S-12 | Si hay eventos gratuitos | No; el precio mínimo es 1 peso | Docente |
| S-13 | Si dos localidades de un evento pueden llamarse igual | No | Docente |
| S-14 | Si se registra o publica un evento cuya hora de inicio ya pasó | No | Docente |
| S-15 | Si un evento iniciado sale de la cartelera | No; sigue visible con la venta cerrada | Docente |
| S-16 | Qué pasa si un documento llega con otro correo o celular | El máximo y el descuento se cuentan por documento; cada reserva conserva sus datos de contacto | Docente |
| S-17 | Qué pasa si la pasarela no responde al cobrar | Tras 10 segundos el pago queda pendiente | Docente |

### Riesgos

| ID | Riesgo inicial | Objetivo afectado | Mitigación |
|----|----------------|-------------------|------------|
| R-01 | Dos compradores toman el último cupo a la vez | OB-01 | Control de concurrencia en la persistencia (ADR) |
| R-02 | Una confirmación de pago llega repetida o tarde | OB-01, OB-04 | Procesamiento idempotente y reglas de confirmación tardía |
| R-03 | El modelo de una pasarela se filtra al núcleo | OB-03 | Puerto expresado en lenguaje del negocio y dos pasarelas simuladas distintas |
| R-04 | Tres personas no alcanzan a construir todo en dos semanas | Todos | Priorización y selección según la capacidad |
| R-05 | Un integrante no puede explicar código generado con IA | Nota del equipo | Revisión humana antes de cada commit |
| R-06 | Los documentos de la semana 0 se completan con la iteración 1 ya iniciada | RN-01 | Cerrar primero lo que bloquea las specs |
