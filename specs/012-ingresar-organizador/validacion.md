# Validación manual de CU-12 · Ingresar como organizador

Los nueve escenarios de [`spec.md`](spec.md) cumplieron en `main` (`7b90a68`). Se usó FastAPI con su composición normal, Python 3.12.16 y PostgreSQL 18.4 en una base temporal inicializada con `src/datos/esquema.sql`. La cuenta ficticia `organizador.demo` se cargó con el verificador scrypt del proyecto. El reloj controlable inició el 10 de diciembre de 2026 a las 10:00, hora de Colombia.

| Escenario | Evidencia observada | Resultado |
|---|---|---|
| 1. Ingreso y operación del organizador | `POST /ingreso` devolvió HTTP 303 a `/publicacion-evento` y entregó la cookie. La lista mostró el borrador «Concierto de fin de año». Con la misma sesión se registró «Concierto de año nuevo» y se verificó en PostgreSQL su cambio de `borrador` a `publicado`. | Cumple |
| 2. Credenciales rechazadas | Usuario inexistente, contraseña incorrecta, contraseña en minúsculas, usuario vacío y contraseña vacía devolvieron HTTP 400 y el mismo mensaje «El usuario o la contraseña no son correctos». Ninguna respuesta creó la cookie de sesión. | Cumple |
| 3. Ingreso tras cinco intentos fallidos | Tras cinco rechazos consecutivos con la contraseña incorrecta, el ingreso válido devolvió HTTP 303 a publicación y creó la cookie. | Cumple |
| 4. Registro y publicación sin sesión | Los GET y POST de registro y publicación sin cookie devolvieron HTTP 303 a `/ingreso`. Los conteos de eventos y localidades no cambiaron y el evento de prueba siguió en `borrador` con sus datos intactos. | Cumple |
| 5. Reloj sin sesión | Abrir el reloj e intentar adelantarlo a las 10:15 sin cookie devolvió HTTP 303 a `/ingreso`. Al consultar con una sesión válida, el reloj seguía en las 10:00. | Cumple |
| 6. Sesión rechazada | Con una cookie alterada, los seis GET y POST de registro, publicación y reloj devolvieron HTTP 303 a `/ingreso`. Un POST de publicación con una sesión inventada también devolvió HTTP 303. Se conservaron el borrador, las localidades y la hora del reloj. | Cumple |
| 7. Vencimiento a las ocho horas | Con la sesión iniciada a las 10:00, el POST de las 17:59 devolvió HTTP 200 y el primer evento quedó `publicado`. A las 18:00 el POST para otro borrador, con la misma cookie, devolvió HTTP 303 a `/ingreso` y ese evento siguió en `borrador`. | Cumple |
| 8. Cierre de sesión | `POST /salida` devolvió HTTP 303 a `/ingreso` y el cliente eliminó la cookie. Desde el mismo cliente, GET y POST de registro redirigieron al ingreso. PostgreSQL conservó el conteo de eventos y localidades. | Cumple |
| 9. Recorrido del comprador | Sin iniciar sesión, la cartelera, el detalle del evento, la reserva, el pago y la consulta respondieron HTTP 200. Se reservó un cupo, se aprobó el pago con la pasarela simulada y PostgreSQL registró el pago `aprobado` y la reserva `pagada`. Se abrió la consulta de esa reserva desde el mismo cliente sin sesión. | Cumple |

Evidencia de [T-29 #433](https://github.com/yahirandresd/boleteria-eventos/issues/433).
