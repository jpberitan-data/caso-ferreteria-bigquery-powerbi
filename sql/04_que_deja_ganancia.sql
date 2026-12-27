-- 04 · ¿Qué familia vende más y cuál deja más?
-- Técnicas: agregación en un CTE, RANK() sobre dos medidas, SAFE_DIVIDE

WITH familias AS (
  SELECT
    familia,
    SUM(IF(anio = 2026, venta, 0)) AS venta_2026,
    SUM(IF(anio = 2026, margen, 0)) AS margen_2026,
    SUM(IF(anio = 2025, venta, 0)) AS venta_2025,
    SUM(IF(anio = 2025, margen, 0)) AS margen_2025
  FROM ferreteria.v_ventas
  WHERE mes <= 11 AND familia != 'Sin identificar'
  GROUP BY familia
)
SELECT
  familia, venta_2026, margen_2026,
  ROUND(100 * SAFE_DIVIDE(margen_2026, venta_2026), 2) AS deja_cada_100_pesos,
  ROUND(100 * SAFE_DIVIDE(margen_2025, venta_2025), 2) AS dejaba_en_2025,
  RANK() OVER (ORDER BY venta_2026 DESC) AS puesto_por_venta,
  RANK() OVER (ORDER BY margen_2026 DESC) AS puesto_por_ganancia
FROM familias
ORDER BY puesto_por_venta;
