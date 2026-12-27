# Vendió más. ¿Ganó más?

Una ferretería vendió 2,6% más que el año pasado y ganó 4,2% menos. Este caso muestra cómo se encuentra la causa: limpieza y consultas en **BigQuery**, un tablero en **Power BI** y otro que se abre en el navegador.

> **El negocio es inventado.** Los datos, los vendedores y los clientes se crearon con un programa para este caso, con errores a propósito como los que trae cualquier archivo exportado de un sistema.

![Tablero: resumen](capturas/tablero-resumen.png)

## Qué dicen los datos

Enero a noviembre de 2026 contra los mismos meses de 2025, en pesos uruguayos sin IVA.

1. **No vendió más: vendió más caro.** Salieron 10,4% menos unidades. Eso restó $ 3,8 millones; los precios sumaron $ 3,9 millones y la mezcla de productos, $ 0,9 millones.
2. **Lo segundo que más vende es lo que menos deja.** Las herramientas venden $ 10,6 millones y dejan $ 14 de cada $ 100. La tornillería vende la cuarta parte y deja $ 53 de cada $ 100.
3. **La promo salió cara.** Pintura con 25% de descuento en mayo: vendió casi lo mismo en pesos que abril y dejó $ 66 mil en vez de $ 324 mil. Para ganar lo mismo había que vender 7.680 unidades; se vendieron 1.560.
4. **16 clientes que compraban seguido dejaron de comprar.** Entre todos, compraban unos $ 301 mil por mes en los meses en que compraban.
5. **Vender más no es dejar más.** La vendedora que más descuenta (4,8%) vendió 4,9% más y ganó 0,3% más.

Qué haría con esto: revisar precios de compra y descuentos en herramientas, hacer la cuenta antes de la próxima promo y llamar a esos 16 clientes, empezando por los que más compraban.

## El SQL

Nueve archivos, cada uno con una pregunta. Corridos en BigQuery.

| Archivo | Pregunta | Qué usa |
| --- | --- | --- |
| [01_limpiar](sql/01_limpiar.sql) | ¿Qué filas son ventas de verdad? | `SAFE.PARSE_DATE`, `SAFE_CAST`, `NORMALIZE`, `ROW_NUMBER`, costo por fecha de vigencia, `CLUSTER BY` |
| [02_controlar](sql/02_controlar.sql) | ¿Puedo confiar en la tabla limpia? | `ASSERT`: si un control falla, se corta |
| [03_mas_o_mas_caro](sql/03_mas_o_mas_caro.sql) | ¿Vendió más, o vendió más caro? | Separación en unidades, mezcla y precio |
| [04_que_deja_ganancia](sql/04_que_deja_ganancia.sql) | ¿Qué familias dejan ganancia? | `RANK`, comparación de puestos |
| [05_la_promo](sql/05_la_promo.sql) | ¿La promo dejó plata? | `STRUCT`, `UNNEST`, `FIRST_VALUE`, punto de equilibrio |
| [06_quien_dejo_de_comprar](sql/06_quien_dejo_de_comprar.sql) | ¿Quién compraba seguido y no volvió? | `DECLARE`, `DATE_DIFF`, `HAVING` |
| [07_vendedores](sql/07_vendedores.sql) | ¿Quién vende y quién deja ganancia? | `ROLLUP`, `GROUPING` |
| [08_de_cuantos_dependes](sql/08_de_cuantos_dependes.sql) | ¿De cuántos clientes depende la venta? | `QUALIFY`, ventanas acumuladas |
| [09_mes_a_mes](sql/09_mes_a_mes.sql) | ¿Cómo le fue a cada vendedor cada mes? | `PIVOT` |

Los resultados están en [`resultados`](resultados).

![La consulta de la promo en BigQuery](capturas/bigquery-promo.png)

## La limpieza

| Qué traía el archivo | Qué se hizo |
| --- | --- |
| 33.078 filas | Quedaron 32.881 ventas |
| Tres días exportados dos veces | 188 filas repetidas, afuera |
| Filas de prueba | 9, afuera |
| 37 códigos que no existen en el catálogo | Quedan como «Sin identificar»: suman en la venta, no en la ganancia |
| Fechas en dos formatos, decimales con coma, vendedores escritos de varias formas | Unificados |
| Costos que cambian en el año | Cada venta toma el costo vigente ese día |

Nada se borra en silencio: cada fila descartada queda con su motivo.

## Los tableros

Los dos tienen las mismas cinco páginas: Resumen, Vendedores, Productos, La promo y Clientes.

- **En el navegador:** bajá [`tablero/index.html`](tablero/index.html) y abrilo con doble clic. Es un solo archivo, con filtros, y anda en el celular.
- **En Power BI:** [`powerbi/CasoFerreteria.pbip`](powerbi), con 47 medidas DAX. Cómo abrirlo está en la [guía](GUIA.md).

![Tablero: vendedores](capturas/tablero-vendedores.png)

## Cómo se controló

- [`scripts/comprobar.py`](scripts/comprobar.py) recalcula todo en Python desde los archivos crudos, por otro camino, y lo compara con lo que dio BigQuery: las siete consultas de análisis coinciden al centavo.
- Las cifras del tablero del navegador se compararon con los mismos resultados.

## Carpetas

| Carpeta | Qué tiene |
| --- | --- |
| `datos/crudo` | Los cuatro archivos como salen del «sistema», con errores |
| `datos/limpio` | Las tablas limpias que usa Power BI |
| `sql`, `resultados` | Las consultas y lo que dieron |
| `tablero`, `powerbi` | Los dos tableros |
| `scripts` | Los programas que crean los datos, controlan y arman los tableros |

---

Hecho por [Juan Pablo Beritán](https://jpberitan-data.github.io), analista de datos.
