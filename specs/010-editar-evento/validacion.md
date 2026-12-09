# Validación manual de CU-10 · Editar evento en borrador

Estado: **16 escenarios y regresión de CU-01 conformes en `main`**. Evidencia para [T-18 #379](https://github.com/yahirandresd/boleteria-eventos/issues/379).

Se ejecutó FastAPI con la composición de edición e ingreso del [PR #532](https://github.com/yahirandresd/boleteria-eventos/pull/532), commit `176ef67`, en Python 3.12.16 y PostgreSQL 18.4 temporal. El reloj controlable empezó el 10 de diciembre de 2026 a las 10:00, hora de Colombia. Se usaron tres borradores independientes, con General (100 cupos, 40000 pesos) y Preferencial (20 cupos, 80000 pesos). La cuenta temporal de prueba inició sesión en `POST /ingreso` y recibió 303 a publicación y una cookie firmada.

| Escenario | Acción y evidencia observada | Resultado |
|---|---|---|
| 1 | El enlace «Editar» de `cu10-01` abrió el formulario con los datos iniciales (HTTP 200). El POST cambió el nombre a «Gala de fin de año», el inicio al 21 de diciembre a las 18:30 y el lugar a «Auditorio central» (HTTP 200). PostgreSQL conservó el identificador y el estado `borrador`. General quedó con 150 cupos a 35000 pesos y Preferencial con 20 a 80000. | Cumple |
| 11 | En `cu10-11` se envió un nombre válido y se agregó «Palco» con aforo cero. La respuesta fue HTTP 400, mostró el error de aforo y conservó el nombre enviado en el formulario. La fila del evento y sus dos localidades, incluidos sus identificadores, quedaron como antes. | Cumple |
| 16 | En `cu10-16` se intentaron GET y POST sin cookie y con una cookie alterada. Las cuatro peticiones devolvieron HTTP 303 a `/ingreso`. Después de cada una, el evento y las localidades seguían intactos. | Cumple |

## Ejecución completa en la revisión candidata

Se repitió el recorrido por HTTP con el mismo commit `176ef67`, Python 3.12.16 y PostgreSQL 18.4. Cada escenario o variante tuvo su propio evento. En los rechazos se compararon los datos del evento y todas las columnas de las localidades, incluidos sus identificadores, antes y después. Para los escenarios 5 y 15 se adelantó el reloj al 21 de diciembre a las 09:00 y se inició sesión de nuevo.

| Escenario | Evidencia observada | Resultado |
|---|---|---|
| 1 | La edición guardó los cambios del evento y General quedó con 150 cupos a 35000 pesos. El evento siguió en `borrador`, quedó fuera de la cartelera y su detalle público devolvió HTTP 404. | Cumple |
| 2 | Se añadió Palco con 8 cupos a 120000 pesos. Se conservaron General, Preferencial y los datos del borrador. | Cumple |
| 3 | Al quitar Preferencial, PostgreSQL conservó solo General con 100 cupos a 40000 pesos. | Cumple |
| 4 | Preferencial pasó a llamarse VIP y conservó su aforo de 20 y su precio de 80000 pesos. General mantuvo sus valores. | Cumple |
| 5 | El borrador con inicio anterior a la hora actual se reprogramó al 27 de diciembre a las 19:00. Conservó nombre, lugar, estado y valores de las localidades. | Cumple |
| 6 | Se omitieron por separado nombre, fecha, hora de inicio y lugar. Los cuatro POST devolvieron HTTP 400, identificaron el dato faltante y dejaron intacto el borrador. | Cumple |
| 7 | Quitar todas las localidades devolvió HTTP 400 con el mensaje de que se requiere al menos una. Se conservaron las dos localidades. | Cumple |
| 8 | Aforos 0 y −5 y precios −1 y 0 devolvieron HTTP 400 con mensaje del campo correspondiente. General conservó sus valores. | Cumple |
| 9 | Agregar una segunda localidad General devolvió HTTP 400 e identificó el nombre repetido. Se conservaron las dos localidades originales. | Cumple |
| 10 | Guardar un inicio anterior al reloj devolvió HTTP 400 y conservó el inicio original. | Cumple |
| 11 | El POST con un nombre válido y Palco con aforo cero devolvió HTTP 400. Se conservó todo el estado previo en PostgreSQL. | Cumple |
| 12 | Cambiar el aforo de General a 150 en un evento publicado devolvió HTTP 400 e informó que sus localidades no se modifican. El aforo siguió en 100. | Cumple |
| 13 | Cambiar el lugar de un evento publicado y de uno cancelado devolvió HTTP 400 en ambos casos. Cada evento conservó su lugar y estado. | Cumple |
| 14 | Abrir el formulario para un identificador inexistente devolvió HTTP 404. El POST devolvió HTTP 400 con «El evento no existe» y no creó filas. | Cumple |
| 15 | Cambiar el precio sin reprogramar un borrador vencido devolvió HTTP 400. General conservó el precio de 40000 pesos. | Cumple |
| 16 | El GET del formulario y los POST para cambiar el lugar o General devolvieron HTTP 303 a `/ingreso`, tanto sin cookie como con cookie alterada. Las seis solicitudes dejaron intacto el borrador. | Cumple |
| Regresión CU-01 | Con sesión válida, el alta devolvió HTTP 200 y guardó un borrador con ambas localidades. Un registro con General repetida devolvió HTTP 400 sin añadir filas en eventos ni localidades. | Cumple |

## Confirmación en main

Tras integrarse los PR #530 y #532, se repitieron los 16 escenarios con sus variantes y la regresión de CU-01 en `main` (`b4cc706`), con Python 3.12.16 y una base PostgreSQL 18.4 nueva. Se obtuvieron los mismos resultados descritos en la tabla. En el escenario 12 se confirmó que General conserva aforo 100 tras intentar editar el evento publicado. Esta evidencia queda disponible para T-19 y el escenario 2 de CU-02.

### Formulario fuera de borrador

En `main` (`7b90a68`), con Python 3.12.16, PostgreSQL 18.4 y la misma sesión válida de organizador, se comprobó que el GET de un borrador abre el formulario de edición (HTTP 200). El GET de un evento publicado, de uno cancelado y de un identificador inexistente devolvió HTTP 404 en los tres casos. Los tres cuerpos HTML eran iguales, mostraban «El evento no está disponible para editar» y carecían del formulario de edición.

Al enviar por POST un cambio de lugar para esos tres identificadores, las respuestas fueron HTTP 400. Para el publicado y el cancelado se mostró «Solo se puede editar un evento en borrador». Para el inexistente se mostró «El evento no existe». PostgreSQL conservó el lugar, el estado y las localidades de los eventos existentes. El identificador inexistente siguió sin filas.
