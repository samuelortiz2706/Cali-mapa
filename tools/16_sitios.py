"""Dos sitios hechos a medida segun las fotos que aporto el autor: la unidad El Parque (Calle 18 # 66-51) y el edificio de Smart Fit y Dollarcity (Calle 16 con Carrera 66).
Va al final, despues de 13_extras.py y antes de 15_antejardines.py. Ajusta piso, contornos y letreros en mundo.json y extras.json, y escribe sitios.json. Si se vuelve a correr, el resultado es el mismo salvo el orden de algunos puntos de los contornos."""
import json, math
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
R = Path(__file__).resolve().parent.parent / 'juego/src/datos'
D = json.load(open(R / 'mundo.json', encoding='utf8')); X = json.load(open(R / 'extras.json', encoding='utf8')); F = json.load(open(R / 'fachadas.json', encoding='utf8'))
cm = lambda r: [round(v * 100) for p in r for v in p[:2]]; mt = lambda r: [(a / 100, b / 100) for a, b in zip(r[::2], r[1::2])]
def ed(x, y): return next(i for i, e in enumerate(D['ed']) if any(i in c['e'] for c in D['ch'].values()) and Polygon(mt(e[0][0])).contains(Point(x, y)))
def partes(g): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > .05]
def piso(zona, quita=(), pon=None):
    for k, c in D['ch'].items():
        i, j = map(int, k.split(',')); T = D['t']; q = Polygon([(i * T, j * T), (i * T + T, j * T), (i * T + T, j * T + T), (i * T, j * T + T)]); z = zona.intersection(q)
        if z.is_empty: continue
        for n in (*quita, pon):
            if not n: continue
            g = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for r in c['s'].get(n) or []]); g = g.union(z) if n == pon else g.difference(z)
            c['s'][n] = [[cm(p.exterior.coords[:-1])] + [cm(h.coords[:-1]) for h in p.interiors] for p in partes(g)]
# ---------- El Parque. Marco local: a hacia adentro desde el bordillo de la Calle 18, b hacia el norte
O, V = (550.75, 3400.), (.0654, .99786); U = (V[1], -V[0]); P = lambda a, b: (O[0] + U[0] * a + V[0] * b, O[1] + U[1] * a + V[1] * b); caja = lambda a0, b0, a1, b1: Polygon([P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)])
port = ed(*P(8, -1)); D['ed'][port][0] = [cm([P(5.3, 2.2), P(5.3, -4), P(10.8, -4), P(10.8, 2.2)])]; D['ed'][port][3] = 0
piso(caja(-.2, -10.4, 6.6, 16.6), ('anden', 'patio'), 'concreto'); piso(caja(.15, 3, 6.1, 15.2), (), 'asfalto'); piso(caja(6.6, 3, 31, 16.6).union(caja(12.5, -4.5, 31, 4)), (), 'asfalto')
X['por'] = [p for p in X['por'] if math.dist(p[:2], (555.98, 3393.72)) > 1]
bl = {}
for (x, y), q in (((565, 3422), [[(554.1, 3418.4), (575.2, 3417.9), (575.4, 3425.7), (554.3, 3426.3)]]), ((584, 3418.5), [[(575.7, 3416.2), (592.4, 3415.5), (592.8, 3425.2), (576.1, 3425.7)]]), ((596, 3420), [[(592.9, 3417.4), (599.6, 3417.5), (599.2, 3425.2), (593, 3425.2)]]),
    ((565, 3432), [[(554.7, 3428.2), (581.4, 3427.), (581.6, 3435.6), (555.1, 3436.8)], [(581.5, 3427), (598.7, 3426.3), (599, 3432.5), (581.6, 3433.3)]]), ((594, 3401.5), None), ((617, 3398), None), ((629, 3413.5), None), ((633, 3424), None)):
    i = ed(x, y); a = mt(D['ed'][i][0][0]); a = a if Polygon(a).exterior.is_ccw else a[::-1]; bl[i] = [[list(p) for p in k] for k in (q or [a])]
# ---------- Smart Fit y Dollarcity: la curva del frente, suavizada, y el local retirado detras de las columnas
s = ed(395, 3430); K = [(419.2, 3446.6), (405.9, 3448.6), (399.2, 3448.8), (395.6, 3448.1), (389.4, 3445.5), (383.6, 3441.8), (379.5, 3436.8), (376.1, 3429.2), (374.6, 3418.1)]; fr = [K[0]]
for i in range(1, 7):
    a, b, c, d = K[i - 1:i + 3]; n = max(2, round(math.dist(b, c) / 1.3))
    if i == 1: a = (b[0] + (b[0] - c[0]), b[1] - .9)
    for t in range(n): t /= n; fr.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
