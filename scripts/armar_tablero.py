"""Arma tablero/index.html: un solo archivo, con los datos y la tipografía adentro. Se abre con doble clic.

Uso:  python3 scripts/armar_tablero.py
"""
import base64, csv, json, os, sys
from collections import defaultdict as dd
sys.path.insert(0, os.path.dirname(__file__))
from comprobar import B, cli, limpias, prod, c2, D

b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
cods = sorted(prod) + ['SIN-000']; ip = {c: i for i, c in enumerate(cods)}
ven = sorted({l['ven'] for l in limpias}); can = ['Mostrador', 'Reparto', 'Web']
ag, cl = dd(lambda: [0, D(0), D(0), D(0)]), dd(D)
for l in limpias:
    if l['f'].month == 12: continue                       # diciembre no tiene con qué compararse
    m = (l['f'].year - 2025) * 12 + l['f'].month - 1
    z = ag[m, ven.index(l['ven']), ip[l['cod']], can.index(l['can'])]
    z[0] += l['q']; z[1] += l['venta']; z[2] += l['venta'] - l['costo'] if l['costo'] is not None else 0; z[3] += l['q'] * l['px']
    if l['cli'] != 'C000': cl[m, l['cli'], ven.index(l['ven'])] += l['venta']
n = lambda x: float(x) if x % 1 else int(x)
sil = [[r[0], r[1], r[2], r[3], r[4], int(r[5]), int(r[6]), float(r[7])] for r in list(csv.reader(open(f'{B}/resultados/06_quien_dejo_de_comprar.csv', encoding='utf-8')))[1:]]
dat = dict(prod=[[c, prod[c]['producto'], prod[c]['familia']] if c in prod else [c, 'Sin identificar', 'Sin identificar'] for c in cods], ven=ven, can=can,
           ag=[[*k, z[0], n(z[1]), n(z[2]), n(z[3])] for k, z in sorted(ag.items())], sil=sil,
           cl=[[*k, n(v)] for k, v in sorted(cl.items()) if k[0] > 11], cli={c: x['cliente'] for c, x in cli.items()})
F = os.path.join(B, 'tablero', 'fuentes')
css = ''.join(f'@font-face{{font-family:Roboto;font-weight:{w};font-display:swap;src:url(data:font/woff2;base64,{b64(f"{F}/Roboto-{x}.woff2")}) format("woff2")}}\n' for w, x in ((400, 'Regular'), (500, 'Medium'), (700, 'Bold'), (900, 'Black')))
h = open(f'{B}/tablero/plantilla.html', encoding='utf-8').read()
h = h.replace('/*FUENTES*/', css).replace('/*LOGO*/', 'data:image/png;base64,' + b64(f'{B}/tablero/fuentes/logo.png')).replace('/*DATOS*/', json.dumps(dat, ensure_ascii=False, separators=(',', ':')))
open(f'{B}/tablero/index.html', 'w', encoding='utf-8').write(h)
print('tablero/index.html', len(h) // 1024, 'KB;', len(dat['ag']), 'filas')
