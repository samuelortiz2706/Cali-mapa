"""Cuadricula 0,0 (Calle 16 a la Cañada, Carrera 65 a Carrera 68): unidades residenciales, canchas y cerramientos.
El estilo de cada sitio se describio mirando las vistas de calle mas recientes (julio de 2019 a octubre de 2026 segun la calle); aqui solo hay descripciones y medidas a ojo, ninguna imagen.
Va al final, despues de 16_sitios.py y 15_antejardines.py. Escribe cuadras.json y ajusta mundo.json, extras.json y fachadas.json. Los cerramientos se apoyan en el borde real del anden."""
import json, math
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep
R = Path(__file__).resolve().parent.parent / 'juego/src/datos'; L = lambda n: json.load(open(R / n, encoding='utf8'))
D, X, F = L('mundo.json'), L('extras.json'), L('fachadas.json'); X0, Y0, X1, Y1 = 300, 3220, 700, 3620
mt = lambda r: [(a / 100, b / 100) for a, b in zip(r[::2], r[1::2])]; cm = lambda p: [round(v * 100) for q in p for v in q[:2]]; dentro = lambda x, y: X0 <= x <= X1 and Y0 <= y <= Y1
vis = lambda: {i for c in D['ch'].values() for i in c['e']}
def cen(i): r = mt(D['ed'][i][0][0]); return sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
CE = {i: cen(i) for i in vis()}; CE = {i: c for i, c in CE.items() if X0 - 70 < c[0] < X1 + 60 and Y0 - 40 < c[1] < Y1 + 40}
CO = json.load(open(R / 'cuadras.json', encoding='utf8')).get('0,0', {}).get('centros', {}) if (R / 'cuadras.json').exists() else {} # centros de antes de simplificar: permite repetir el paso
for k, c in CO.items():
    if int(k) in CE and math.dist(CE[int(k)], c) < 8: CE[int(k)] = tuple(c)
def ed(x, y): i = min(CE, key=lambda k: math.dist(CE[k], (x, y))); assert math.dist(CE[i], (x, y)) < 1.5, (x, y, CE[i]); return i
def nuevo(p, h, uso='residencial'):
    c = Polygon(p).centroid
    for i, q in CE.items():
        if math.dist(q, (c.x, c.y)) < 1: return i
    D['ed'].append([[cm(p)], h * 10, uso, 0, 0, 20]); i = len(D['ed']) - 1; D['ch'][f"{int(c.x // D['t'])},{int(c.y // D['t'])}"]['e'].append(i); CE[i] = (c.x, c.y); return i
