"""Genera los cuatro archivos crudos de la ferretería INVENTADA, con errores puestos a propósito.

Uso:  python3 scripts/generar_datos.py
No usa datos de ningún negocio real. Con la misma semilla sale siempre lo mismo.
"""
import csv, os, random
from datetime import date, timedelta

R = random.Random(2027)
SAL = os.path.join(os.path.dirname(__file__), '..', 'datos', 'crudo')
INI, FIN = date(2025, 1, 2), date(2026, 11, 30)

# familia: (margen sobre venta en 2025, suba de precio 2026, suba de costo 2026, peso en la venta)
FAM = {
    'Herramientas': (0.21, 0.09, 0.145, 0.22), 'Pintura': (0.30, 0.11, 0.115, 0.24),
    'Sanitaria': (0.38, 0.12, 0.11, 0.17), 'Electricidad': (0.34, 0.10, 0.10, 0.16),
    'Tornillería': (0.52, 0.13, 0.09, 0.11), 'Jardín': (0.33, 0.10, 0.12, 0.10)}
PROD = {
    'Herramientas': [('Taladro percutor 13 mm', 3490), ('Amoladora 115 mm', 2690), ('Atornillador a batería', 4290), ('Juego de llaves 12 piezas', 1490), ('Martillo carpintero', 420), ('Nivel de aluminio 60 cm', 560), ('Sierra caladora', 3150), ('Cinta métrica 5 m', 195)],
    'Pintura': [('Látex interior 20 L', 3890), ('Látex exterior 20 L', 4690), ('Látex interior 4 L', 990), ('Esmalte sintético 1 L', 460), ('Fijador 4 L', 690), ('Membrana líquida 20 L', 4390), ('Rodillo antigota', 230), ('Pincel n.º 20', 129.5)],
    'Sanitaria': [('Grifería de cocina', 1890), ('Grifería de baño', 1590), ('Flexible 40 cm', 149.5), ('Sifón doble', 235), ('Caño de 20 mm x 4 m', 189.5), ('Llave de paso 1/2"', 265), ('Descarga de cisterna', 590), ('Cinta de teflón', 39.5)],
    'Electricidad': [('Cable 2 mm x 100 m', 1990), ('Llave térmica 20 A', 285), ('Disyuntor diferencial', 1390), ('Lámpara LED 9 W', 89.5), ('Tomacorriente doble', 165), ('Portalámparas', 59.5), ('Alargue 5 m', 390), ('Panel LED 18 W', 420)],
    'Tornillería': [('Tornillos para madera x 100', 189.5), ('Tarugos de 8 mm x 100', 149.5), ('Tornillos autoperforantes x 100', 229.5), ('Bulones 1/4" x 25', 175), ('Clavos 2" x 1 kg', 159.5), ('Arandelas x 100', 98.5), ('Bisagras x 2', 119.5), ('Escuadras x 4', 135)],
    'Jardín': [('Manguera 20 m', 890), ('Bordeadora eléctrica', 2990), ('Tijera de podar', 460), ('Tierra abonada 20 L', 245), ('Regador 10 L', 290), ('Pala de punta', 590), ('Rastrillo', 390), ('Aspersor', 255)]}
VEND = [('V01', 'Lucía', 0.31, 0.10), ('V02', 'Martín', 0.29, 0.02), ('V03', 'Sofía', 0.22, 0.03), ('V04', 'Diego', 0.18, 0.04)]
ALIAS = {'Lucía': ['LUCIA', 'Lucia ', 'lucía'], 'Martín': ['MARTIN', 'Martin', 'martín '], 'Sofía': ['SOFIA', 'Sofia'], 'Diego': ['DIEGO', ' diego']}
CANAL = ['Mostrador', 'Reparto', 'Web']
ESTAC = {1: .92, 2: .88, 3: 1.02, 4: .97, 5: .95, 6: .90, 7: .92, 8: .98, 9: 1.06, 10: 1.12, 11: 1.14, 12: 1.16}


def red(x):                      # precios de lista que terminan en 0, 5 o medio peso
    return round(x * 2) / 2 if x < 200 else float(round(x / 5) * 5)


productos, costos, precio = [], [], {}
n = 0
for fam, items in PROD.items():
    mg, sp, sc, _ = FAM[fam]
    for nom, base in items:
        n += 1
        cod = f'{fam[:3].upper().replace("Í", "I")}-{n:03d}'
        productos.append((cod, nom, fam))
        c = base * (1 - mg - R.uniform(-.03, .03))
        for desde, fp, fc in ((date(2025, 1, 1), 1, 1), (date(2025, 7, 1), 1.02, 1.02), (date(2026, 1, 1), 1.02 * (1 + sp), 1.02 * (1 + sc)), (date(2026, 7, 1), 1.04 * (1 + sp), 1.045 * (1 + sc))):
            precio[cod, desde] = red(base * fp)
            costos.append((cod, desde, round(c * fc, 2)))
LISTAS = [date(2025, 1, 1), date(2025, 7, 1), date(2026, 1, 1), date(2026, 7, 1)]
lista = lambda d: max(x for x in LISTAS if x <= d)

RUB = ['Constructora', 'Sanitario', 'Electricista', 'Pintor', 'Comercio', 'Particular']
APE = ['Acosta', 'Barrios', 'Cabrera', 'Duarte', 'Etcheverry', 'Falero', 'Giménez', 'Hernández', 'Ibarra', 'Larrosa', 'Méndez', 'Núñez', 'Olivera', 'Píriz', 'Quiroga', 'Rivero', 'Sosa', 'Techera', 'Umpiérrez', 'Viera']
clientes = [('C000', 'Consumidor final', 'Mostrador', 'V03')]
peso, baja, alta = {}, {}, {}
for i in range(1, 161):
    cod = f'C{i:03d}'
    rub = R.choices(RUB, [2, 3, 3, 3, 2, 4])[0]
    clientes.append((cod, f'{rub} {R.choice(APE)} {i:03d}', rub, R.choices([v[0] for v in VEND], [v[2] for v in VEND])[0]))
    peso[cod] = R.paretovariate(1.15)
    if R.random() < .15: alta[cod] = date(2025, 3, 1) + timedelta(R.randrange(560))
