# Plan · CU-11 Consultar estado de la reserva

Base del plan: [especificación](spec.md), [vista de desarrollo](../../docs/vistas/03-desarrollo.md) y [DT-05](../../docs/arquitectura.md#9-riesgos-y-deuda-técnica). La consulta muestra el estado de la reserva y del último intento de pago, además de las boletas de esa reserva cuando ya estén emitidas y sigan vigentes.

## Decisiones que aplican

| ADR | Aplicación |
|---|---|
| ADR-001 | `ConsultarReserva` es el puerto de entrada. El núcleo recibe un DTO y consulta por los puertos de la vista de desarrollo. |
| ADR-002 y ADR-003 | FastAPI recibe el identificador y el documento en un formulario y Jinja2 presenta el resultado con la plantilla base. |
| ADR-004 y ADR-005 | PostgreSQL y SQLAlchemy Core implementan las lecturas de reservas, pagos y boletas. Se reutiliza la apertura y el cierre de la unidad de trabajo de las consultas existentes, sin persistir cambios. |
| ADR-008 | `Reloj.ahora()` permite presentar como vencida una reserva aún marcada como vigente cuando ya llegó a su vencimiento. La consulta no cambia el estado persistido. |
| ADR-009 | El identificador aleatorio y el documento de la reserva identifican al comprador. Una reserva inexistente y un documento que no coincide reciben el mismo mensaje y la misma respuesta web. |
| ADR-010 | La consulta lee las boletas guardadas aunque haya fallado el aviso. La entrega y sus reintentos siguen en CU-07. |

## Componentes

Rutas relativas a `src/`. Los números corresponden a [spec.md](spec.md).

| Capa | Componente y responsabilidad | Escenarios |
|---|---|---|
| Puerto de entrada | `hexagono/puertos/entrada/consultar_reserva.py` define `ConsultarReserva`. La solicitud contiene el identificador y el documento. `resultado_consulta_reserva.py` separa el estado de reserva, el de pago, el vencimiento y los datos públicos de las boletas. | 1–11 |
| Aplicación | `hexagono/aplicacion/servicio_consultar_reserva.py` verifica la coincidencia del documento antes de consultar pagos o boletas. Calcula la vigencia con `Reloj` y arma el resultado de lectura. | 1–11 |
| Reservas | Reutilizar `RepositorioReservas.obtener_por_identificador` en el repositorio existente. La autorización usa el documento que quedó guardado con la reserva. | 1–11 |
| Pagos | Extender `RepositorioPagos` y `RepositorioPagosPostgresql` con una lectura del intento iniciado más recientemente para el identificador de reserva. Ordenar por hora de creación descendente y, ante empate, por número de intento descendente. La hora de respuesta de la pasarela no define el orden de los intentos. | 1–3, 7–9, 11 |
| Boletas | Reutilizar `RepositorioBoletas` y su adaptador PostgreSQL cuando CU-07 los integre. Consultar únicamente las boletas emitidas y no anuladas de la reserva identificada. | 4, 5, 9, 11 |
| Web | `adaptadores/entrada/web/consulta_reserva.py` presenta el formulario en `GET /consulta-reserva` y procesa sus campos con `POST /consulta-reserva`, para que el documento viaje en el cuerpo. `plantillas/consulta_reserva.html` muestra el resultado o el mensaje común, sin incluir los datos privados del comprador en el resultado. | 1–11 |
| Composición | `main.py` monta la ruta del comprador e inyecta el reloj existente. Reutiliza la fábrica de `UnidadDeTrabajo` que ya usan las lecturas de Cartelera y conecta el repositorio de boletas de CU-07 cuando esté disponible. | 1–11 |

## Flujo

CU-11 no tiene un diagrama de secuencia propio en el catálogo de escenarios.

1. El comprador abre el formulario sin iniciar sesión y envía el identificador y el documento. Si faltan datos, se rechaza la consulta sin mostrar información.
2. La aplicación obtiene la reserva por identificador y comprueba el documento. Si no hay coincidencia, muestra «No se encontró una reserva con esos datos». Esta salida ocurre antes de leer pagos o boletas.
3. Con identificación válida, toma la hora de `Reloj` y determina la vigencia para la consulta. Una reserva pagada o anulada conserva su estado. Una vigente cuyo vencimiento ya llegó se presenta como vencida.
4. Lee el último intento por hora de creación y usa el consecutivo mayor si dos intentos comparten esa hora. Si no hay ninguno, presenta que aún no se inició un pago. Traduce `reembolso_pendiente` a «reembolso en trámite» y `reembolsado` a «reembolsado», conservando por separado el estado de la reserva.
5. Si hay boletas emitidas y vigentes, presenta los datos de esas mismas boletas a partir de CU-07. Una compra pagada con emisión pendiente se muestra pagada y sin boletas emitidas. El estado de entrega de la notificación no interviene en la consulta.

## Datos

- `Reserva`: identificador, documento del comprador, estado y vencimiento. La fecha y la hora se presentan en la zona horaria de Colombia.
- `Pago`: identificador de la reserva, momento de creación, número de intento y estado. Los resultados de CU-05 y CU-06 son datos de lectura del último intento.
- `Boleta`: las emitidas para esa reserva, con el código y el QR definidos por CU-07. No se recuperan boletas de otras reservas.

## Orden de los intentos y datos existentes

- **Registro.** El flujo de Pago asigna el número de intento al registrar cada pago, dentro de la misma transacción. La asignación se serializa por reserva: el primer intento recibe 1 y los siguientes toman el número siguiente al último registrado. El esquema garantiza la unicidad de `(identificador_reserva, numero_intento)`. La restricción de un solo pago pendiente por reserva sigue aplicando.
- **Lectura.** CU-11 usa la hora de creación y, para igual hora, el número de intento más alto. Las respuestas y los reembolsos actualizan el estado del intento existente y conservan su número.
- **Pagos existentes con orden reconstruible.** Numerar los intentos de cada reserva por hora de creación ascendente, comenzando en 1. Si hay un empate histórico, asignar sus números solo cuando una evidencia del registro permita reconstruir el orden real.
- **Empates históricos sin evidencia.** Identificar las reservas afectadas antes de aplicar el cambio. Si la base debe conservarse, mantener sus datos y detener la actualización hasta que el equipo resuelva esos casos. Un identificador aleatorio o la hora de respuesta de la pasarela no prueban qué intento se inició primero. Para una base descartable de demostración, recrear el esquema y cargar de nuevo los datos de prueba según DT-06 y ADR-011.

## Dependencias y validación prevista

- **CU-04 y CU-05:** reutilizar las reservas y los intentos persistidos. Usar datos separados para los escenarios sin intento, rechazado, pendiente, reintento pendiente y reintento aprobado.
- **CU-06:** preparar las dos variantes del escenario 11. El pago muestra el estado del reembolso y la reserva sigue vencida, sin boletas.
- **CU-07:** los escenarios 4 y 9 requieren boletas guardadas. En el escenario 4, simular la falla de mensajería, consultar la reserva y verificar que se muestran las dos boletas emitidas.
- **CU-08 y CU-09:** con el reloj controlable, consultar justo a la hora del vencimiento. Preparar también una reserva anulada por cancelación para comprobar que la consulta conserva ese estado.
- **Escenarios 6 y 10:** comparar las respuestas de reserva inexistente y de documento incorrecto con datos ficticios. Ambas presentan el mismo mensaje, sin estado, pagos ni boletas.

- **Escenarios 8 y 9 con empate:** registrar dos intentos con el reloj controlable en la misma hora, dejando el primero rechazado. Comprobar que el segundo recibe el consecutivo mayor y que solo su estado aparece en CU-11. Verificar también que PostgreSQL no acepta dos pagos de la misma reserva con el mismo número.

## Fuera de alcance

- Historial de intentos de pago.
- Aplicar confirmaciones, pedir reembolsos o iniciar nuevos cobros.
- Emitir, volver a enviar o anular boletas.
- Modificar reservas, pagos o boletas desde la consulta.