rect = lambda x0, y0, x1, y1, g=0: [(x0 + (x1 - x0) * a + g * (y1 - y0) * b, y0 + (y1 - y0) * b - g * (x1 - x0) * a) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
# ---------- Volumenes que las vistas muestran y los datos abiertos no traen: ubicados cruzando dos vistas
tB, tC = nuevo(rect(498.5, 3408, 512.5, 3421.5, .1), 24.3), nuevo(rect(478, 3409, 494, 3422, .1), 24.3); club = nuevo(rect(512, 3311, 532, 3321.5, .06), 7.3)
# ---------- Casetas de menos de 3 m sobre el anden de la Carrera 66: en la calle ahi solo esta la reja
fuera = {ed(*p) for p in ((417, 3493), (445, 3489), (474, 3485), (480, 3484), (495, 3482)) if any(math.dist(c, p) < 1.5 for c in CE.values())}
for c in D['ch'].values(): c['e'] = [i for i in c['e'] if i not in fuera]
for i in fuera: CE.pop(i)
LA, CR, BL = 'L#a8745c', '#e2d9c4', '#e8e6df'
AST = dict(t='balcon', n=5, muro=LA, faja='#e3dfd4', culata=LA, nudo='#d9d3c4', nombre='Portón de Asturias'); MAL = dict(AST, faja='#ddd3bd', nudo='#c99a4e', nombre='Prados de Mallorca'); ZAR = dict(AST, culata='#dcdad2', faja='#e6e4dc', pared='#dcdad2', nudo='#dcdad2', nombre='Prados de Zaragoza')
TOR = dict(t='balcon', n=9, muro='L#9c6a55', faja='#cfc6b2', culata='L#9c6a55', nudo='L#8b5d4b', ranura=1, nombre='Torres de ladrillo de la Calle 18')
TMO = dict(t='bloque', n=4, muro='#d9d1ba', franja='#a9bcb0', modo='tira', nombre='Torremolinos'); CAN = dict(t='bloque', n=4, muro='#ddd3bd', franja='#93504a', modo='volumen', nombre='Cañaverales'); PAR = dict(t='bloque', n=4, muro='L#93604e', franja='L#93604e', modo='volumen', reja=1, nombre='Bloque de ladrillo')
AZU = dict(t='casa', n=2, muro=BL, banda='#6580a4', zocalo='#b98a72', teja=1, reja=1, nombre='Casas de franja azul'); BLC = dict(t='casa', n=2, muro=BL, banda='', zocalo='#9b7a60', teja=1, reja=1, nombre='Casas blancas de la Carrera 68')
BOS = dict(t='casa', n=2, muro='L#96624e', banda='', zocalo='', alt='#cdbd98', nombre='Bosques de la Hacienda'); MOD = dict(t='casa', n=2, muro='#dfdeda', banda='', zocalo='#8d8c88', nombre='Salón comunal')
E = {}
def pon(st, h, *pp):
    for p in pp: E[p if isinstance(p, int) else ed(*p)] = dict(st, alto=h)
pon(AST, 13.4, (420, 3299), (426, 3309), (428, 3293), (429, 3319)); pon(dict(ZAR, nombre='Conjunto de la Calle 16'), 13.4, (431, 3387)); pon(MAL, 13.5, (497, 3279), (510, 3285)); pon(ZAR, 13.4, (480, 3386), (477, 3374), (502, 3377))
pon(TOR, 24.3, (528, 3430), tB, tC); pon(dict(AST, n=9, nombre='Senderos del Limonar'), 24.5, (655, 3225)); pon(dict(AST, n=8, muro='#c3ae8e', culata='#c3ae8e', faja='#e0d8c6', nudo='L#a06a55', nombre='Edificio de la Carrera 66'), 21.5, (681, 3352))
pon(dict(TMO, n=5), 14, (391, 3588)); pon(TMO, 10.6, (532, 3555), (522, 3618), (520, 3609), (433, 3567), (434, 3576), (490, 3566), (487, 3558)); pon(CAN, 10.6, (583, 3582), (605, 3585), (581, 3541), (616, 3546), (662, 3541), (674, 3582)); pon(PAR, 10.6, (651, 3414), (653, 3404))
pon(AZU, 5.7, (554, 3304), (556, 3344), (566, 3345), (580, 3320), (581, 3311), (579, 3276), (594, 3277), (589, 3301), (598, 3319), (598, 3339), (607, 3266), (552, 3272)); pon(BLC, 5.8, (629, 3293), (650, 3302), (650, 3289), (669, 3292), (674, 3270), (680, 3292), (693, 3290), (687, 3307), (678, 3330), (661, 3335))
pon(BOS, 6.2, *[p for p in ((413, 3501), (445, 3498), (476, 3489), (521, 3487), (539, 3486), (538, 3498), (523, 3502), (498, 3506), (491, 3516), (520, 3531), (538, 3528), (539, 3516), (448, 3513), (442, 3527), (475, 3538), (465, 3524), (414, 3547), (425, 3517))]); pon(MOD, 6.8, (393, 3315), (376, 3307))
pon(dict(AST, muro='L#b5826a', culata='L#b5826a', faja='#ddd2c0', nudo='#cbb9a2', nombre='La Hacienda, frente a la Calle 16'), 14, 6618, 6619, 6620, 6621); pon(CAN, 10.6, 8452, 8453, 8454, 8455, 8456); pon(dict(MOD, muro='L#a8745c', zocalo='', nombre='Acceso de las torres de ladrillo'), 7, 6933)
E[club] = dict(t='club', n=2, alto=7.3, muro='#b09a78', nombre='Salón comunal de Prados de Mallorca'); pon(dict(t='galpon', n=1, muro='L#a8745c', nombre='Zathura Fútbol 5'), 3.7, (581, 3515)); pon(dict(t='caseta', n=1, muro=BL, base='#86443f', cinta='#86443f', nombre='Portería de Cañaverales'), 3.2, (569, 3602)); pon(dict(t='caseta', n=1, muro=LA, base=LA, cinta='#d9d5ca', nombre='Portería de Prados de Zaragoza'), 3.1, (531, 3351)); pon(dict(t='caseta', n=1, muro=LA, base=LA, cinta=LA, ciego=1, nombre='Muro de Prados de Zaragoza'), 3, (529, 3328))
CEN = {str(i): [round(v, 2) for v in CE[i]] for i in E}
# ---------- Lados de cada edificio: 1 fachada, 2 culata, 0 pegado a otro
PO = {i: Polygon(mt(D['ed'][i][0][0])).buffer(0) for i in CE}
for i, s in E.items():
    p = PO[i].simplify(.35); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area); a = list(p.exterior.coords)[:-1]; a = a if p.exterior.is_ccw else a[::-1]; n = len(a); lg = [math.dist(a[k], a[(k + 1) % n]) for k in range(n)]; mx = max(lg); s['l'] = []
    D['ed'][i][0] = [cm(a)]
    for k in range(n):
        (x0, y0), (x1, y1) = a[k], a[(k + 1) % n]; l = lg[k]; nx, ny = (y1 - y0) / l, (x0 - x1) / l
        libre = l > 2 and all(not any(q.contains(Point(x0 + (x1 - x0) * u + nx * f, y0 + (y1 - y0) * u + ny * f)) for j, q in PO.items() if j != i) and not p.contains(Point(x0 + (x1 - x0) * u + nx * f, y0 + (y1 - y0) * u + ny * f)) for u in (.15, .5, .85) for f in (.4, 1.7))
        s['l'].append(0 if not libre else (1 if l >= (4.5 if s['t'] in ('casa', 'club') else 9) and (l > mx * .45 or s['t'] == 'casa') else 2))
