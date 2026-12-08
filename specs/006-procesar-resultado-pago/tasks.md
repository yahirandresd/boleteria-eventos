# Tareas: 006 Procesar resultado del pago

Base: [especificación](spec.md) y [plan aprobado](plan.md). Todas las tareas corresponden a **jesucr1st0**, **iteración 2**. Estimación total: **12 h**. Las dependencias externas se usan para integrar y validar cada caso sin duplicar su implementación.

- [x] T-01 Modelar las transiciones de pago y reserva (1 h)
  - Archivos: `src/hexagono/dominio/pago.py`, `src/hexagono/dominio/reserva.py` y `docs/vistas/01-logica.md`. La vista lógica debe reflejar que un pago rechazado puede pasar a `reembolso_pendiente` solo si luego se confirma el cobro de la misma referencia (escenario 9).
  - Escenarios: 2, 3, 6, 9 y 10. Permitir el pago tardío de una reserva vencida solo en el flujo viable. Registrar reembolso pendiente y confirmado, incluido el cobro aprobado tras un rechazo.
  - Depende de: CU-05 y CU-08 integrados.
- [x] T-02 Reutilizar las reglas de cupo, límite y descuento para una aprobación tardía (1,5 h)
  - Archivos: `src/hexagono/aplicacion/servicio_reservar_boletas.py` y `src/hexagono/aplicacion/elegibilidad_reserva.py`.
  - Escenarios: 2 y 3. Volver a evaluar bajo bloqueo del evento, excluir la propia reserva cuando corresponda y conservar las reglas de CU-04.
  - Depende de: CU-04 integrado.
- [x] T-03 Persistir reembolsos pendientes y avisos únicos (2 h)
  - Archivos: `src/hexagono/puertos/salida/` (pagos, notificaciones y unidad de trabajo), sus adaptadores PostgreSQL, `src/datos/esquema.sql`.
  - Escenarios: 3, 6, 9 y 10. Guardar intentos y estado de devolución. Persistir el aviso por referencia y tipo en la misma transacción que determina el reembolso. Coordinar el contrato de notificaciones con CU-07.
  - Depende de: T-01.
- [ ] T-04 Aplicar confirmaciones e integrar la emisión de compras viables (2 h)
  - Archivos: `src/hexagono/aplicacion/servicio_procesar_resultado_pago.py` y DTO del puerto de entrada si lo requiere el resultado.
  - Escenarios: 1–5 y 7–10. Ignorar referencias desconocidas, releer estados tras bloquear el evento y aplicar el primer resultado salvo la devolución por aprobación tras rechazo. Coordinar la emisión recuperable mediante EntregarBoletas.
  - Depende de: T-01 a T-03. Acordar el punto de integración con CU-07 antes de cerrar la emisión.
- [x] T-05 Ejecutar y reintentar reembolsos por la pasarela original (2 h)
  - Archivos: `src/hexagono/aplicacion/`, `src/adaptadores/salida/pagos/` y adaptador periódico.
  - Escenarios: 3, 6, 9 y 10. Invocar la pasarela fuera de la transacción del evento, confirmar en una transacción corta y reintentar por la misma referencia incluso tras reinicio. Coordinar el intento inmediato y el periódico. Exponer el mismo flujo para CU-09.
  - Depende de: T-03 y T-04.
- [ ] T-06 Conectar la confirmación web y componer el flujo (1 h)
  - Archivos: `src/adaptadores/entrada/web/`, `src/configuracion/adaptadores.py` si aplica y `src/main.py`.
  - Escenarios: 1–10. Montar el POST del plan y mantener el mismo servicio para el resultado inmediato de CU-05. Conectar el reintento periódico y el flujo de avisos coordinado con CU-07.
  - Depende de: T-04 y T-05.
- [ ] T-07 Ejecutar y documentar la validación manual (2,5 h)
  - Archivos: `specs/006-procesar-resultado-pago/validacion.md` y datos de demostración si hacen falta.
  - Escenarios: 1–10. Comprobar estados y cantidades de boletas, avisos y devoluciones en PostgreSQL. Incluir confirmaciones repetidas, reembolso aplicado con respuesta perdida, reinicio y reintento sin segundo desembolso, y verificar que el pago inmediato de CU-05 sigue funcionando. Con CU-07, simular una caída después de guardar el pago aprobado y antes de emitir las boletas. Al recuperar el proceso, comprobar que se emiten exactamente las dos boletas de la compra y que repetir la confirmación no crea otras.
  - Depende de: T-06. CU-07 habilita la emisión de punta a punta. Para los casos de cancelación, preparar una reserva anulada o usar CU-09 una vez disponible.