tot = sum(peso.values()); peso = {k: min(v, tot * .045) for k, v in peso.items()}
for c in R.sample([k for k in sorted(peso, key=peso.get, reverse=True)[8:70] if k not in alta], 14):
    baja[c] = date(2026, 6, 15) + timedelta(R.randrange(70))   # los que dejan de comprar
cv = {c[0]: c[3] for c in clientes}
dto_v = {v[0]: v[3] for v in VEND}; nom_v = {v[0]: v[1] for v in VEND}
codf = {f: [p[0] for p in productos if p[2] == f] for f in FAM}
fam_de = {p[0]: p[2] for p in productos}

filas, ped, lin = [], 10000, 0
d = INI
while d <= FIN:
    if d.weekday() != 6 and (d.month, d.day) not in ((1, 1), (5, 1), (7, 18), (8, 25), (12, 25)):
        crec = 0.965 if d.year == 2026 else 1.0
        k = 23 * ESTAC[d.month] * crec * (1.25 if d.weekday() == 5 else 1)
        promo = d.year == 2026 and d.month == 5
        for _ in range(max(6, int(R.gauss(k, 3)))):
            act = [c for c in peso if not (c in baja and d >= baja[c]) and not (c in alta and d < alta[c])]
            cli = 'C000' if R.random() < .42 else R.choices(act, [peso[c] for c in act])[0]
            ven = R.choices([v[0] for v in VEND], [v[2] for v in VEND])[0] if cli == 'C000' else cv[cli]
            can = R.choices(CANAL, [.78, .04, .18] if cli == 'C000' else [.40, .48, .12])[0]
            ped += 1
            w = {f: FAM[f][3] for f in FAM}
            if promo: w['Pintura'] *= 1.35
            if d.month in (9, 10, 11, 12): w['Jardín'] *= 1.5
            for _ in range(R.choices([1, 2, 3, 4, 5], [30, 28, 20, 13, 9])[0]):
                f = R.choices(list(w), list(w.values()))[0]
                p = R.choice(codf[f]); base = precio[p, lista(d)]
                q = R.choice([1, 1, 1, 2]) if base > 1200 else R.randint(1, 4) if base > 300 else R.randint(1, 12)
                if cli != 'C000' and base < 1200: q = int(q * R.uniform(1, 2.4)) or 1
                dto = 0
                if promo and f == 'Pintura': dto = 25
                elif cli != 'C000' and R.random() < dto_v[ven] * 6: dto = R.choice([10, 12, 15] if ven == 'V01' else [5, 5, 10])
                lin += 1
                filas.append([lin, ped, d, p, cli, nom_v[ven], can, q, base, dto])
                if R.random() < .012:      # devolución de esa línea, unos días después
                    lin += 1
                    filas.append([lin, ped, min(FIN, d + timedelta(R.randint(1, 9))), p, cli, nom_v[ven], can, -max(1, q // 2), base, dto])
    d += timedelta(1)

# ---------------------------------------------------------------- errores a propósito
salida = []
dup = {date(2025, 10, 14), date(2026, 3, 18), date(2026, 9, 8)}   # tres días que se exportaron dos veces
repetidas = []
for i, p, f, prod, cli, ven, can, q, pr, dto in filas:
    fecha = f.isoformat() if R.random() < .7 else f.strftime('%d/%m/%Y')
    px = f'{pr:.2f}' if R.random() < .75 else f'{pr:.2f}'.replace('.', ',')
    pc = prod if R.random() < .93 else R.choice([prod.lower(), f' {prod}', f'{prod} '])
    vn = ven if R.random() < .85 else R.choice(ALIAS[ven])
    fila = [i, p, fecha, pc, cli, vn, can if R.random() < .95 else can.upper(), q, px, dto if dto or R.random() < .5 else '']
    salida.append(fila)
    if f in dup: repetidas.append(fila)
for j in range(9):                                               # cargas de prueba del sistema
    lin += 1; salida.insert(R.randrange(len(salida)), [lin, 99990 + j, '2026-02-10', 'PRUEBA', 'C000', 'Diego', 'Mostrador', 1, '99999.00', ''])
for j in range(37):                                              # código que nadie dio de alta
    k = R.randrange(len(salida))
    if salida[k][3] != 'PRUEBA' and salida[k] not in repetidas: salida[k][3] = 'SIN-000'
salida += repetidas


def guardar(nombre, cab, filas):
    with open(os.path.join(SAL, nombre), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh, lineterminator='\n'); w.writerow(cab); w.writerows(filas)


guardar('ventas.csv', 'id_linea,nro_pedido,fecha,cod_producto,cod_cliente,vendedor,canal,cantidad,precio_unitario,descuento_pct'.split(','), salida)
guardar('productos.csv', ['cod_producto', 'producto', 'familia'], productos)
guardar('costos.csv', ['cod_producto', 'vigente_desde', 'costo_unitario'], costos)
guardar('clientes.csv', ['cod_cliente', 'cliente', 'rubro', 'cod_vendedor'], clientes)
print(len(salida), 'líneas de venta;', len(repetidas), 'repetidas;', len(baja), 'clientes que dejan de comprar')