fr += K[7:]; an = [(374.6, 3418.1), (414.1, 3411.2)] + fr[:-1]; D['ed'][s][0] = [cm(an)]; D['ed'][s][3] = len(an) - 1
g = Polygon(an); den = LineString(fr).buffer(2.3, join_style=2, cap_style=2, single_sided=False); inn = max(partes(g.difference(LineString([(2 * fr[0][0] - fr[1][0], 2 * fr[0][1] - fr[1][1])] + fr + [(2 * fr[-1][0] - fr[-2][0], 2 * fr[-1][1] - fr[-2][1])]).buffer(2.3))), key=lambda p: p.area)
c = list(inn.exterior.coords[:-1]); c = c if inn.exterior.is_ccw else c[::-1]; lf = LineString(fr); cerca = [abs(lf.distance(Point(p)) - 2.3) < .02 for p in c]; k0 = next(i for i in range(len(c)) if cerca[i] and not cerca[i - 1]); de = []
while cerca[k0 % len(c)]: de.append(c[k0 % len(c)]); k0 += 1
de = list(LineString(de).simplify(.02).coords)
via = unary_union([LineString(list(zip(v[3][::2], v[3][1::2]))).buffer(v[2] / 2 + .4) for v in D['via'] if len(v[3]) > 3]); z = lf.buffer(13).difference(via).intersection(Polygon([(366, 3413), (430, 3413), (430, 3475), (366, 3475)])).union(g)
an_ = unary_union([Polygon(mt(r[0])).buffer(0) for c_ in D['ch'].values() for r in c_['s'].get('anden') or [] if Polygon(mt(r[0])).intersects(z)]); piso(z.difference(an_), ('patio',), 'concreto')
D['let'] = [l for l in D['let'] if not (l[1] in ('Smart Fit', 'Dollarcity') and math.dist(l[3:5], (375, 3423)) < 6) and not (l[1] == 'El Parque' and l[0] == 't')]
ld = LineString(de); usados = []
for l in D['let']: # locales del primer piso: en el punto del frente mas cercano a su coordenada
    if math.dist(l[3:5], (393, 3432)) > 35: continue # los demas Subway de la ciudad no se tocan
    n = next((n for n in D['neg'] if n[0] == l[1] and n[0] in ('Army Barbers', 'La Panera', 'Subway') and math.dist(n[2:4], (393, 3450)) < 20), None)
    if not n: continue
    q = ld.project(Point(n[2:4]))
    while any(abs(q - u) < 6 for u in usados): q += .5
    usados.append(q); a, b = ld.interpolate(q - .4), ld.interpolate(q + .4); d = a.distance(b); nx, ny = (b.y - a.y) / d, -(b.x - a.x) / d; p = ld.interpolate(q); l[3:9] = [round(p.x + nx * .14, 2), round(p.y + ny * .14, 2), round(nx, 3), round(ny, 3), 500, 0]
for d in (9, 18, 27, 38, 45): # arboles del anden, como en la foto
    p = lf.interpolate(d); q = lf.interpolate(d + .5); n = math.dist(p.coords[0], q.coords[0]); nx, ny = (q.y - p.y) / n, -(q.x - p.x) / n
    for f in (9.5, 8.5, 7.5, 6.5):
        t = Point(p.x + nx * f, p.y + ny * f)
        if via.distance(t) > .5:
            if all(math.dist(a[:2], t.coords[0]) > 3 for a in D['arb']): D['arb'].append([round(t.x, 1), round(t.y, 1), 'b', 1])
            break
for x, y, tipo, lad, col, alto, nom in [(395, 3430, 'smart', False, '#e9e8e4', 13, 'Smart Fit y Dollarcity'), (*P(8, -1), 'porteria', True, '#9a6450', 2.75, 'Portería de El Parque')] + [(*Polygon(D and mt(D['ed'][i][0][0])).representative_point().coords[0], 'parque', True, '#9a6450', 10.6, 'El Parque, bloque') for i in bl]:
    F = [f for f in F if not (f['tipo'] == tipo and math.dist(f['p'], (x, y)) < 1)]; F.append(dict(nombre=nom, p=[round(x, 1), round(y, 1)], tipo=tipo, lad=lad, color=col, alto=alto, foto=[dict(archivo='Foto de referencia aportada por el autor', autor='', licencia='solo referencia visual', fecha='2019' if tipo != 'smart' else '2025')]))
r2 = lambda l: [[round(v, 2) for v in p] for p in l]
W = lambda n, o: (R / n).write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
W('mundo.json', D); W('extras.json', X); (R / 'fachadas.json').write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding='utf8'); W('sitios.json', dict(smart=dict(id=s, frente=r2(fr), dentro=r2(de)), parque=dict(id=port, o=O, u=U, v=V, bloques=bl)))
print('porteria', port, 'smart', s, len(fr), len(de), [round(v, 1) for v in de[0] + de[-1]], 'bloques', list(bl)); print([l for l in D['let'] if l[1] in ('Army Barbers', 'La Panera', 'Subway')]); print(D['arb'][-5:])
