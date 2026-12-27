-- 01 · Limpiar las ventas
-- Pregunta: ¿qué filas del archivo son ventas de verdad?
-- Técnicas: SAFE.PARSE_DATE, SAFE_CAST, NORMALIZE, ROW_NUMBER() para las repetidas, LEFT JOIN por vigencia, CLUSTER BY
-- Las tablas crudas entran con todas las columnas como STRING: así ningún valor raro se pierde al cargar.

CREATE OR REPLACE TABLE ferreteria.productos AS
SELECT cod_producto, producto, familia FROM ferreteria.crudo_productos
UNION ALL
SELECT 'SIN-000', 'Sin identificar', 'Sin identificar';

CREATE OR REPLACE TABLE ferreteria.clientes AS
SELECT cod_cliente, cliente, rubro FROM ferreteria.crudo_clientes;

-- Cada costo vale desde su fecha hasta el día anterior al costo siguiente
CREATE OR REPLACE TABLE ferreteria.costos AS
SELECT
  cod_producto,
  CAST(vigente_desde AS DATE) AS desde,
  LEAD(CAST(vigente_desde AS DATE), 1, DATE '9999-12-31')
    OVER (PARTITION BY cod_producto ORDER BY vigente_desde) AS hasta,
  CAST(costo_unitario AS NUMERIC) AS costo_unitario
FROM ferreteria.crudo_costos;

-- Mismas filas que el archivo, con cada valor en su tipo y el motivo de descarte
CREATE OR REPLACE TABLE ferreteria.ventas_revisadas AS
WITH tipadas AS (
  SELECT
    SAFE_CAST(id_linea AS INT64) AS id_linea,
    SAFE_CAST(nro_pedido AS INT64) AS nro_pedido,
    COALESCE(SAFE.PARSE_DATE('%Y-%m-%d', fecha), SAFE.PARSE_DATE('%d/%m/%Y', fecha)) AS fecha,
    UPPER(TRIM(cod_producto)) AS cod_original,
    TRIM(cod_cliente) AS cod_cliente,
    -- «LUCIA», «Lucia » y «lucía» son la misma persona: se comparan sin tildes ni mayúsculas
    INITCAP(REGEXP_REPLACE(NORMALIZE(LOWER(TRIM(vendedor)), NFD), r'\pM', '')) AS vendedor_sin_tilde,
    INITCAP(TRIM(canal)) AS canal,
    SAFE_CAST(cantidad AS INT64) AS cantidad,
    SAFE_CAST(REPLACE(precio_unitario, ',', '.') AS NUMERIC) AS precio_unitario,
    COALESCE(SAFE_CAST(NULLIF(descuento_pct, '') AS NUMERIC), 0) AS descuento_pct
  FROM ferreteria.crudo_ventas
)
SELECT
  * EXCEPT (vendedor_sin_tilde),
  CASE vendedor_sin_tilde
    WHEN 'Lucia' THEN 'Lucía' WHEN 'Martin' THEN 'Martín' WHEN 'Sofia' THEN 'Sofía' ELSE vendedor_sin_tilde
  END AS vendedor,
  CASE
    WHEN cod_original = 'PRUEBA' THEN 'Prueba del sistema'
    WHEN ROW_NUMBER() OVER (PARTITION BY id_linea ORDER BY nro_pedido) > 1 THEN 'Línea repetida'
  END AS motivo_descarte
FROM tipadas;

-- La tabla que usan todas las consultas y el tablero
CREATE OR REPLACE TABLE ferreteria.ventas
CLUSTER BY fecha, cod_producto AS
SELECT
  v.id_linea, v.nro_pedido, v.fecha,
  COALESCE(p.cod_producto, 'SIN-000') AS cod_producto,
  v.cod_cliente, v.vendedor, v.canal, v.cantidad, v.precio_unitario, v.descuento_pct,
  ROUND(v.cantidad * v.precio_unitario * (100 - v.descuento_pct) / 100, 2) AS venta,
  ROUND(v.cantidad * c.costo_unitario, 2) AS costo      -- vacío si el producto no está identificado
FROM ferreteria.ventas_revisadas AS v
LEFT JOIN ferreteria.productos AS p ON p.cod_producto = v.cod_original
LEFT JOIN ferreteria.costos AS c
  ON c.cod_producto = v.cod_original AND v.fecha >= c.desde AND v.fecha < c.hasta
WHERE v.motivo_descarte IS NULL;

-- Una línea de venta con la familia al lado, y el margen solo donde hay costo
CREATE OR REPLACE VIEW ferreteria.v_ventas AS
SELECT v.*, p.producto, p.familia, v.venta - v.costo AS margen,
       EXTRACT(YEAR FROM v.fecha) AS anio, EXTRACT(MONTH FROM v.fecha) AS mes
FROM ferreteria.ventas AS v
JOIN ferreteria.productos AS p USING (cod_producto);