# ---------- Cerramientos: se recorre una guia por la calzada y se marcha de lado hasta salir del anden
calle = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for k, c in D['ch'].items() if abs(int(k.split(',')[0]) - 2) < 3 and abs(int(k.split(',')[1]) - 17) < 3 for n in ('asfalto', 'concreto', 'anden', 'separador') for r in c['s'].get(n) or []]).buffer(.05); PC = prep(calle); solido = unary_union([q.buffer(.25) for q in PO.values()])
def borde(guia, lado, off=.45, tope=16, quita=()):
    g = LineString(guia); n = int(g.length // 1.5); P = []
    for k in range(n + 1):
        s = g.length * k / n; p, a, b = g.interpolate(s), g.interpolate(max(0, s - 1)), g.interpolate(min(g.length, s + 1)); d = a.distance(b); nx, ny = -(b.y - a.y) / d * lado, (b.x - a.x) / d * lado; t = 0
        while t < tope and PC.contains(Point(p.x + nx * t, p.y + ny * t)): t += .1
        P.append(None if t >= tope else (p.x + nx * (t + off), p.y + ny * (t + off), t))
    for k, p in enumerate(P): # un andén que se ensancha en una boca de calle no arrastra la cerca
        v = sorted(q[2] for q in P[max(0, k - 5):k + 6] if q)
        if p and abs(p[2] - v[len(v) // 2]) > .9: P[k] = None
    T, a = [], []
    for p in P + [None]:
        if p: a.append(p[:2])
        else: T += [a] if len(a) > 2 else []; a = []
    q = unary_union([LineString(t).simplify(.12) for t in T]).difference(solido)
    for z in quita: q = q.difference(z)
    r = [list(z.coords) for z in getattr(q, 'geoms', [q]) if z.length > 1.5]; return [z if lado > 0 else z[::-1] for z in r]
Q = []
def cerca(t, h, guia, lado, **k):
    ex = {z: k.pop(z) for z in ('c', 'pico') if z in k}
    for l in borde(guia, lado, **k): Q.append(dict(t=t, h=h, p=[round(v, 2) for q in l for v in q], **ex))
C18 = [(539, 3262), (541, 3304), (543, 3334), (545, 3356), (547, 3386), (548, 3398), (551, 3443), (551, 3453)]; C18n = [(549, 3472), (554, 3530), (555, 3532), (562, 3613), (562, 3621)]; C16 = [(355, 3285), (355, 3303), (359, 3408)]; C16n = [(370, 3563), (374.5, 3621)]
C16o = [(330, 3306), (336, 3380), (339, 3440), (341, 3470)]; K68 = [(383, 3280), (399, 3278), (539, 3261)]; K68e = [(539, 3261), (614, 3253), (631, 3251), (663, 3248), (689, 3245)]; K66n = [(421, 3483), (516, 3471), (549, 3467)]; K66s = [(404, 3471), (551, 3453), (595, 3447), (663, 3438), (695, 3427)]
cerca('seto', 2, C16, -1, pico=1, quita=[box(340, 3280, 372, 3306)]); cerca('seto', 2, [(374, 3283), (383, 3280), (396, 3278.4)], 1, pico=1); cerca('seto', 1.9, K68, 1, pico=1, quita=[box(380, 3270, 405, 3300)])
cerca('seto', 1.8, C18, 1, pico=1, quita=[box(530, 3299, 545, 3311.6), box(530, 3326.5, 545, 3357.5), box(530, 3392, 545, 3450)]); cerca('flores', 1.9, C18, 1, off=.5, quita=[box(520, 3200, 560, 3362), box(520, 3391, 560, 3460)]); cerca('seto', 2.4, C18, 1, off=1.4, quita=[box(520, 3200, 560, 3424)])
cerca('negra', 2.3, K66n, 1, quita=[box(548, 3460, 556, 3480)]); cerca('negra', 2.3, C18n, 1, off=1.6, quita=[box(535, 3503.8, 560, 3513.4), box(535, 3533, 560, 3630)]); cerca('celosia', 1.75, C18n, 1, quita=[box(535, 3460, 560, 3535.5)]); cerca('celosia', 1.75, C16n, -1)
cerca('mallaseto', 1.9, C18n, -1, quita=[box(550, 3460, 575, 3534), box(550, 3596.5, 580, 3630)]); cerca('azul', 2.3, C18, -1, off=.7, quita=[box(540, 3376, 570, 3460)]); cerca('azul', 2.3, K68e, 1, quita=[box(567, 3240, 604, 3290), box(611, 3240, 750, 3290)]); cerca('blanca', 1.9, K68e, 1, quita=[box(530, 3240, 622, 3290), box(664.5, 3240, 760, 3290)])
cerca('zinc', 2.5, K68e, -1, quita=[box(530, 3230, 548, 3260), box(632, 3220, 760, 3260)]); cerca('ladrilloseto', 1.9, K66s, -1, quita=[box(400, 3400, 557, 3470)]); cerca('seto', 1.6, K66s, -1, quita=[box(400, 3400, 500, 3470), box(543, 3400, 760, 3470)]); cerca('seto', 1.2, K68e, -1, off=.4, quita=[box(530, 3220, 634, 3260), box(662, 3220, 760, 3260)])
cerca('cafe', 2.4, C16o, 1, quita=[box(300, 3383, 345, 3480)]); cerca('seto', 2, C16o, 1, pico=1, quita=[box(300, 3290, 345, 3392), box(300, 3452, 345, 3480)])
cad = [[(p[k], p[k + 1]) for k in range(0, len(p), 2)] for p in (v[3] for v in D['via'] if v[1].endswith('_link'))]; cur = next((c for c in cad if math.dist(c[0], (421, 3482.8)) < 1 or math.dist(c[-1], (421, 3482.8)) < 1), None); cur = cur[::-1] if cur and math.dist(cur[-1], (421, 3482.8)) < 1 else cur
while cur and len(cur) < 40 and sum(math.dist(a, b) for a, b in zip(cur, cur[1:])) < 60 and (z := next((c for c in cad if c is not cur and (math.dist(c[0], cur[-1]) < .5 or math.dist(c[-1], cur[-1]) < .5) and math.dist(c[0], cur[-2]) > .5 and math.dist(c[-1], cur[-2]) > .5), None)): cur = cur + (z if math.dist(z[0], cur[-1]) < .5 else z[::-1])[1:]
if cur: cerca('bajita', .9, [p for p in cur[::-1] if p[0] < 415], 1)
Q.append(dict(t='calado', h=1.7, p=[432, 3448.6, 465, 3444.5][2:] + [432, 3448.6]))
Q += [dict(t='seto', h=1.9, pico=1, p=p) for p in ([536.1, 3298.8, 532.3, 3300.9], [533, 3310.8, 536.8, 3311.9])]
W, S, N_ = 565.2, 3472.6, 3509.2; Q += [dict(t='cancha', h=1.9, p=[W + 2.6, N_, W, S]), dict(t='cancha', h=1.9, p=[W, S, 611, 3469.9])]
# ---------- Porterias, letreros, cancha y separador
G = [dict(t='horizontal', p=[532.4, 3308.3, 532, 3301.4], h=2.6), dict(t='vertical', p=[531.6, 3339.6, 531.2, 3332.4], h=2.2, c='#c9c9c4'), dict(t='vertical', p=[542.6, 3512.6, 542, 3505.2], h=2.4), dict(t='vertical', p=[571.2, 3609.5, 571.8, 3617], h=2.3)]
TX = [dict(s='Prados de Mallorca', p=[532.9, 3310.6, 532.75, 3308.6], h=[1.3, 2.5], f='#3f6d4a', c='#f4efdd'), dict(s='Prados de Zaragoza', p=[532.35, 3330, 532.1, 3326.6], h=[1.2, 2.5], f='#42566b', c='#f1efe6'), dict(s='BOSQUES DE LA HACIENDA', p=[543.3, 3512.9, 542.6, 3505], h=[3.15, 3.85], f='', c='#2a2a28'), dict(s='CAÑAVERALES', p=[572.4, 3617.3, 572.9, 3622.5], h=[1.9, 2.4], f='#86443f', c='#f1ece0')]
LE = {'Zathura Futbol 5', 'Cañaverales', 'Plano Base Arquitectos', 'Porton De Asturias', 'Prados de Mallorca', 'Prados de Zaragoza', 'Senderos del Limonar', 'Bosques De La Hacienda'}; D['let'] = [l for l in D['let'] if not (l[1] in LE and dentro(l[3], l[4]))]
X['por'] = [p for p in X['por'] if not any(math.dist(p[:2], q) < 1.5 for q in ((531.02, 3304.99), (531.25, 3335.83), (570.88, 3613.25)))]
cancha = [(568.2, 3475.2), (610, 3472.7), (611.8, 3503.5), (570, 3506)]; X['can'] = [c for c in X['can'] if math.dist((c[1][0][0] / 100, c[1][0][1] / 100), cancha[0]) > 1] + [['soccer', [cm(cancha)]]]
bu = lambda pts, w: LineString(pts).buffer(w, cap_style=2); sep = Polygon([(425, 3482.5), (516, 3471), (546, 3467.4), (546, 3453.6), (425, 3468.4)]).difference(bu(K66n, 7.05)).difference(bu(K66s, 5.4)); sep = max(getattr(sep, 'geoms', [sep]), key=lambda p: p.area); anchos = sep.area / 118
def piso(zona, quita, pon_):
    for k, c in D['ch'].items():
        i, j = map(int, k.split(',')); T = D['t']; z = zona.intersection(box(i * T, j * T, i * T + T, j * T + T))
        if z.is_empty: continue
        for n in (*quita, pon_):
            if n == pon_ and n not in c['s']: c['s'][n] = []
            if not c['s'].get(n) and n != pon_: continue
            g = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for r in c['s'][n]]); g = g.union(z) if n == pon_ else g.difference(z); c['s'][n] = [[cm(p.exterior.coords[:-1])] + [cm(h.coords[:-1]) for h in p.interiors] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .05]
if anchos > 1: piso(sep, ('asfalto',), 'separador')
def arbol(x, y, t):
    if all(math.dist(a[:2], (x, y)) > 3 for a in D['arb']) and not solido.contains(Point(x, y)): D['arb'].append([round(x, 1), round(y, 1), t, 1])
eje = LineString([(428, 3474.9), (516, 3464.1), (544, 3460.7)])
for k in range(9): p = eje.interpolate(6 + k * 13); arbol(p.x, p.y, 'm') if anchos > 1 and sep.contains(p) else None
for t, h, guia, lado, paso, off, q in (('a', 0, C18n, -1, 9, -.6, [box(550, 3460, 575, 3534), box(550, 3603, 580, 3630)]), ('b', 0, C18n, 1, 11, -.6, [box(535, 3500, 560, 3516)]), ('a', 0, C16, -1, 14, -.7, []), ('a', 0, K66s, -1, 12, -.7, [box(400, 3400, 420, 3480)]), ('a', 0, K66n, 1, 15, -.7, []), ('b', 0, K68, 1, 14, -.7, [box(380, 3270, 440, 3300)]), ('a', 0, C16n, -1, 10, -.6, [])):
    for l in borde(guia, lado, off=off, quita=q):
        g = LineString(l)
        for k in range(int(g.length // paso)): p = g.interpolate(paso * (k + .5)); arbol(p.x, p.y, t)
AU = [['PICANTO', 412 + 2.6 * k, 0, k] for k in ()]
for x, y, n in [(E[i]['nombre'] and CE[i][0], CE[i][1], i) for i in E]:
    p = PO[n].representative_point(); s = E[n]; F = [f for f in F if not (f['tipo'] in ('cuadra',) and PO[n].contains(Point(f['p'])))]; F.append(dict(nombre=s['nombre'], p=[round(p.x, 1), round(p.y, 1)], tipo='cuadra', lad=False, color=s['muro'].lstrip('L'), alto=s['alto'], foto=[dict(archivo='Estilo descrito a ojo desde la calle', autor='', licencia='solo referencia visual', fecha='2019-2026')]))
for g in G + TX: g['p'] = g['p'][2:] + g['p'][:2]
w = lambda n, o: (R / n).write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
f = R / 'cuadras.json'; K = json.load(open(f, encoding='utf8')) if f.exists() else {}; K['0,0'] = dict(ed={str(i): {k: v for k, v in s.items() if k not in ('nombre', 'alto')} for i, s in E.items()}, cercas=Q, portones=G, textos=TX, centros=CEN); w('cuadras.json', K); w('mundo.json', D); w('extras.json', X); (R / 'fachadas.json').write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding='utf8')
from collections import Counter
m = Counter()
for q in Q: m[q['t']] += round(LineString(list(zip(q['p'][::2], q['p'][1::2]))).length)
print(len(E), 'edificios', Counter(s['t'] for s in E.values()), 'cercas m', dict(m), 'separador ancho', round(anchos, 2), 'nuevos', tB, tC, club, 'arboles', len(D['arb']), 'curva', bool(cur))
