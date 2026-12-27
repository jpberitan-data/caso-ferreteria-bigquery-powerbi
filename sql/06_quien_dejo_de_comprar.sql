-- 06 · ¿Quién compraba seguido y dejó de comprar?
-- Un cliente está «en silencio» si compró en 4 meses distintos o más durante el último año
-- y lleva 75 días o más sin comprar. Cierre de los datos: 30/11/2026.
-- Técnicas: DATE_DIFF, COUNT(DISTINCT …), HAVING, venta promedio de los meses con compra

DECLARE cierre DATE DEFAULT (SELECT MAX(fecha) FROM ferreteria.ventas);

SELECT
  c.cod_cliente, c.cliente, c.rubro,
  ANY_VALUE(v.vendedor HAVING MAX v.fecha) AS vendedor,
  MAX(v.fecha) AS ultima_compra,
  DATE_DIFF(cierre, MAX(v.fecha), DAY) AS dias_sin_comprar,
  COUNT(DISTINCT DATE_TRUNC(v.fecha, MONTH)) AS meses_con_compra,
  ROUND(SUM(v.venta) / COUNT(DISTINCT DATE_TRUNC(v.fecha, MONTH)), 2) AS compraba_por_mes
FROM ferreteria.ventas AS v
JOIN ferreteria.clientes AS c USING (cod_cliente)
WHERE v.cod_cliente != 'C000'
  AND v.cantidad > 0
  AND v.fecha > DATE_SUB(cierre, INTERVAL 1 YEAR)
GROUP BY c.cod_cliente, c.cliente, c.rubro
HAVING dias_sin_comprar >= 75 AND meses_con_compra >= 4
ORDER BY compraba_por_mes DESC, c.cod_cliente;
