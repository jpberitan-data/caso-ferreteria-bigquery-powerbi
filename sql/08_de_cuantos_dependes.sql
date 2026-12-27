-- 08 · ¿De cuántos clientes depende la venta?
-- Venta de enero a noviembre de 2026 a clientes con nombre (sin consumidor final).
-- Técnicas: ventana acumulada, participación sobre el total, QUALIFY

SELECT
  ROW_NUMBER() OVER w AS puesto,
  cod_cliente, cliente, rubro,
  SUM(venta) AS venta_2026,
  ROUND(100 * SUM(venta) / SUM(SUM(venta)) OVER (), 2) AS parte_pct,
  ROUND(100 * SUM(SUM(venta)) OVER (w ROWS UNBOUNDED PRECEDING) / SUM(SUM(venta)) OVER (), 2) AS acumulado_pct
FROM ferreteria.v_ventas
JOIN ferreteria.clientes USING (cod_cliente)
WHERE anio = 2026 AND mes <= 11 AND cod_cliente != 'C000'
GROUP BY cod_cliente, cliente, rubro
QUALIFY puesto <= 10
WINDOW w AS (ORDER BY SUM(venta) DESC, cod_cliente)
ORDER BY puesto;
