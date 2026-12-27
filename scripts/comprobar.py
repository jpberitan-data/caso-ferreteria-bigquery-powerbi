"""Recalcula todo desde los archivos crudos, por un camino distinto al SQL, lo compara con lo que dio BigQuery
(resultados/*.csv) y escribe datos/limpio/*.csv para Power BI.

Uso:  python3 scripts/comprobar.py
"""
import csv, os
from math import ceil
from collections import defaultdict as dd
from datetime import date
from decimal import Decimal as D, ROUND_HALF_UP

B = os.path.join(os.path.dirname(__file__), '..')
leer = lambda n: list(csv.DictReader(open(f'{B}/datos/crudo/{n}.csv', encoding='utf-8')))
c2 = lambda x: x.quantize(D('0.01'), ROUND_HALF_UP)
sin = str.maketrans('áéíóú', 'aeiou')
prod = {p['cod_producto']: p for p in leer('productos')}
cli = {c['cod_cliente']: c for c in leer('clientes')}
cos = dd(list)
for r in leer('costos'): cos[r['cod_producto']].append((date.fromisoformat(r['vigente_desde']), D(r['costo_unitario'])))
VN = {'lucia': 'Lucía', 'martin': 'Martín', 'sofia': 'Sofía', 'diego': 'Diego'}

vistos, limpias, fuera = set(), [], dd(int)
crudo = leer('ventas')
for r in crudo:
    cod = r['cod_producto'].strip().upper()
    if cod == 'PRUEBA': fuera['prueba'] += 1; continue
    if r['id_linea'] in vistos: fuera['repetida'] += 1; continue
    vistos.add(r['id_linea'])
    f = r['fecha']; f = date.fromisoformat(f) if '-' in f else date(int(f[6:]), int(f[3:5]), int(f[:2]))
    q, dto = int(r['cantidad']), D(r['descuento_pct'] or 0)
    px = D(r['precio_unitario'].replace(',', '.'))
    ok = cod in prod
    costo = max((x for x in cos[cod] if x[0] <= f), default=(None, None))[1] if ok else None
    limpias.append(dict(id=int(r['id_linea']), ped=int(r['nro_pedido']), f=f, cod=cod if ok else 'SIN-000', fam=prod[cod]['familia'] if ok else 'Sin identificar',
        prod=prod[cod]['producto'] if ok else 'Sin identificar', cli=r['cod_cliente'], ven=VN[r['vendedor'].strip().lower().translate(sin)],
        can=r['canal'].strip().capitalize(), q=q, px=px, dto=dto, venta=c2(q * px * (100 - dto) / 100), costo=c2(q * costo) if ok else None))

A = lambda y, m0=1, m1=11: [l for l in limpias if l['f'].year == y and m0 <= l['f'].month <= m1]
V = lambda ls: sum((l['venta'] for l in ls), D(0))
M = lambda ls: sum((l['venta'] - l['costo'] for l in ls if l['costo'] is not None), D(0))
U = lambda ls: sum(l['q'] for l in ls)
P = lambda x, y, n=2: (D(100) * x / y).quantize(D(1).scaleb(-n), ROUND_HALF_UP)
a, b = A(2025), A(2026)


def por(ls, k):
    d = dd(list)
    for l in ls: d[l[k]].append(l)
    return d


