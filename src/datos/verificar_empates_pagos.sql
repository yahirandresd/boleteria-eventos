-- Ejecutar en la base histórica antes de preparar su actualización.
-- Las filas devueltas requieren evidencia del orden real. Si la base se debe
-- conservar, detener la actualización hasta aclarar el orden de estos intentos.
SELECT identificador_reserva, creacion, count(*) AS cantidad_intentos
FROM pagos
GROUP BY identificador_reserva, creacion
HAVING count(*) > 1
ORDER BY identificador_reserva, creacion;
