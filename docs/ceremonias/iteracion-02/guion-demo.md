# Guion de la demo · Iteración 2

Sustentación el jueves 10 de diciembre de 2026 a las 4:00 p. m., hora de Colombia. Se proponen 10 minutos para la demostración. Queda por confirmar si se hará en el mismo espacio.

Se muestra un mismo evento desde el borrador hasta la cancelación. La persona que presenta conserva la sesión de organizador en un navegador y usa una ventana privada para el recorrido de compra.

## Preparación y ensayo

1. Antes de presentar, arrancar la aplicación desde `main` con Python 3.12, FastAPI y una base PostgreSQL 18 de demostración inicializada con el esquema actual. Seguir los [pasos del README](../../../README.md#instalación-y-ejecución) y cargar los datos ficticios solo en la base preparada para la demo.
2. Revisar en `.env` que la sesión tenga su clave configurada y que estén activos el reloj controlable, `PasarelaInmediata` y `MensajeriaConsola`. Tener abierta la terminal de Uvicorn para ver la entrega y el aviso. Las credenciales de la cuenta ficticia `organizador.demo` están en el README.
3. Al entrar, comprobar el reloj en `/demostracion/reloj`. Si ya pasó el 10 de diciembre de 2026 a las 10:00, usar la hora que muestra el reloj y crear una reserva nueva durante la demo. El reloj solo se adelanta y el evento de prueba empieza el 20 de diciembre a las 19:00, hora de Colombia. Mantener el reloj antes de esa hora y sin cambios durante la compra.
4. Ensayar el recorrido en la base de demostración. Confirmar antes de presentar que `demo-borrador` esté en borrador y disponible para repetir el flujo.

## Recorrido en vivo

| Tiempo | Qué hacer | Qué debe verse |
|---|---|---|
| 1 min | Abrir `/publicacion-evento` sin sesión. Ingresar con `organizador.demo`. | Primero se redirige a `/ingreso`. Al iniciar sesión aparece la lista de borradores (CU-12). |
| 2 min | En `demo-borrador` pulsar **Editar**, cambiar el nombre a «Concierto de cierre I2» y el lugar a «Auditorio central». Guardar, volver a publicación y pulsar **Publicar**. | La edición conserva el código y las localidades. Al publicar, el evento aparece con el nombre nuevo en la cartelera (CU-10 y CU-02). Mostrar cómo se mantiene el estilo visual al pasar de la pantalla del organizador a la cartelera. |
| 2 min | En la ventana privada abrir `/cartelera`, entrar a «Concierto de cierre I2» y reservar dos boletas de General. Usar el documento ficticio `1053000111`, `comprador@example.com` y `3000000000`. Copiar el código de reserva y pulsar **Pagar ahora**. En pago, usar el mismo documento. | La compra se puede hacer sin sesión de organizador. La pasarela simulada aprueba el pago de 80.000 pesos y el sistema registra la entrega (CU-06 y CU-07). |
| 2 min | Abrir `/consulta-reserva` con el código de reserva y el mismo documento. Mostrar también la entrega en la terminal. | La reserva figura como pagada. Se ven dos boletas con códigos distintos y sus QR. La consola registra la entrega por el adaptador configurado (CU-07 y CU-11). |
| 3 min | En el navegador del organizador, abrir `/cancelacion-evento`, escribir `demo-borrador`, pulsar **Revisar el evento** y luego **Confirmar cancelación**. Volver a consultar la misma reserva en la ventana del comprador y actualizar la cartelera. | Se confirma la cancelación y aparece un reembolso solicitado con cero pendientes. La reserva queda anulada, el último pago figura como `reembolsado`, ya no aparecen las boletas y el evento sale de la cartelera (CU-09 y CU-11). |

Para cerrar, se puede decir «La compra generó dos boletas. Al cancelar el evento, el sistema anuló la reserva, dejó de mostrar los QR y procesó el reembolso por la pasarela del cobro».

Si una parte falla en vivo, registrar el paso y el mensaje que se vio. Para explicar el comportamiento, mostrar el resultado de la validación manual enlazada en el [borrador del acta](acta-cierre.md#evidencia-integrada). Anotar en ese borrador qué se mostró en vivo y qué se respaldó con evidencia.

## Reparto de la sustentación individual

El equipo acordó que cada integrante presenta la misma cantidad de casos de uso y prioriza los casos en los que trabajó. Si se presentan los doce casos del proyecto, corresponden cuatro a cada persona. Queda por registrar la lista de casos de cada integrante.

| Integrante | Aportes de gestión que explica |
|---|---|
| Yahir Rangel | Liderazgo del equipo y gerencia de soporte. |
| Jesús Milian | Gerencia de desarrollo. |
| Carlos Soto | Gerencia de planeación y gerencia de calidad y proceso. |

Cada integrante explica su aporte técnico y realiza su cambio en vivo dentro de los 15 minutos previstos para esa prueba. [Roles del equipo](../../equipo/roles.md)
