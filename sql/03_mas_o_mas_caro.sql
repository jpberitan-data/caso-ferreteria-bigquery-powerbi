-- 03 · ¿Vendiste más, o vendiste más caro?
-- Compara enero a noviembre de 2026 contra los mismos meses de 2025.
-- Técnicas: agregación condicional con SUM(IF()), efectos de volumen, mezcla y precio

WITH por_producto AS (
  SELECT
    cod_producto,
    SUM(IF(anio = 2025, cantidad, 0)) AS q0, SUM(IF(anio = 2026, cantidad, 0)) AS q1,
    SUM(IF(anio = 2025, venta, 0)) AS v0, SUM(IF(anio = 2026, venta, 0)) AS v1
  FROM ferreteria.v_ventas
  WHERE mes <= 11
  GROUP BY cod_producto
),
totales AS (
  SELECT SUM(q0) AS q0, SUM(q1) AS q1, SUM(v0) AS v0, SUM(v1) AS v1,
         SUM(v1 - q1 * SAFE_DIVIDE(v0, q0)) AS efecto_precio
  FROM por_producto
)
SELECT
  v0 AS venta_2025, v1 AS venta_2026,
  ROUND((q1 - q0) * v0 / q0, 2) AS por_unidades,
  ROUND(v1 - v0 - efecto_precio - (q1 - q0) * v0 / q0, 2) AS por_mezcla,
  ROUND(efecto_precio, 2) AS por_precio,
  ROUND(100 * (v1 / v0 - 1), 2) AS var_venta_pct,
  ROUND(100 * (q1 / q0 - 1), 2) AS var_unidades_pct
FROM totales;
