-- 02 · Controlar antes de mirar resultados
-- Pregunta: ¿puedo confiar en la tabla limpia?
-- Técnicas: ASSERT. Si un control no se cumple, BigQuery corta y muestra el mensaje.

ASSERT (SELECT COUNT(*) FROM ferreteria.crudo_ventas)
     = (SELECT COUNT(*) FROM ferreteria.ventas)
     + (SELECT COUNTIF(motivo_descarte IS NOT NULL) FROM ferreteria.ventas_revisadas)
  AS 'Hay filas que no están ni en las ventas ni en las descartadas';

ASSERT NOT EXISTS (SELECT id_linea FROM ferreteria.ventas GROUP BY id_linea HAVING COUNT(*) > 1)
  AS 'Hay líneas repetidas';

ASSERT NOT EXISTS (
  SELECT 1 FROM ferreteria.ventas
  WHERE fecha IS NULL OR cantidad IS NULL OR precio_unitario IS NULL OR id_linea IS NULL)
  AS 'Quedó un valor sin poder leer';

ASSERT (SELECT COUNT(DISTINCT vendedor) FROM ferreteria.ventas) = 4
  AS 'Un vendedor aparece escrito de más de una forma';

ASSERT NOT EXISTS (SELECT 1 FROM ferreteria.ventas WHERE costo IS NULL AND cod_producto != 'SIN-000')
  AS 'Hay productos conocidos sin costo';

ASSERT NOT EXISTS (
  SELECT 1 FROM ferreteria.ventas AS v LEFT JOIN ferreteria.clientes AS c USING (cod_cliente)
  WHERE c.cod_cliente IS NULL)
  AS 'Hay ventas de un cliente que no existe';

-- Cada fila del archivo, con su destino
SELECT COALESCE(motivo_descarte, 'Venta válida') AS destino, COUNT(*) AS filas
FROM ferreteria.ventas_revisadas
GROUP BY destino
ORDER BY filas DESC;
