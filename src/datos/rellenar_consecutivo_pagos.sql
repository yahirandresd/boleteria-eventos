-- Solo para bases históricas que se deben conservar. Probar primero en una copia
-- aislada y tomar un respaldo antes de intervenir la base. Detener la aplicación
-- hasta completar la actualización y desplegar el código que escribe el consecutivo.
--
-- En psql, usar una sola sesión con \set ON_ERROR_STOP on. Ejecutar BEGIN y crear:
--
-- CREATE TEMP TABLE orden_historico_pagos (
--     identificador TEXT PRIMARY KEY,
--     orden INTEGER NOT NULL CHECK (orden > 0),
--     fuente TEXT NOT NULL CHECK (btrim(fuente) <> '')
-- ) ON COMMIT DROP;
--
-- Ejecutar verificar_empates_pagos.sql. Para cada grupo empatado, cargar una fila
-- por pago en la tabla temporal con su posición relativa dentro del empate y la
-- referencia a la evidencia del orden real. No usar el identificador aleatorio
-- ni la respuesta de la pasarela como prueba. Sin empates, dejar la tabla vacía.
--
-- En esa misma sesión ejecutar \i src/datos/rellenar_consecutivo_pagos.sql.
-- Si termina correctamente, revisar los consecutivos y ejecutar COMMIT. Si hay
-- un error, ejecutar ROLLBACK: el procedimiento no deja cambios parciales.

DO $$
DECLARE
    reservas_sin_orden TEXT;
BEGIN
    LOCK TABLE pagos IN ACCESS EXCLUSIVE MODE;

    SELECT string_agg(DISTINCT empate.identificador_reserva, ', '
                      ORDER BY empate.identificador_reserva)
    INTO reservas_sin_orden
    FROM (
        SELECT pago.identificador_reserva, pago.creacion
        FROM pagos AS pago
        LEFT JOIN pg_temp.orden_historico_pagos AS evidencia
            ON evidencia.identificador = pago.identificador
        GROUP BY pago.identificador_reserva, pago.creacion
        HAVING count(*) > 1
           AND count(DISTINCT evidencia.orden) <> count(*)
    ) AS empate;

    IF reservas_sin_orden IS NOT NULL THEN
        RAISE EXCEPTION USING MESSAGE =
            'Empates sin orden único respaldado en las reservas: ' || reservas_sin_orden;
    END IF;

    ALTER TABLE pagos ADD COLUMN numero_intento INTEGER;

    WITH numerados AS (
        SELECT pago.identificador,
               row_number() OVER (
                   PARTITION BY pago.identificador_reserva
                   ORDER BY pago.creacion, evidencia.orden
               ) AS numero
        FROM pagos AS pago
        LEFT JOIN pg_temp.orden_historico_pagos AS evidencia
            ON evidencia.identificador = pago.identificador
    )
    UPDATE pagos AS pago
    SET numero_intento = numerados.numero
    FROM numerados
    WHERE pago.identificador = numerados.identificador;

    ALTER TABLE pagos
        ALTER COLUMN numero_intento SET NOT NULL,
        ADD CHECK (numero_intento > 0),
        ADD UNIQUE (identificador_reserva, numero_intento);
END $$;
