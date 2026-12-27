-- 07 · ¿Quién vende más y quién deja más?
-- Técnicas: ROLLUP para sumar el total en la misma consulta, GROUPING(), descuento real sobre precio de lista

SELECT
  IF(GROUPING(v.vendedor) = 1, 'Total', v.vendedor) AS vendedor,
  SUM(IF(anio = 2026, venta, 0)) AS venta_2026,
  ROUND(100 * (SUM(IF(anio = 2026, venta, 0)) / SUM(IF(anio = 2025, venta, 0)) - 1), 2) AS var_venta_pct,
  SUM(IF(anio = 2026, margen, 0)) AS margen_2026,
  ROUND(100 * (SUM(IF(anio = 2026, margen, 0)) / SUM(IF(anio = 2025, margen, 0)) - 1), 2) AS var_margen_pct,
  ROUND(100 * SUM(IF(anio = 2026, margen, 0)) / SUM(IF(anio = 2026, venta, 0)), 2) AS deja_cada_100_pesos,
  ROUND(100 * (1 - SUM(IF(anio = 2026, venta, 0)) / SUM(IF(anio = 2026, cantidad * precio_unitario, 0))), 2) AS descuento_real_pct
FROM ferreteria.v_ventas AS v
WHERE mes <= 11
GROUP BY ROLLUP (v.vendedor)
ORDER BY GROUPING(v.vendedor), venta_2026 DESC;
