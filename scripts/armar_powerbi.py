"""Arma el proyecto de Power BI (powerbi/CasoFerreteria.pbip): modelo, medidas, cinco páginas, tema y fondos de marca.

Uso:  python3 scripts/armar_powerbi.py        (necesita Pillow)
"""
import hashlib, json, os, shutil, uuid
from PIL import Image, ImageDraw, ImageFont

B = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
NAME = 'CasoFerreteria'
OUT = f'{B}/powerbi'; SM = f'{OUT}/{NAME}.SemanticModel'; RP = f'{OUT}/{NAME}.Report'
for d in (SM, RP): shutil.rmtree(d, ignore_errors=True)
g = lambda *k: str(uuid.uuid5(uuid.NAMESPACE_URL, 'caso-ferreteria/' + '/'.join(k)))   # ids fijos: volver a correrlo no cambia nada
hx = lambda s: hashlib.md5(s.encode()).hexdigest()[:20]


def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(txt)


wj = lambda path, obj: w(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')
ESQ = 'https://developer.microsoft.com/json-schemas/fabric'
plat = lambda t: {"$schema": f"{ESQ}/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": t, "displayName": NAME}, "config": {"version": "2.0", "logicalId": g(t)}}

# ---------------------------------------------------------------- modelo
wj(f'{SM}/definition.pbism', {"$schema": f"{ESQ}/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}})
wj(f'{SM}/.platform', plat('SemanticModel'))
w(f'{SM}/definition/database.tmdl', 'database\n\tcompatibilityLevel: 1567\n\n')
TABLAS = ['Calendario', 'Efectos', 'MesesPromo', 'Ventas', 'Productos', 'Clientes', 'Medidas']
w(f'{SM}/definition/model.tmdl', 'model Model\n\tculture: es-ES\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: es-UY\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n'
  + 'annotation PBI_QueryOrder = ' + json.dumps(['CarpetaDatos', 'Ventas', 'Productos', 'Clientes']) + '\n\n' + ''.join(f'ref table {t}\n' for t in TABLAS) + '\n')
w(f'{SM}/definition/expressions.tmdl', 'expression CarpetaDatos = "C:\\caso-ferreteria\\datos\\limpio\\" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
  f'\tlineageTag: {g("param")}\n\n\tannotation PBI_NavigationStepName = Navegación\n\n\tannotation PBI_ResultType = Text\n\n')
COLS = set()


def col(t, name, dtype, src=None, fmt=None, hidden=False, sortby=None, calc=False, key=False):
    COLS.add((t, name))
    s = f"\tcolumn '{name}'\n\t\tdataType: {dtype}\n" + ('\t\tisKey\n' if key else '') + ('\t\tisHidden\n' if hidden else '') + (f'\t\tformatString: {fmt}\n' if fmt else '')
    s += f'\t\tlineageTag: {g(t, name)}\n\t\tsummarizeBy: none\n' + ('\t\tisNameInferred\n' if calc else '') + f'\t\tsourceColumn: {src or name}\n' + (f"\t\tsortByColumn: '{sortby}'\n" if sortby else '')
    return s + '\n\t\tannotation SummarizationSetBy = Automatic\n\n'


def tabla(name, body, extra=''): w(f'{SM}/definition/tables/{name}.tmdl', f"table {name}\n{extra}\tlineageTag: {g(name)}\n\n" + body)


TXT, NUM, INT, DATE = 'type text', 'type number', 'Int64.Type', 'type date'
SQL = {TXT: 'string', NUM: 'double', INT: 'int64', DATE: 'dateTime'}


def csv_table(name, fname, cols, hidden=()):
    body = ''.join(col(name, c, SQL[t], fmt='Short Date' if t == DATE else None, hidden=c in hidden) for c, t in cols)
    tl = ', '.join('{"%s", %s}' % c for c in cols)
    lines = ['let', f'    Origen = Csv.Document(File.Contents(CarpetaDatos & "{fname}"), [Delimiter = ",", Columns = {len(cols)}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
             '    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),', f'    Tipos = Table.TransformColumnTypes(Encabezados, {{{tl}}}, "en-US")', 'in', '    Tipos']
    tabla(name, body + f"\tpartition {name} = m\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in lines) + '\n\tannotation PBI_ResultType = Table\n\n')


csv_table('Ventas', 'ventas.csv', [('id_linea', INT), ('nro_pedido', INT), ('fecha', DATE), ('cod_producto', TXT), ('cod_cliente', TXT), ('vendedor', TXT), ('canal', TXT), ('cantidad', INT), ('venta', NUM), ('margen', NUM), ('venta_lista', NUM)],
          hidden=('id_linea', 'nro_pedido', 'fecha', 'cod_producto', 'cod_cliente', 'cantidad', 'venta', 'margen', 'venta_lista'))
csv_table('Productos', 'productos.csv', [('cod_producto', TXT), ('producto', TXT), ('familia', TXT)])
csv_table('Clientes', 'clientes.csv', [('cod_cliente', TXT), ('cliente', TXT), ('rubro', TXT)])
cal = '''ADDCOLUMNS (
    CALENDAR ( DATE ( 2025, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Año", YEAR ( [Date] ),
    "MesNum", MONTH ( [Date] ),
    "Mes", SWITCH ( MONTH ( [Date] ), 1, "ene", 2, "feb", 3, "mar", 4, "abr", 5, "may", 6, "jun", 7, "jul", 8, "ago", 9, "sep", 10, "oct", 11, "nov", 12, "dic" ),
    "AñoMesNum", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
)'''
tabla('Calendario', col('Calendario', 'Date', 'dateTime', '[Date]', fmt='Short Date', calc=True, key=True) + col('Calendario', 'Año', 'int64', '[Año]', fmt='0', calc=True)
      + col('Calendario', 'MesNum', 'int64', '[MesNum]', calc=True, hidden=True) + col('Calendario', 'Mes', 'string', '[Mes]', calc=True, sortby='MesNum') + col('Calendario', 'AñoMesNum', 'int64', '[AñoMesNum]', calc=True, hidden=True)
      + "\tpartition Calendario = calculated\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in cal.split('\n')) + '\n', '\tdataCategory: Time\n')


def lista(name, campo, filas):
    d = ', '.join('{ "%s", %d }' % (t, i + 1) for i, t in enumerate(filas))
    tabla(name, col(name, campo, 'string', f'[{campo}]', calc=True, sortby='Orden') + col(name, 'Orden', 'int64', '[Orden]', calc=True, hidden=True)
          + f'\tpartition {name} = calculated\n\t\tmode: import\n\t\tsource = DATATABLE ( "{campo}", STRING, "Orden", INTEGER, {{ {d} }} )\n\n')


lista('Efectos', 'Efecto', ['Unidades', 'Mezcla', 'Precio'])
lista('MesesPromo', 'Mes', ['Abril, sin promo', 'Mayo, con promo', 'Junio, sin promo'])

M = []
PESO, PESO1, N0, PCT, PCT0 = '\\$ #,0', '\\$ #,0.0', '#,0', '+0.0%;-0.0%;0.0%', '+0%;-0%;0%'


def m(name, folder, fmt, dax, desc=''): M.append((name, folder, fmt, dax.strip('\n'), desc))


an = lambda e, a: f'CALCULATE ( {e}, Calendario[Año] = {a}, KEEPFILTERS ( Calendario[MesNum] <= 11 ) )'
m('Venta', 'Base', PESO, 'SUM ( Ventas[venta] )', 'Venta sin IVA, ya con el descuento restado.')
m('Ganancia', 'Base', PESO, 'SUM ( Ventas[margen] )', 'Venta menos costo de la mercadería. No incluye alquiler, sueldos ni otros gastos.')
m('Unidades', 'Base', N0, 'SUM ( Ventas[cantidad] )')
for b in ('Venta', 'Ganancia', 'Unidades'):
    f = N0 if b == 'Unidades' else PESO
    m(f'{b} 2025', 'Comparación', f, an(f'[{b}]', 2025), 'Enero a noviembre, los mismos meses que hay en 2026.')
    m(f'{b} 2026', 'Comparación', f, an(f'[{b}]', 2026), 'Enero a noviembre: los datos cierran el 30/11/2026.')
    m(f'Var {b.lower()} %', 'Comparación', PCT, f'IF ( NOT ISBLANK ( [{b} 2025] ), DIVIDE ( [{b} 2026] - [{b} 2025], [{b} 2025] ) )')
m('Var ganancia $', 'Comparación', '+\\$ #,0;-\\$ #,0;\\$ 0', '[Ganancia 2026] - [Ganancia 2025]')
m('De cada $ 100 quedan', 'Comparación', PESO1, '100 * DIVIDE ( [Ganancia 2026], [Venta 2026] )', 'Ganancia por cada $ 100 vendidos.')
m('De cada $ 100 quedaban en 2025', 'Comparación', PESO1, '100 * DIVIDE ( [Ganancia 2025], [Venta 2025] )')
m('Descuento 2026 %', 'Comparación', '0.0%', '1 - DIVIDE ( [Venta 2026], ' + an('SUM ( Ventas[venta_lista] )', 2026) + ' )', 'Lo que se resignó sobre el precio de lista.')
m('Efecto unidades', 'Más o más caro', PESO, 'DIVIDE ( ( [Unidades 2026] - [Unidades 2025] ) * [Venta 2025], [Unidades 2025] )', 'Lo que cambió la venta por vender más o menos unidades, al precio medio de 2025.')
m('Efecto precio', 'Más o más caro', PESO, '''
SUMX (
    VALUES ( Productos[cod_producto] ),
    IF ( [Unidades 2025] > 0, [Venta 2026] - [Unidades 2026] * DIVIDE ( [Venta 2025], [Unidades 2025] ) )
)''', 'Producto por producto: las unidades de 2026 por lo que cambió su precio medio.')
m('Efecto mezcla', 'Más o más caro', PESO, '[Venta 2026] - [Venta 2025] - [Efecto unidades] - [Efecto precio]', 'Lo que cambió por vender más de lo caro o de lo barato.')
m('Efecto', 'Más o más caro', PESO, 'SWITCH ( SELECTEDVALUE ( Efectos[Efecto] ), "Unidades", [Efecto unidades], "Mezcla", [Efecto mezcla], "Precio", [Efecto precio] )')
m('Piso de la cascada', 'Formato', PESO, 'MIN ( 0, MIN ( [Efecto unidades], [Efecto unidades] + [Efecto mezcla] ) ) * 1.35', 'Dónde empieza el eje de la cascada: deja lugar abajo para el número de la barra que baja.')
for b in ('Unidades', 'Venta', 'Ganancia'):
    m(f'{b} promo', 'La promo', N0 if b == 'Unidades' else PESO, f'''
VAR Orden = SELECTEDVALUE ( MesesPromo[Orden] )
RETURN
    IF (
        NOT ISBLANK ( Orden ),
        CALCULATE ( [{b}], REMOVEFILTERS ( Calendario ), REMOVEFILTERS ( Productos ), Calendario[Año] = 2026, Calendario[MesNum] = Orden + 3, Productos[familia] = "Pintura" )
    )''', 'Pintura: abril y junio sin promo, mayo con 25% de descuento.')
pro = lambda b, i: f'CALCULATE ( [{b} promo], MesesPromo[Orden] = {i} )'
m('Ganancia por unidad en abril', 'La promo', PESO, f'DIVIDE ( {pro("Ganancia", 1)}, {pro("Unidades", 1)} )')
m('Ganancia por unidad en mayo', 'La promo', PESO, f'DIVIDE ( {pro("Ganancia", 2)}, {pro("Unidades", 2)} )')
m('Unidades vendidas en mayo', 'La promo', N0, pro('Unidades', 2))
m('Unidades que hacían falta', 'La promo', N0, f'ROUNDUP ( ROUND ( DIVIDE ( {pro("Ganancia", 1)}, [Ganancia por unidad en mayo] ), 4 ), 0 )', 'Cuántas unidades había que vender con el descuento para ganar lo mismo que en abril.')
m('Cierre', 'Clientes', 'Short Date', 'CALCULATE ( MAX ( Ventas[fecha] ), REMOVEFILTERS () )', 'Última fecha con datos.')
vent = 'Ventas[cantidad] > 0, Ventas[fecha] > EDATE ( Fin, -12 )'
m('Última compra', 'Clientes', 'Short Date', 'CALCULATE ( MAX ( Ventas[fecha] ), Ventas[cantidad] > 0 )')
m('Meses con compra', 'Clientes', N0, f'VAR Fin = [Cierre]\nRETURN\n    CALCULATE ( COUNTROWS ( SUMMARIZE ( Ventas, Calendario[AñoMesNum] ) ), {vent} )', 'Meses distintos con compra en los últimos 12.')
m('Clientes en silencio', 'Clientes', N0, '''
VAR Fin = [Cierre]
RETURN
    COUNTROWS (
        FILTER (
            VALUES ( Clientes[cod_cliente] ),
            Clientes[cod_cliente] <> "C000" && [Meses con compra] >= 4 && INT ( Fin - [Última compra] ) >= 75
        )
    )''', 'Compraron en 4 meses o más durante el último año y llevan 75 días o más sin volver.')
m('Compraba por mes', 'Clientes', PESO, f'''
VAR Fin = [Cierre]
RETURN
    SUMX (
        FILTER ( VALUES ( Clientes[cod_cliente] ), [Clientes en silencio] = 1 ),
        DIVIDE ( CALCULATE ( [Venta], {vent} ), [Meses con compra] )
    )''', 'Promedio de los meses en que compró. Solo clientes en silencio.')
m('Días sin comprar', 'Clientes', N0, 'IF ( HASONEVALUE ( Clientes[cod_cliente] ) && [Clientes en silencio] = 1, INT ( [Cierre] - [Última compra] ) )')
m('Lo atendía', 'Clientes', None, '''
VAR Ult = [Última compra]
RETURN
    IF ( HASONEVALUE ( Clientes[cod_cliente] ) && [Clientes en silencio] = 1, CALCULATE ( MAX ( Ventas[vendedor] ), Ventas[fecha] = Ult ) )''')
con = 'FILTER ( ALL ( Clientes[cod_cliente], Clientes[cliente] ), Clientes[cod_cliente] <> "C000" )'
m('Parte de la venta', 'Clientes', '0.0%', f'IF ( HASONEVALUE ( Clientes[cod_cliente] ) && SELECTEDVALUE ( Clientes[cod_cliente] ) <> "C000", DIVIDE ( [Venta 2026], SUMX ( {con}, [Venta 2026] ) ) )', 'Sobre la venta a clientes con nombre.')
m('Venta de los 10 primeros', 'Clientes', PESO, f'IF ( HASONEVALUE ( Clientes[cod_cliente] ) && SELECTEDVALUE ( Clientes[cod_cliente] ) <> "C000" && RANKX ( {con}, [Venta 2026] ) <= 10, [Venta 2026] )')
m('Los 10 primeros pesan', 'Clientes', '0.0%', f'DIVIDE ( SUMX ( TOPN ( 10, {con}, [Venta 2026] ), [Venta 2026] ), SUMX ( {con}, [Venta 2026] ) )')
for b in ('Venta', 'Ganancia', 'Unidades'):
    m(f'Texto {b.lower()}', 'Formato', None, f'FORMAT ( [Var {b.lower()} %], "+0.0%;-0.0%;0.0%" ) & " contra 2025"')
    m(f'Color {b.lower()}', 'Formato', None, f'IF ( [Var {b.lower()} %] < 0, "#A63A2B", "#1B6B45" )')
m('Texto quedan', 'Formato', None, '"antes " & FORMAT ( [De cada $ 100 quedaban en 2025], "\\$ 0.0" )')
m('Color quedan', 'Formato', None, 'IF ( [De cada $ 100 quedan] < [De cada $ 100 quedaban en 2025], "#A63A2B", "#1B6B45" )')
m('Color de celda', 'Formato', None, '''
VAR V = [Var venta %]
RETURN
    SWITCH ( TRUE (), ISBLANK ( V ), BLANK (), V <= -0.15, "#D69A90", V < 0, "#F3DCD7", V < 0.15, "#DCE5E0", V < 0.3, "#9DB3A8", "#0F3828" )''')
m('Color de letra', 'Formato', None, 'IF ( [Var venta %] >= 0.3, "#FFFAF4", "#042315" )')
NM = {x[0] for x in M}; assert len(NM) == len(M)
mb = ''
for n, folder, fmt, dax, desc in M:
    ls = dax.split('\n')
    mb += (f'\t/// {desc}\n' if desc else '') + (f"\tmeasure '{n}' = {ls[0]}\n" if len(ls) == 1 else f"\tmeasure '{n}' =\n" + ''.join(f'\t\t\t{l}\n' for l in ls))
    mb += (f'\t\tformatString: {fmt}\n' if fmt else '') + f'\t\tdisplayFolder: {folder}\n\t\tlineageTag: {g("medida", n)}\n\n'
tabla('Medidas', mb + col('Medidas', 'Columna', 'int64', '[x]', calc=True, hidden=True) + '\tpartition Medidas = calculated\n\t\tmode: import\n\t\tsource = ROW ( "x", 0 )\n\n')
w(f'{SM}/definition/relationships.tmdl', ''.join(f"relationship {g('rel', a, b)}\n\tfromColumn: {a}.{b}\n\ttoColumn: {c}.{d}\n\n" for a, b, c, d in
  [('Ventas', 'fecha', 'Calendario', 'Date'), ('Ventas', 'cod_producto', 'Productos', 'cod_producto'), ('Ventas', 'cod_cliente', 'Clientes', 'cod_cliente')]))

# ---------------------------------------------------------------- informe
S = f'{ESQ}/item/report'
wj(f'{RP}/definition.pbir', {"$schema": f"{S}/definitionProperties/1.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
wj(f'{RP}/.platform', plat('Report'))
wj(f'{RP}/definition/version.json', {"$schema": f"{S}/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
# Roboto se ve solo donde está instalada. La lista de respaldo evita que Power BI caiga en una letra con serifa.
ROBOTO = "Roboto, 'Segoe UI', wf_segoe-ui_normal, helvetica, arial, sans-serif"
sol = lambda c: {"solid": {"color": c}}
eje = {"labelColor": sol('#4F5E55'), "fontFamily": ROBOTO, "fontSize": 10}
tab = {"columnHeaders": [{"fontColor": sol('#4F5E55'), "backColor": sol('#FFFFFF'), "fontFamily": ROBOTO, "fontSize": 10}], "values": [{"fontFamily": ROBOTO, "fontSize": 10, "fontColorPrimary": sol('#042315'), "backColorPrimary": sol('#FFFFFF'), "backColorSecondary": sol('#FFFFFF')}],
       "grid": [{"gridHorizontalColor": sol('#EADFCB'), "gridVertical": False, "rowPadding": 4}], "total": [{"fontFamily": ROBOTO, "bold": True, "fontColor": sol('#042315'), "backColor": sol('#FFFFFF')}]}
TEMA = {"name": "TemaBeritan", "dataColors": ["#0F3828", "#C7AB6E", "#757566", "#E3D5BA", "#8C7440", "#1D5A41", "#A63A2B", "#042315"],
        "foreground": "#042315", "foregroundNeutralSecondary": "#4F5E55", "background": "#FFFFFF", "backgroundLight": "#FFFAF4", "backgroundNeutral": "#EADFCB", "tableAccent": "#C7AB6E", "good": "#1B6B45", "neutral": "#C7AB6E", "bad": "#A63A2B",
        "textClasses": {"callout": {"fontFace": ROBOTO, "fontSize": 24, "color": "#042315"}, "title": {"fontFace": ROBOTO, "fontSize": 11, "color": "#042315"}, "header": {"fontFace": ROBOTO, "fontSize": 11, "color": "#042315"}, "label": {"fontFace": ROBOTO, "fontSize": 10, "color": "#4F5E55"}},
        "visualStyles": {"*": {"*": {"background": [{"show": True, "color": sol('#FFFFFF'), "transparency": 0}], "border": [{"show": True, "color": sol('#EADFCB'), "radius": 0, "width": 1}], "dropShadow": [{"show": False}],
                                     "title": [{"show": True, "fontFamily": ROBOTO, "fontSize": 11, "bold": True, "fontColor": sol('#042315')}], "categoryAxis": [dict(eje, gridlineShow=False)], "valueAxis": [dict(eje, showAxisTitle=False, gridlineColor=sol('#EADFCB'))],
                                     "legend": [{"labelColor": sol('#4F5E55'), "fontFamily": ROBOTO, "position": "Top"}]}},
                         "tableEx": {"*": tab}, "pivotTable": {"*": dict(tab, rowHeaders=[{"fontFamily": ROBOTO, "fontColor": sol('#042315')}])}}}
wj(f'{RP}/StaticResources/RegisteredResources/TemaBeritan.json', TEMA)
wj(f'{RP}/StaticResources/SharedResources/BaseThemes/CY24SU06.json', TEMA)
PAG = [('resumen', 'Resumen', 'Vendió más y ganó menos'), ('vendedores', 'Vendedores', 'Martín deja la mayor ganancia; Lucía es quien más descuenta'), ('productos', 'Productos', 'De las herramientas queda poco: $ 14 de cada $ 100'),
       ('promo', 'La promo', 'La promo vendió más pintura y dejó la quinta parte de la ganancia'), ('clientes', 'Clientes', '16 clientes que compraban seguido dejaron de comprar')]

L = lambda v: {"expr": {"Literal": {"Value": v}}}
T = lambda s: L("'" + s.replace("'", "''") + "'")
C = lambda c: {"solid": {"color": T(c)}}
SI, NO = L('true'), L('false')
P = lambda **k: [{"properties": k}]


def FM(p): assert p in NM, p; return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": p}}
def FC(t, p): assert (t, p) in COLS, (t, p); return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": p}}


def proj(f, nombre=None):
    k = next(iter(f)); r = {"field": f, "queryRef": f"{f[k]['Expression']['SourceRef']['Entity']}.{f[k]['Property']}", "nativeQueryRef": f[k]['Property']}
    if r["queryRef"] == 'Medidas.Efecto': r["nativeQueryRef"] = 'Efecto ($)'   # la columna Efectos[Efecto] se llama igual: con el nombre repetido Power BI web no dibuja la cascada
    return dict(r, displayName=nombre) if nombre else r


Z = {}


def vis(pag, key, tipo, x, y, an, al, roles=None, title=None, sort=None, obj=None, alt=None, caja=True, cont=None):
    Z[pag] = Z.get(pag, 0) + 1
    v = {"visualType": tipo}
    if roles:
        v["query"] = {"queryState": {r: {"projections": [proj(*(f if isinstance(f, tuple) else (f,))) for f in fs]} for r, fs in roles.items()}}
        if sort: v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
    if obj: v["objects"] = obj
    co = {"general": P(altText=T(alt or title or key))}
    co["title"] = P(show=SI, text=T(title)) if title else P(show=NO)
    if not caja: co.update({k: P(show=NO) for k in ('background', 'border', 'dropShadow')})
    v["visualContainerObjects"] = dict(co, **(cont or {}))
    if tipo not in ('textbox', 'actionButton'): v["drillFilterOtherVisuals"] = True
    n = hx(pag + key)
    wj(f'{RP}/definition/pages/{hx(pag)}/visuals/{n}/visual.json', {"$schema": f"{S}/definition/visualContainer/2.0.0/schema.json", "name": n,
       "position": {"x": x, "y": y, "z": Z[pag], "width": an, "height": al, "tabOrder": Z[pag]}, "visual": v})


def texto(pag, key, x, y, an, al, parrafos, cont=None):
    est = lambda t, tam, c, neg: {"value": t, "textStyle": {"fontFamily": ROBOTO, "fontSize": tam, "color": c, **({"fontWeight": "bold"} if neg else {})}}
    vis(pag, key, 'textbox', x, y, an, al, obj={"general": [{"properties": {"paragraphs": [{"textRuns": [est(*r) for r in p]} for p in parrafos]}}]}, alt=' '.join(r[0] for p in parrafos for r in p), caja=False, cont=cont)


def tarjeta(pag, key, x, y, an, titulo, medida, base=None, al=100):
    vis(pag, key, 'card', x, y, an, al, roles={"Values": [FM(medida)]}, title=titulo, obj={"labels": P(fontSize=L('22D'), color=C('#042315')), "categoryLabels": P(show=NO)}, cont={"padding": P(bottom=L('26D'))} if base else None)   # deja lugar a la línea de variación
    if base: vis(pag, key + 'd', 'card', x + 6, y + al - 32, an - 12, 28, roles={"Values": [FM('Texto ' + base)]}, alt=f'Variación de {titulo}', caja=False,
                 obj={"labels": P(fontSize=L('10D'), color={"solid": {"color": {"expr": FM('Color ' + base)}}}), "categoryLabels": P(show=NO)})


def filtros(pag, cs):
    for i, (t, c, n) in enumerate(cs):
        vis(pag, 'f' + c, 'slicer', X + i * 200, 84, 188, 62, roles={"Values": [FC(t, c)]}, alt=f'Filtro por {n.lower()}', obj={"data": P(mode=T('Dropdown')), "header": P(show=SI, text=T(n), textSize=L('10D')), "selection": P(singleSelect=NO)})


color = lambda k, c: {"properties": {"fill": C(c)}, "selector": {"metadata": 'Medidas.' + k}}
X, AN, MENU = 204, 1052, 184
for pid, nom, tit in PAG:
    texto(pid, 'titulo', X - 6, 2, 1060, 48, [[(tit, '20pt', '#042315', True)]], cont={"padding": P(top=L('0D'), bottom=L('0D'))})   # sin margen: si no, aparece una barra de desplazamiento
    sub = {'promo': 'Pintura con 25% de descuento en mayo de 2026, contra el mes anterior y el siguiente', 'clientes': 'Compraron en 4 meses o más durante el último año y llevan 75 días o más sin volver. Cierre: 30/11/2026'}.get(pid, 'Enero a noviembre de 2026 contra los mismos meses de 2025. El título describe el total, sin filtros')
    texto(pid, 'sub', X - 6, 48, 1060, 32, [[(sub, '10pt', '#4F5E55', False)]])
    for i, (q, n2, _) in enumerate(PAG):     # el menú está dibujado en el fondo; encima van botones transparentes
        vis(pid, 'ir' + q, 'actionButton', 12, 92 + i * 46, 160, 40, alt=f'Ir a la página {n2}', caja=False,
            obj={"icon": [{"properties": {"shapeType": T('blank')}, "selector": {"id": "default"}}], "outline": P(show=NO), "fill": P(show=NO), "text": P(show=NO)},
            cont={"visualLink": P(show=SI, type=T('PageNavigation'), navigationSection=T(hx(q)))})
MES, VEN, FAM, CAN = ('Calendario', 'Mes', 'Mes'), ('Ventas', 'vendedor', 'Vendedor'), ('Productos', 'familia', 'Familia'), ('Ventas', 'canal', 'Canal')
MEDIO = (AN - 3 * 12) / 4

p = 'resumen'; filtros(p, [MES, VEN, FAM, CAN])
for i, (t, md, b) in enumerate([('Venta', 'Venta 2026', 'venta'), ('Ganancia', 'Ganancia 2026', 'ganancia'), ('De cada $ 100 quedan', 'De cada $ 100 quedan', 'quedan'), ('Unidades', 'Unidades 2026', 'unidades')]):
    tarjeta(p, f'k{i}', X + i * (MEDIO + 12), 156, MEDIO, t, md, b)
vis(p, 'meses', 'lineChart', X, 268, 640, 212, roles={"Category": [FC('Calendario', 'Mes')], "Y": [(FM('Venta 2026'), '2026'), (FM('Venta 2025'), '2025')]}, title='Venta de cada mes', sort=(FC('Calendario', 'Mes'), 'Ascending'),
    obj={"dataPoint": [color('Venta 2026', '#0F3828'), color('Venta 2025', '#C7AB6E')], "lineStyles": P(strokeWidth=L('3D'), showMarker=SI)})
vis(p, 'efectos', 'waterfallChart', X + 652, 268, 400, 212, roles={"Category": [FC('Efectos', 'Efecto')], "Y": [FM('Efecto')]}, title='¿Vendió más, o vendió más caro?', sort=(FC('Efectos', 'Efecto'), 'Ascending'),
    obj={"sentimentColors": P(increaseFill=C('#0F3828'), decreaseFill=C('#A63A2B'), totalFill=C('#C7AB6E')), "labels": P(show=SI), "categoryAxis": P(showAxisTitle=NO), "valueAxis": P(show=NO, start={"expr": FM('Piso de la cascada')})})
vis(p, 'familias', 'tableEx', X, 492, 640, 212, roles={"Values": [(FC('Productos', 'familia'), 'Familia'), (FM('Venta 2026'), 'Venta'), (FM('Var venta %'), 'Contra 2025'), (FM('Ganancia 2026'), 'Ganancia'), (FM('De cada $ 100 quedan'), 'De cada $ 100 quedan'), (FM('De cada $ 100 quedaban en 2025'), 'En 2025')]}, title='Qué vende y qué deja cada familia', sort=(FM('Venta 2026'), 'Descending'), obj={"grid": P(rowPadding=L('1D'))})   # las 7 familias y el total sin barra vertical
H = lambda t: [(t, '12pt', '#C7AB6E', True)]
N = lambda t: [(t, '11pt', '#FFFAF4', False)]
texto(p, 'dice', X + 664, 498, 380, 200, [H('Qué dicen los números'), N('Salieron 10,4% menos unidades. La venta subió 2,6% porque los precios sumaron $ 3,9 millones.'), N('De cada $ 100 vendidos quedan $ 26,9; antes quedaban $ 28,8. Por eso la ganancia bajó 4,2%.'), N('(Total, sin filtros.)')])

p = 'vendedores'; filtros(p, [MES, FAM, CAN])
vis(p, 'barras', 'clusteredBarChart', X, 156, 520, 172, roles={"Category": [(FC('Ventas', 'vendedor'), 'Vendedor')], "Y": [(FM('Venta 2026'), '2026'), (FM('Venta 2025'), '2025')]}, title='Venta por vendedor', sort=(FM('Venta 2026'), 'Descending'), obj={"dataPoint": [color('Venta 2026', '#0F3828'), color('Venta 2025', '#C7AB6E')], "labels": P(show=SI), "valueAxis": P(show=NO), "categoryAxis": P(showAxisTitle=NO)})
vis(p, 'barras2', 'clusteredBarChart', X + 532, 156, 520, 172, roles={"Category": [(FC('Ventas', 'vendedor'), 'Vendedor')], "Y": [(FM('Ganancia 2026'), '2026'), (FM('Ganancia 2025'), '2025')]}, title='Ganancia por vendedor', sort=(FM('Ganancia 2026'), 'Descending'), obj={"dataPoint": [color('Ganancia 2026', '#0F3828'), color('Ganancia 2025', '#C7AB6E')], "labels": P(show=SI), "valueAxis": P(show=NO), "categoryAxis": P(showAxisTitle=NO)})
celda = {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": "Medidas.Var venta %"}
vis(p, 'calor', 'pivotTable', X, 338, AN, 176, roles={"Rows": [(FC('Ventas', 'vendedor'), 'Vendedor')], "Columns": [FC('Calendario', 'Mes')], "Values": [FM('Var venta %')]}, title='Mes a mes contra el año anterior: verde sube, rojo baja',
    obj={"values": [{"properties": {"backColor": {"solid": {"color": {"expr": FM('Color de celda')}}}, "fontColor": {"solid": {"color": {"expr": FM('Color de letra')}}}}, "selector": celda}], "subTotals": P(rowSubtotals=NO, columnSubtotals=NO)})
vis(p, 'tabla', 'tableEx', X, 524, AN, 180, roles={"Values": [(FC('Ventas', 'vendedor'), 'Vendedor'), (FM('Venta 2026'), 'Venta'), (FM('Var venta %'), 'Venta contra 2025'), (FM('Ganancia 2026'), 'Ganancia'), (FM('Var ganancia %'), 'Ganancia contra 2025'), FM('De cada $ 100 quedan'), (FM('Descuento 2026 %'), 'Descuento')]}, title='Quién vende y quién deja', sort=(FM('Venta 2026'), 'Descending'), obj={"grid": P(rowPadding=L('1D'))})

p = 'productos'; filtros(p, [MES, VEN, FAM, CAN])
vis(p, 'tabla', 'tableEx', X, 156, 684, 548, roles={"Values": [(FC('Productos', 'producto'), 'Producto'), (FC('Productos', 'familia'), 'Familia'), (FM('Unidades 2026'), 'Unidades'), (FM('Venta 2026'), 'Venta'), (FM('Ganancia 2026'), 'Ganancia'), (FM('Var ganancia $'), 'Contra 2025'), (FM('De cada $ 100 quedan'), 'De cada $ 100')]}, title='Productos, de mayor a menor ganancia', sort=(FM('Ganancia 2026'), 'Descending'),
    obj={"columnHeaders": P(autoSizeColumnWidth=NO), "columnWidth": [{"properties": {"value": L(f'{an}D')}, "selector": {"metadata": q}} for q, an in
         (('Productos.producto', 152), ('Productos.familia', 92), ('Medidas.Unidades 2026', 74), ('Medidas.Venta 2026', 92), ('Medidas.Ganancia 2026', 92), ('Medidas.Var ganancia $', 82), ('Medidas.De cada $ 100 quedan', 60))]})   # las 7 columnas sin barra horizontal
vis(p, 'quedan', 'clusteredBarChart', X + 692, 156, 360, 268, roles={"Category": [(FC('Productos', 'familia'), 'Familia')], "Y": [FM('De cada $ 100 quedan')]}, title='De cada $ 100 quedan', sort=(FM('De cada $ 100 quedan'), 'Descending'), obj={"dataPoint": P(fill=C('#C7AB6E')), "labels": P(show=SI), "valueAxis": P(show=NO), "categoryAxis": P(showAxisTitle=NO)})
vis(p, 'cambio', 'clusteredBarChart', X + 692, 436, 360, 268, roles={"Category": [(FC('Productos', 'familia'), 'Familia')], "Y": [FM('Var ganancia $')]}, title='Cuánto cambió la ganancia contra 2025', sort=(FM('Var ganancia $'), 'Ascending'), obj={"dataPoint": P(fill=C('#0F3828')), "labels": P(show=SI), "valueAxis": P(show=NO), "categoryAxis": P(showAxisTitle=NO)})

p = 'promo'
for i, b in enumerate(('Unidades', 'Venta', 'Ganancia')):
    vis(p, b, 'clusteredColumnChart', X + i * 355, 92, 342, 330, roles={"Category": [FC('MesesPromo', 'Mes')], "Y": [(FM(f'{b} promo'), b)]}, title=b, sort=(FC('MesesPromo', 'Mes'), 'Ascending'), obj={"dataPoint": P(fill=C(['#0F3828', '#757566', '#C7AB6E'][i])), "labels": P(show=SI), "valueAxis": P(show=NO, start=L('0D'))})
for i, (t, md) in enumerate([('Hacían falta para no perder', 'Unidades que hacían falta'), ('Unidades vendidas en mayo', 'Unidades vendidas en mayo'), ('Cada unidad dejaba en abril', 'Ganancia por unidad en abril'), ('Cada unidad dejó en mayo', 'Ganancia por unidad en mayo')]):
    tarjeta(p, f'k{i}', X + i * (MEDIO + 12), 436, MEDIO, t, md)
texto(p, 'dice', X + 12, 554, AN - 24, 146, [H('Antes de la próxima promo'), N('Dividí lo que te deja hoy cada unidad por lo que te va a dejar con el descuento. Eso te dice por cuánto tenés que multiplicar lo que vendés.'), N('Acá: $ 257 ÷ $ 42 = 6,1 veces. Se vendió 1,2 veces.')])

p = 'clientes'
for i, (t, md) in enumerate([('Clientes en silencio', 'Clientes en silencio'), ('Compraban por mes, entre todos', 'Compraba por mes'), ('Los 10 primeros pesan', 'Los 10 primeros pesan')]):
    tarjeta(p, f'k{i}', X + i * 355, 92, 342, t, md)
vis(p, 'silencio', 'tableEx', X, 206, 620, 498, roles={"Values": [(FC('Clientes', 'cliente'), 'Cliente'), (FC('Clientes', 'rubro'), 'Rubro'), FM('Lo atendía'), FM('Días sin comprar'), FM('Compraba por mes')]}, title='A quién llamar primero', sort=(FM('Compraba por mes'), 'Descending'))
vis(p, 'diez', 'tableEx', X + 632, 206, 420, 498, roles={"Values": [(FC('Clientes', 'cliente'), 'Cliente'), (FM('Venta de los 10 primeros'), 'Venta 2026')]}, title='Los 10 que más compran', sort=(FM('Venta de los 10 primeros'), 'Descending'), obj={"total": P(totals=NO)})

# ---------------------------------------------------------------- fondos con el menú
def letra(peso, tam):
    f = ImageFont.truetype(f'{B}/tablero/fuentes/roboto.ttf', int(tam * 2))
    f.set_variation_by_axes([peso if b'eight' in a['name'] else 100 for a in f.get_variation_axes()]); return f


OSC = {'resumen': (X + 652, 492, 400, 212), 'promo': (X, 548, AN, 156)}
for pid, nom, _ in PAG:
    im = Image.new('RGB', (2560, 1440), '#FFFAF4'); d = ImageDraw.Draw(im)
    ini, med, fin = (29, 53, 39), (12, 42, 27), (4, 35, 21)
    for y in range(1440):
        t = y / 1439; a_, b_, u = (ini, med, t / .45) if t < .45 else (med, fin, (t - .45) / .55)
        d.line((0, y, MENU * 2, y), fill=tuple(int(a_[k] + (b_[k] - a_[k]) * u) for k in range(3)))
    d.rectangle((0, 0, 2560, 7), fill='#C7AB6E')
    lg = Image.open(f'{B}/tablero/fuentes/logo.png').convert('RGBA'); lg = lg.resize((round(lg.width * 72 / lg.height), 72), Image.LANCZOS); im.paste(lg, (36, 40), lg)
    d.text((92, 40), 'Juan Pablo Beritán', font=letra(700, 11.5), fill='#FFFAF4'); d.text((92, 72), 'Datos para negocios', font=letra(400, 10), fill='#E3D5BA')
    for i, (q, n2, _) in enumerate(PAG):
        x0, y0, x1, y1 = 24, 184 + i * 92, 344, 264 + i * 92
        if q == pid: d.polygon([(x0, y0), (x1 - 18, y0), (x1, y0 + 18), (x1, y1), (x0, y1)], fill='#C7AB6E')
        d.text((x0 + 24, y0 + 22), n2, font=letra(700 if q == pid else 500, 13), fill='#042315' if q == pid else '#E3D5BA')
    for i, t in enumerate(('Ferretería inventada:', 'los datos se crearon', 'para este caso.')): d.text((36, 1330 + i * 30), t, font=letra(400, 10), fill='#E3D5BA')
    if pid in OSC:
        x, y, a_, h = OSC[pid]; d.rectangle((x * 2, y * 2, (x + a_) * 2, (y + h) * 2), fill='#0F3828'); d.rectangle((x * 2, y * 2, x * 2 + 8, (y + h) * 2), fill='#C7AB6E')
    im.save(f'{RP}/StaticResources/RegisteredResources/fondo-{pid}.png', optimize=True)
    img = {"name": T(f'fondo-{pid}.png'), "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": f'fondo-{pid}.png'}}}, "scaling": T('Fit')}
    wj(f'{RP}/definition/pages/{hx(pid)}/page.json', {"$schema": f"{S}/definition/page/2.0.0/schema.json", "name": hx(pid), "displayName": nom, "displayOption": "FitToPage", "height": 720, "width": 1280,
       "objects": {"background": P(image={"image": img}, transparency=L('0D'))}})
wj(f'{RP}/definition/pages/pages.json', {"$schema": f"{S}/definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [hx(p[0]) for p in PAG], "activePageName": hx('resumen')})
wj(f'{RP}/definition/report.json', {"$schema": f"{S}/definition/report/2.0.0/schema.json",
   "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "5.55", "type": "SharedResources"}, "customTheme": {"name": "TemaBeritan.json", "reportVersionAtImport": "5.55", "type": "RegisteredResources"}}, "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU06", "path": "BaseThemes/CY24SU06.json", "type": "BaseTheme"}]},
   {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": "TemaBeritan.json", "path": "TemaBeritan.json", "type": "CustomTheme"}] + [{"name": f'fondo-{p[0]}.png', "path": f'fondo-{p[0]}.png', "type": "Image"} for p in PAG]}],
   "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
wj(f'{OUT}/{NAME}.pbip', {"$schema": f"{ESQ}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
print('powerbi/' + NAME + '.pbip:', len(M), 'medidas,', len(PAG), 'páginas,', sum(Z.values()), 'objetos')