def esperado():
    r = {}
    pa, pb = por(a, 'cod'), por(b, 'cod')
    ep = sum(V(pb.get(c, [])) - U(pb.get(c, [])) * V(pa[c]) / U(pa[c]) for c in pa)
    eu = (U(b) - U(a)) * V(a) / U(a)
    r['03_mas_o_mas_caro'] = [[V(a), V(b), c2(eu), c2(V(b) - V(a) - ep - eu), c2(ep), P(V(b) - V(a), V(a)), P(D(U(b) - U(a)), D(U(a)))]]
    fa, fb = por(a, 'fam'), por(b, 'fam')
    fs = sorted((f for f in fb if f != 'Sin identificar'), key=lambda f: -V(fb[f])); g = sorted(fs, key=lambda f: -M(fb[f]))
    r['04_que_deja_ganancia'] = [[f, V(fb[f]), M(fb[f]), P(M(fb[f]), V(fb[f])), P(M(fa[f]), V(fa[f])), i + 1, g.index(f) + 1] for i, f in enumerate(fs)]
    pin = lambda m: [l for l in A(2026, m, m) if l['fam'] == 'Pintura']
    r['05_la_promo'] = [[n, U(pin(m)), V(pin(m)), M(pin(m)), c2(M(pin(m)) / U(pin(m))), ceil((M(pin(4)) * U(pin(m)) / M(pin(m))).quantize(D('0.0001')))] for n, m in (('Abril, sin promo', 4), ('Mayo, con promo', 5), ('Junio, sin promo', 6))]
    fin = max(l['f'] for l in limpias); q = []
    for c, ls in por([l for l in limpias if l['cli'] != 'C000' and l['q'] > 0 and l['f'] > date(fin.year - 1, fin.month, fin.day)], 'cli').items():
        u = max(l['f'] for l in ls); ms = len({(l['f'].year, l['f'].month) for l in ls})
        if (fin - u).days >= 75 and ms >= 4:
            q.append([c, cli[c]['cliente'], cli[c]['rubro'], next(l['ven'] for l in ls if l['f'] == u), u, (fin - u).days, ms, c2(V(ls) / ms)])
    r['06_quien_dejo_de_comprar'] = sorted(q, key=lambda x: (-x[-1], x[0]))
    va, vb = por(a, 'ven'), por(b, 'ven')
    fila = lambda n, x, y: [n, V(y), P(V(y) - V(x), V(x)), M(y), P(M(y) - M(x), M(x)), P(M(y), V(y)), P(sum(l['q'] * l['px'] for l in y) - V(y), sum(l['q'] * l['px'] for l in y))]
    r['07_vendedores'] = [fila(v, va[v], vb[v]) for v in sorted(vb, key=lambda v: -V(vb[v]))] + [fila('Total', a, b)]
    cb = por([l for l in b if l['cli'] != 'C000'], 'cli'); tot = sum(V(x) for x in cb.values()); ac = D(0); o = []
    for i, c in enumerate(sorted(cb, key=lambda c: -V(cb[c]))[:10]):
        ac += V(cb[c]); o.append([i + 1, c, cli[c]['cliente'], cli[c]['rubro'], V(cb[c]), P(V(cb[c]), tot), P(ac, tot)])
    r['08_de_cuantos_dependes'] = o
    vm = lambda ls, m: V([l for l in ls if l['f'].month == m])
    r['09_mes_a_mes'] = [[v] + [P(vm(vb[v], m) - vm(va[v], m), vm(va[v], m), 1) for m in range(1, 12)] for v in sorted(vb)]
    return r


if __name__ == '__main__':
    mal = 0
    print(f'Filas del archivo: {len(crudo)} = {len(limpias)} ventas + {fuera["repetida"]} repetidas + {fuera["prueba"]} de prueba')
    for n, filas in esperado().items():
        bq = list(csv.reader(open(f'{B}/resultados/{n}.csv', encoding='utf-8')))[1:]
        igual = lambda x, y: D(y) == x if isinstance(x, D) else str(x) == y
        dif = [(x, y) for x, y in zip(filas, bq) if len(x) != len(y) or not all(igual(p, q) for p, q in zip(x, y))]
        ok = len(filas) == len(bq) and not dif; mal += not ok
        print('OK ' if ok else 'MAL', n, len(filas), 'filas', [] if ok else dif[:2])
    def escribe(n, cols, filas):
        with open(f'{B}/datos/limpio/{n}.csv', 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh, lineterminator='\n'); w.writerow(cols.split(',')); w.writerows(filas)
    # margen = 0 cuando el producto no se pudo identificar: no hay costo para restar
    escribe('ventas', 'id_linea,nro_pedido,fecha,cod_producto,cod_cliente,vendedor,canal,cantidad,venta,margen,venta_lista',
            [[l['id'], l['ped'], l['f'], l['cod'], l['cli'], l['ven'], l['can'], l['q'], l['venta'], 0 if l['costo'] is None else l['venta'] - l['costo'], l['q'] * l['px']] for l in sorted(limpias, key=lambda l: l['id'])])
    escribe('productos', 'cod_producto,producto,familia', [list(p.values()) for p in prod.values()] + [['SIN-000', 'Sin identificar', 'Sin identificar']])
    escribe('clientes', 'cod_cliente,cliente,rubro', [[c['cod_cliente'], c['cliente'], c['rubro']] for c in cli.values()])
    raise SystemExit(1 if mal else 0)
