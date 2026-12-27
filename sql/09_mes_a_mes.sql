-- 09 · ¿Cómo viene cada vendedor, mes a mes, contra el año anterior?
-- Técnicas: GENERATE_ARRAY para que no falte ningún mes, PIVOT para pasar los meses a columnas

WITH base AS (
  SELECT v.vendedor, m AS mes,
    SUM(IF(v.anio = 2026 AND v.mes = m, v.venta, 0)) AS v1,
    SUM(IF(v.anio = 2025 AND v.mes = m, v.venta, 0)) AS v0
  FROM ferreteria.v_ventas AS v, UNNEST(GENERATE_ARRAY(1, 11)) AS m
  GROUP BY v.vendedor, mes
)
SELECT * FROM (SELECT vendedor, mes, ROUND(100 * (SAFE_DIVIDE(v1, v0) - 1), 1) AS var_pct FROM base)
PIVOT (ANY_VALUE(var_pct) FOR mes IN (1 AS ene, 2 AS feb, 3 AS mar, 4 AS abr, 5 AS may, 6 AS jun,
                                      7 AS jul, 8 AS ago, 9 AS sep, 10 AS oct, 11 AS nov))
ORDER BY vendedor;
