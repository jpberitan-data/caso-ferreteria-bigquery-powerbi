# Cómo repetir el caso

## 1. BigQuery, sin pagar

1. Entrá a la consola de BigQuery y creá un proyecto. La «zona de pruebas» no pide tarjeta.
2. En el editor, corré `CREATE SCHEMA ferreteria;`
3. Creá cuatro tablas subiendo los archivos de `datos/crudo`: `crudo_ventas`, `crudo_productos`, `crudo_clientes` y `crudo_costos`. En cada una elegí formato CSV, escribí las columnas a mano como `STRING` y poné 1 en «filas de encabezado que se omiten».
4. Corré los archivos de `sql` en orden, del 01 al 09.

**Dos cosas de la zona de pruebas.** Las tablas se borran solas a los 60 días: si pasó ese tiempo, volvé a cargarlas. Y ese vencimiento también alcanza a las particiones: si partís la tabla por una fecha de hace más de 60 días, perdés esas filas. Por eso acá se usa `CLUSTER BY` y no `PARTITION BY`.

## 2. Power BI (Windows)

1. Copiá los tres archivos de `datos/limpio` a `C:\caso-ferreteria\datos\limpio\`.
2. Abrí `powerbi/CasoFerreteria.pbip` con Power BI Desktop. Si no abre, activá «Proyecto de Power BI (.pbip)» en Opciones, Características en vista previa.
3. Tocá **Actualizar**. Si usás otra carpeta, cambiá el parámetro `CarpetaDatos` y terminalo en `\`.
4. Compará con estos valores, sin filtros:

| Medida | Tiene que dar |
| --- | --- |
| Venta 2025 / 2026 | $ 36.929.786 / $ 37.905.834 |
| Ganancia 2025 / 2026 | $ 10.649.130 / $ 10.200.906 |
| Unidades 2025 / 2026 | 77.443 / 69.423 |
| De cada $ 100 quedan | $ 26,9 |
| Efecto unidades / mezcla / precio | −$ 3.824.450 / $ 855.151 / $ 3.945.347 |
| Unidades que hacían falta | 7.680 |
| Clientes en silencio | 16 |
| Los 10 primeros pesan | 25,8% |

## 3. Volver a armar todo

Con Python 3 (y Pillow, solo para los fondos de Power BI):

```bash
python3 scripts/generar_datos.py
python3 scripts/comprobar.py
python3 scripts/armar_tablero.py
python3 scripts/armar_powerbi.py
```
