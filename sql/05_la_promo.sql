-- 05 · ¿La promo de pintura dejó plata?
-- En mayo de 2026, toda la pintura tuvo 25% de descuento. Se compara con el mes anterior y con el siguiente.
-- Técnicas: comparación contra una base, STRUCT, UNNEST, cálculo del punto de equilibrio

WITH meses AS (
  SELECT m.orden, m.nombre, SUM(v.cantidad) AS unidades, SUM(v.venta) AS venta, SUM(v.margen) AS margen
  FROM ferreteria.v_ventas AS v
  JOIN UNNEST([
    STRUCT(1 AS orden, 'Abril, sin promo' AS nombre, 4 AS mes),
    STRUCT(2, 'Mayo, con promo', 5),
    STRUCT(3, 'Junio, sin promo', 6)]) AS m USING (mes)
  WHERE v.familia = 'Pintura' AND v.anio = 2026
  GROUP BY m.orden, m.nombre
)
SELECT
  nombre, unidades, venta, margen,
  ROUND(margen / unidades, 2) AS deja_por_unidad,
  -- unidades que habría que haber vendido para ganar lo mismo que en abril
  CAST(CEIL(ROUND(FIRST_VALUE(margen) OVER (ORDER BY orden) * unidades / margen, 4)) AS INT64) AS unidades_para_empatar_abril
FROM meses
ORDER BY orden;
