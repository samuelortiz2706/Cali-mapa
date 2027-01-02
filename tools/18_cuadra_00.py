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
    if int(k) in CE and math.dist(CE[int(k)], c) < (12 if k == '6944' else 8): CE[int(k)] = tuple(c)
def ed(x, y): i = min(CE, key=lambda k: math.dist(CE[k], (x, y))); assert math.dist(CE[i], (x, y)) < 1.5, (x, y, CE[i]); return i
def nuevo(p, h, uso='residencial'):
    c = Polygon(p).centroid
    for i, q in CE.items():
        if math.dist(q, (c.x, c.y)) < 1: return i
    D['ed'].append([[cm(p)], h * 10, uso, 0, 0, 20]); i = len(D['ed']) - 1; D['ch'][f"{int(c.x // D['t'])},{int(c.y // D['t'])}"]['e'].append(i); CE[i] = (c.x, c.y); return i
rect = lambda x0, y0, x1, y1, g=0: [(x0 + (x1 - x0) * a + g * (y1 - y0) * b, y0 + (y1 - y0) * b - g * (x1 - x0) * a) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
# ---------- Volumenes que las vistas muestran y los datos abiertos no traen: ubicados cruzando dos vistas
aer = lambda cx, cy: (lambda *q: [(round(cx + (u - 640) / 3.36, 2), round(cy - (v - 360) / 3.36, 2)) for u, v in zip(q[::2], q[1::2])]) # encuadres a escala 3,36 px/m con los que se comparo la planta
A1, A3, A5, A6 = aer(400, 3310), aer(420, 3570), aer(620, 3450), aer(630, 3290)
tB, tC = nuevo(rect(503.5, 3405.6, 520, 3418, .1), 24.3), nuevo(rect(478.5, 3409, 499.5, 3424, .1), 24.3); club = nuevo(rect(514, 3312, 534, 3321.5, .05), 7.3)
hil16 = nuevo(A1(545, 248, 788, 278, 790, 211, 553, 183), 13.4); ala = nuevo(A1(862, 381, 905, 386, 912, 277, 872, 272), 13.5) # hilera de bloques sobre la Calle 16 y ala occidental de Mallorca
pvT, pvP = nuevo(A5(513, 664, 576, 668, 576, 606, 515, 603), 17.4), nuevo([(570.3, 3363.8), (581, 3362.6), (582, 3376.4), (571.3, 3377.4)], 4.8) # Portales del Viento: torre y porteria
canP = nuevo([(565.6, 3599.5), (572.8, 3599.2), (573.4, 3609.3), (566.3, 3609.7)], 3.2)
# ---------- Casetas de menos de 3 m sobre el anden de la Carrera 66: en la calle ahi solo esta la reja
fuera = {ed(*p) for p in ((417, 3493), (445, 3489), (474, 3485), (480, 3484), (495, 3482)) if any(math.dist(c, p) < 1.5 for c in CE.values())} | {i for i in (6860, 6919, 6866, 7003, 6996, 7008, 7019) if i in CE} # y cobertizos, una piscina y una caseta que los datos traian como edificios
for c in D['ch'].values(): c['e'] = [i for i in c['e'] if i not in fuera]
for i in fuera: CE.pop(i); D['ed'][i][0] = [[0, 0, 100, 0, 100, 100]] # sin planta: ningun estilo cae en ellos
LA, CR, BL = 'L#b57a5e', '#e2d9c4', '#e8e6df'
AST = dict(t='balcon', n=5, muro=LA, faja='#e3dfd4', culata=LA, nudo='#d9d3c4', tejado='#a5705a', nombre='Portón de Asturias'); MAL = dict(AST, faja='#ddd3bd', nudo='#c99a4e', nombre='Prados de Mallorca'); ZAR = dict(AST, culata='#dcdad2', faja='#e6e4dc', pared='#dcdad2', nudo='#dcdad2', nombre='Prados de Zaragoza')
TOR = dict(t='balcon', n=9, muro='L#9c6a55', faja='#cfc6b2', culata='L#9c6a55', nudo='L#8b5d4b', ranura=1, nombre='El Parque II')
TMO = dict(t='bloque', n=4, muro='#d9d1ba', franja='#a9bcb0', modo='tira', nombre='Torremolinos'); CAN = dict(t='bloque', n=4, muro='#ddd3bd', franja='#93504a', modo='volumen', nombre='Cañaverales'); PAR = dict(t='bloque', n=4, muro='L#93604e', franja='L#93604e', modo='volumen', reja=1, nombre='Bloque de ladrillo')
AZU = dict(t='casa', n=2, muro=BL, banda='#6580a4', zocalo='#b98a72', teja=1, reja=1, nombre='Casas de franja azul'); BLC = dict(t='casa', n=2, muro=BL, banda='', zocalo='#9b7a60', teja=1, reja=1, nombre='Casas blancas de la Carrera 68')
BOS = dict(t='casa', n=2, muro='L#96624e', banda='', zocalo='', alt='#cdbd98', nombre='Bosques de la Hacienda'); MOD = dict(t='casa', n=2, muro='#dfdeda', banda='', zocalo='#8d8c88', nombre='Salón comunal')
E = {}
def pon(st, h, *pp):
    for p in pp: E[p if isinstance(p, int) else ed(*p)] = dict(st, alto=h)
pon(AST, 13.4, (420, 3299), (426, 3309), (428, 3293), hil16); pon(dict(ZAR, nombre='Conjunto de la Calle 16'), 13.4, (431, 3387)); pon(MAL, 13.5, (497, 3279), (510, 3285), ala); pon(ZAR, 13.4, (480, 3386), (477, 3374), (502, 3377))
pon(TOR, 24.3, (528, 3430), tB, tC); pon(dict(AST, n=9, tejado='', nombre='Senderos del Limonar'), 24.5, (655, 3225)); PV = dict(AST, n=6, tejado='', muro='#dcd9d0', faja='#e8e6df', culata='#e4e2da', nudo='#c9a676', panel='#cbab7c', nombre='Portales del Viento'); pon(PV, 17.4, pvT); pon(dict(PV, n=7), 21.5, (681, 3352))
pon(dict(TMO, n=5), 14, (391, 3588)); pon(TMO, 10.6, (532, 3555), (522, 3618), (520, 3609), (433, 3567), (434, 3576), (490, 3566), (487, 3558)); pon(CAN, 10.6, (583, 3582), (605, 3585), (581, 3541), (616, 3546), (662, 3541), (674, 3582)); pon(PAR, 10.6, (651, 3414), (653, 3404))
pon(AZU, 5.7, (554, 3304), (566, 3345), (580, 3320), (581, 3311), (579, 3276), (594, 3277), (589, 3301), (598, 3319), (598, 3339), (552, 3272)); pon(BLC, 5.8, (629, 3293), (650, 3302), (650, 3289), (669, 3292), (674, 3270), (680, 3292), (693, 3290), (687, 3307), (678, 3330), (661, 3335))
pon(BOS, 6.2, *[p for p in ((413, 3501), (445, 3498), (476, 3489), (521, 3487), (539, 3486), (538, 3498), (523, 3502), (498, 3506), (491, 3516), (520, 3531), (538, 3528), (539, 3516), (448, 3513), (442, 3527), (475, 3538), (465, 3524), (414, 3547), (425, 3517))]); pon(MOD, 6.8, (393, 3315), (376, 3307))
pon(dict(AST, muro='L#b5826a', culata='L#b5826a', faja='#ddd2c0', nudo='#cbb9a2', nombre='La Hacienda, frente a la Calle 16'), 14, 6618, 6619, 6620, 6621); pon(CAN, 10.6, 8452, 8453, 8454, 8455, 8456); pon(dict(MOD, muro='L#a8745c', zocalo='', nombre='Acceso de El Parque II'), 7, 6933)
E[club] = dict(t='club', n=2, alto=7.3, muro='#b09a78', nombre='Salón comunal de Prados de Mallorca'); pon(dict(t='galpon', n=1, muro='L#a8745c', nombre='Zathura Fútbol 5'), 3.7, (581, 3515)); pon(dict(t='caseta', n=1, muro=BL, base='#86443f', cinta='#86443f', nombre='Portería de Cañaverales'), 3.2, canP); pon(dict(t='caseta', n=1, muro='#e9e7e0', base='#e9e7e0', cinta='#e4e2da', garaje=1, nombre='Portería de Portales del Viento'), 4.8, pvP); pon(dict(t='caseta', n=1, muro='L#a5624c', base='L#a5624c', cinta='L#a5624c', faldon=1.25, nombre='Portería de El Parque II'), 3.7, (535, 3395)); pon(dict(t='caseta', n=1, muro=BL, base='#6580a4', cinta=BL, tejado='#a5705a', nombre='Portería de las casas de franja azul'), 3, (607, 3266)); pon(dict(t='caseta', n=1, muro=LA, base=LA, cinta='#d9d5ca', nombre='Portería de Prados de Zaragoza'), 3.1, (531, 3351)); pon(dict(t='caseta', n=1, muro=LA, base=LA, cinta=LA, ciego=1, nombre='Muro de Prados de Zaragoza'), 3, (529, 3328))
# Los datos ponen la porteria de El Parque II sobre el callejon peatonal; en la calle esta al norte de la entrada de carros
pII = ed(535, 3395); D['ed'][pII][0] = [cm(rect(527.5, 3402, 533.5, 3406, .1))]
for k, c in D['ch'].items(): c['e'] = [i for i in c['e'] if i != pII] + ([pII] if k == '2,17' else [])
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
q = D['ed'][pvT][0][0]; q = mt(q); E[pvT]['l'] = [2 if abs(q[k][0] - q[(k + 1) % len(q)][0]) < abs(q[k][1] - q[(k + 1) % len(q)][1]) else 1 for k in range(len(q))] # culatas a oriente y occidente
# ---------- Cerramientos: se recorre una guia por la calzada y se marcha de lado hasta salir del anden
calle = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for k, c in D['ch'].items() if abs(int(k.split(',')[0]) - 2) < 3 and abs(int(k.split(',')[1]) - 17) < 3 for n in ('asfalto', 'concreto', 'anden', 'separador') for r in c['s'].get(n) or []]).buffer(.05); PC = prep(calle); solido = unary_union([q.buffer(.25) for q in PO.values()])
def borde(guia, lado, off=.45, tope=16, quita=(), solo=None):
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
    if solo: q = q.intersection(solo)
    r = [list(z.coords) for z in getattr(q, 'geoms', [q]) if z.length > 1.5]; return [z if lado > 0 else z[::-1] for z in r]
Q = []
def cerca(t, h, guia, lado, **k):
    ex = {z: k.pop(z) for z in ('c', 'pico') if z in k}
    for l in borde(guia, lado, **k): Q.append(dict(t=t, h=h, p=[round(v, 2) for q in l for v in q], **ex))
C18 = [(539, 3262), (541, 3304), (543, 3334), (545, 3356), (547, 3386), (548, 3398), (551, 3443), (551, 3453)]; C18n = [(549, 3472), (554, 3530), (555, 3532), (562, 3613), (562, 3621)]; C16 = [(355, 3285), (355, 3303), (359, 3408)]; C16n = [(370, 3563), (374.5, 3621)]
C16o = [(330, 3306), (336, 3380), (339, 3440), (341, 3470)]; K68 = [(383, 3280), (399, 3278), (539, 3261)]; K68e = [(539, 3261), (614, 3253), (631, 3251), (663, 3248), (689, 3245)]; K66n = [(421, 3483), (516, 3471), (549, 3467)]; K66s = [(404, 3471), (551, 3453), (595, 3447), (663, 3438), (695, 3427)]
cerca('seto', 2, C16, -1, pico=1, quita=[box(340, 3280, 372, 3306)]); cerca('seto', 2, [(374, 3283), (383, 3280), (396, 3278.4)], 1, pico=1); cerca('seto', 1.9, K68, 1, pico=1, quita=[box(380, 3260, 447, 3300)]); cerca('seto', 2, K68, 1, pico=1, off=5.7, solo=box(404.5, 3260, 446, 3300)); cerca('reja', 2, K68, 1, off=3, solo=box(370, 3260, 394, 3300))
cerca('reja', 2.3, C18, 1, quita=[box(530, 3292.5, 545, 3323), box(530, 3326.8, 545, 3600)]); cerca('seto', 1.8, C18, 1, pico=1, solo=box(530, 3357.5, 545, 3388.7)); cerca('flores', 1.9, C18, 1, off=.5, quita=[box(520, 3200, 560, 3362), box(520, 3388.7, 560, 3460)]); cerca('seto', 2.4, C18, 1, off=1.4, quita=[box(520, 3200, 560, 3424)])
cerca('negra', 2.3, K66n, 1, quita=[box(548, 3460, 556, 3480)]); cerca('negra', 2.3, C18n, 1, off=1.6, quita=[box(535, 3503.8, 560, 3513.4), box(535, 3533, 560, 3630)]); cerca('celosia', 1.75, C18n, 1, quita=[box(535, 3460, 560, 3535.5)]); cerca('celosia', 1.75, C16n, -1)
cerca('mallaseto', 1.9, C18n, -1, quita=[box(550, 3460, 575, 3534), box(550, 3596.5, 580, 3630)]); cerca('azul', 2.3, C18, -1, off=.7, quita=[box(540, 3352.5, 570, 3460)]); cerca('azul', 2.3, K68e, 1, quita=[box(567, 3240, 602, 3290), box(607, 3240, 618.8, 3290), box(636, 3240, 750, 3290)]); cerca('blanca', 1.9, K68e, 1, quita=[box(530, 3240, 639.6, 3290), box(664.5, 3240, 760, 3290)])
cerca('zinc', 2.5, K68e, -1, quita=[box(530, 3230, 548, 3260), box(632, 3220, 760, 3260)]); cerca('ladrilloseto', 1.9, K66s, -1, quita=[box(400, 3400, 557, 3470)]); cerca('seto', 1.6, K66s, -1, quita=[box(400, 3400, 500, 3470), box(543, 3400, 760, 3470)]); cerca('seto', 1.2, K68e, -1, off=.4, quita=[box(530, 3220, 634, 3260), box(662, 3220, 760, 3260)])
cerca('cafe', 2.4, C16o, 1, quita=[box(300, 3383, 345, 3480)]); cerca('seto', 2, C16o, 1, pico=1, quita=[box(300, 3290, 345, 3392), box(300, 3452, 345, 3480)])
cad = [[(p[k], p[k + 1]) for k in range(0, len(p), 2)] for p in (v[3] for v in D['via'] if v[1].endswith('_link'))]; cur = next((c for c in cad if math.dist(c[0], (421, 3482.8)) < 1 or math.dist(c[-1], (421, 3482.8)) < 1), None); cur = cur[::-1] if cur and math.dist(cur[-1], (421, 3482.8)) < 1 else cur
while cur and len(cur) < 40 and sum(math.dist(a, b) for a, b in zip(cur, cur[1:])) < 60 and (z := next((c for c in cad if c is not cur and (math.dist(c[0], cur[-1]) < .5 or math.dist(c[-1], cur[-1]) < .5) and math.dist(c[0], cur[-2]) > .5 and math.dist(c[-1], cur[-2]) > .5), None)): cur = cur + (z if math.dist(z[0], cur[-1]) < .5 else z[::-1])[1:]
if cur: cerca('bajita', 1.2, [p for p in cur[::-1] if p[0] < 415], 1)
# ---------- El Parque II: parqueadero elevado (planta medida en la vista aerea: 45 x 39,5 m), rampa, escalera y callejon
PU, PN, PO_ = (.9946, -.104), (.104, .9946), (432.44, 3406.88); pk = lambda u, v: [round(PO_[0] + PU[0] * u + PN[0] * v, 2), round(PO_[1] + PU[1] * u + PN[1] * v, 2)]; HP = 1.65
Q += [dict(t='calado', h=3, p=p) for p in (pk(0, 0) + pk(45, 0), pk(45, 4.6) + pk(45, 36.1), pk(45, 37.9) + pk(45, 39.5) + pk(0, 39.5) + pk(0, 0))]
Q.append(dict(t='muroseto', h=1.3, p=[541.4, 3393.7, 434, 3404.7]))
CALLE = [(544.4, 3390.9), (463, 3399.3), (429, 3402.8), (423.4, 3405.6), (421, 3411.4), (424.8, 3441), (428.4, 3452), (430, 3460)] # callejon: de la Calle 18 al anden de la Carrera 66 frente a Smart Fit
Q += [dict(t='reja', h=2.3, p=p) for p in ([535.5, 3292.3, 530.6, 3292.6], [530.6, 3292.6, 531.2, 3301.2], [532.6, 3308.6, 533.6, 3311.8], [560.4, 3362.9, 561, 3380.2, 570.8, 3379.2], [560.4, 3362.9, 571, 3361.8, 630, 3352.6])]
Q += [dict(t='muro', h=2.3, p=[600, 3384.4, 567.2, 3388]), dict(t='muro', h=2.3, p=[640, 3379.7, 600, 3384.4]), dict(t='flores', h=1.9, p=[424, 3400.4, 541.5, 3388.45]), dict(t='seto', h=.7, p=[540.6, 3416, 539.8, 3405.4])]
W, S, N_ = 563.6, 3471.4, 3509.2; Q += [dict(t='cancha', h=1.9, p=[W + 2.6, N_, W, S]), dict(t='cancha', h=1.9, p=[W, S, 613.4, 3468.8])]
# ---------- Cierre completo de cada unidad. Frentes: segun Street View. Linderos que no se ven desde la calle: estimados (por la vista aerea) y marcados con est
def une(t, h, *q, **k): # recorta contra los edificios, que tambien hacen de cierre
    g = LineString(q).difference(macizo)
    for z in getattr(g, 'geoms', [g]):
        if z.length > .25: Q.append(dict(t=t, h=h, p=[round(v, 2) for a in z.coords for v in a], **k))
macizo = unary_union([q.buffer(-.15) for q in PO.values()])
# Porton de Asturias, Mallorca y Zaragoza
une('seto', 2, (363.9, 3306.2), (364.8, 3299.5), (368.6, 3293.4), (375.9, 3288.7), pico=1); une('seto', 2, (367.1, 3407.7), (424, 3400.4), pico=1, est=1)
une('barras', 2.2, (384.6, 3285), (383.9, 3287.9), (384.4, 3299), (385.4, 3304.2)); une('barras', 2.2, (393.7, 3299.3), (394.6, 3303.4)); une('barras', 2.2, (403.3, 3292.6), (404.5, 3288.4)); une('seto', 2, (446.1, 3283.4), (447.1, 3277.9), pico=1)
une('barras', 2.3, (531.2, 3301.2), (532, 3301.4)); une('barras', 2.9, (534.1, 3320.4), (533.4, 3326), (532.9, 3329.2)); une('barras', 2.3, (532.8, 3332.1), (531.2, 3332.4)); une('barras', 2.3, (531.6, 3339.6), (532.6, 3343.4)); une('barras', 2.3, (531.8, 3330.2), (532.8, 3330.1)); une('caqui', 1.9, (534.6, 3359.2), (539.7, 3358))
une('seto', 2.2, (459.3, 3276.6), (457.5, 3340), (456.6, 3396.9), pico=1, est=1); une('muro', 2.3, (457.5, 3340), (469, 3340.2), (482.5, 3338.4), (518.3, 3333.4), (525.3, 3330), est=1)
# El Parque II: fondo del parqueadero de visitantes, lindero con el callejon y tapia hasta el seto de la Carrera 66
une('barras', 2.3, (528.3, 3405.2), (520.2, 3408.4)); une('barras', 2.3, (520.5, 3416.6), (521.3, 3421.6)); une('barras', 2.4, (477.3, 3402.3), (477.3, 3400.25), (526.4, 3395.25)); une('tapia', 2.1, pk(45, 39.5), (497.5, 3448.6), (500.2, 3450.7)); une('seto', 2.4, (543.5, 3445), (543.6, 3443.6))
# El Parque
cerca('ladrilloseto', 1.9, C18, -1, solo=box(546, 3416, 562, 3444)); K66c = [(678.6, 3436.4), (691, 3429), (708.6, 3415.7), (716, 3406)]; cerca('reja', 2, K66c, -1, solo=box(693, 3390, 712, 3430)); une('muro', 2.3, (640, 3379.7), (686, 3374.3), est=1)
# Portales del Viento
une('reja', 2.3, (630, 3352.6), (633.8, 3352.1)); une('muro', 2.3, (640, 3379.7), (640.4, 3366), est=1)
# Casas de franja azul y casas blancas: en medio queda el corredor peatonal
une('azul', 2.3, (550.2, 3352.4), (570.6, 3350.9)); une('azul', 2.3, (567.1, 3263.6), (575.4, 3262.7), (575.9, 3270.6), (604, 3268)); une('azul', 2.3, (635.4, 3319), (635.7, 3331.5)); une('blanca', 1.9, (640.3, 3264.5), (641.4, 3296), (642.3, 3342.6), (642.3, 3349), est=1); une('blanca', 1.9, (640.6, 3342.6), (642.3, 3342.6), est=1); une('blanca', 1.9, (688.6, 3258.8), (690.6, 3260.8))
# Bosques de la Hacienda y Torremolinos
une('negra', 2.3, (414.6, 3492.7), (422.2, 3492.8)); une('negra', 2.3, (441.7, 3490.4), (448, 3489.7)); une('negra', 2.3, (491.4, 3484.6), (497.8, 3483.7)); une('negra', 2.3, (546.4, 3513.2), (542.7, 3513.3), (542.6, 3512.5)); une('negra', 2.3, (548, 3532.8), (549.6, 3535.6)); cerca('bajita', 1.2, [(369.4, 3531.5), (371.3, 3561)], -1)
une('muro', 2.3, (549.4, 3535.2), (534.5, 3537.4), (504, 3538), (498.4, 3540.6), (427, 3551.2), (405.5, 3554.6), (376, 3558), est=1)
# Canaverales, Zathura y el lote en obra de la Carrera 66 (lamina verde azulada)
une('mallaseto', 1.9, (565.9, 3596.2), (566.4, 3600)); une('barras', 2.3, (571.8, 3617), (570.7, 3617.9)); une('barras', 2.2, (570.9, 3622), (640, 3619.4), (669.6, 3617.6), est=1); une('mallaseto', 1.9, (560.1, 3534), (561, 3532), (565.2, 3531.8)); une('mallaseto', 1.9, (601.8, 3531.2), (604.6, 3529.2), est=1)
une('mallaseto', 1.9, (626, 3528.8), (636, 3519.4), (646.8, 3521.6), est=1); une('mallaseto', 1.9, (666, 3520.8), (668.4, 3519), (668.8, 3475.4), est=1); une('mallaseto', 1.9, (668.4, 3519), (671.4, 3514.8), est=1)
K66o = [(600, 3462), (627, 3462.6), (651, 3464.3), (664, 3467.4), (684, 3475), (716, 3500)]; cerca('zinc', 2.4, K66o, 1, c='#5f8f89', solo=box(631.5, 3455, 720, 3520)); cerca('zinc', 2.4, K66o, 1, c='#5f8f89', solo=box(619, 3455, 626, 3520))
# La Hacienda (al occidente de la Calle 16) y Senderos del Limonar
cerca('cafe', 2.4, [(329.7, 3304), (321, 3295), (301, 3288)], -1); cerca('seto', 2, C16o, 1, pico=1, solo=box(300, 3386.5, 345, 3392)); cerca('seto', 2, [(340, 3447), (338.5, 3449), (333.5, 3461.5), (321, 3476.5), (296, 3484)], 1, pico=1)
# Remates entre tramos
une('azul', 2.3, (618.9, 3266.7), (618.8, 3257.6)); une('azul', 2.3, (636, 3256), (635.6, 3266), (632.4, 3266.8)); une('blanca', 1.9, (639.7, 3255.5), (640.5, 3258.8)); une('blanca', 1.9, (664.5, 3253), (664.3, 3258.8)); une('blanca', 1.9, (704.8, 3256.4), (706.4, 3256)); une('blanca', 1.9, (697.4, 3258.6), (697.4, 3260.8))
une('seto', 1.2, (634, 3245.6), (633.8, 3236.6)); une('seto', 1.2, (662, 3242), (662.4, 3235)); une('cafe', 2.4, (325.7, 3382.8), (313.3, 3380), (313, 3377.8), est=1); une('seto', 2, (326.3, 3386.8), (314, 3388.2), (313.8, 3389.9), pico=1, est=1); une('cafe', 2.4, (321.7, 3306.9), (321.5, 3303.3))
une('mallaseto', 1.9, (668.8, 3475.4), (668.9, 3470.5), est=1); une('bajita', 1.2, (376.6, 3526.2), (376.8, 3531.6)); une('bajita', 1.2, (377.9, 3560.4), (378.1, 3562.5)); une('ladrilloseto', 1.9, (553.5, 3419), (553.3, 3415.8)); une('reja', 2, (711.9, 3404.9), (702, 3392), (686, 3374.3), est=1); une('celosia', 1.75, (379, 3615), (379.5, 3621.4))
une('barras', 2.4, (402.7, 3298.35), (405, 3298.1)); une('seto', 2.4, (543.6, 3424.2), (541.6, 3424)); une('blanca', 1.9, (642.3, 3348.5), (642.35, 3351)); une('reja', 2, (572.2, 3350), (572.4, 3361.8), est=1)
une('tapia', 1.95, (555.6, 3391.45), (557, 3389.5)) # El Parque: del muro del nombre al cuarto de basuras
une('ladrilloseto', 1.9, (556.05, 3443.95), (557.0, 3443.35))
une('tapia', 2.1, (554, 3425.2), (555, 3428.4)) # ranura entre los dos bloques de El Parque
# ---------- Porterias, letreros, cancha y separador
G = [dict(t='horizontal', p=[532.6, 3308.6, 532, 3301.4], h=2.9), dict(t='vertical', p=[531.6, 3339.6, 531.2, 3332.4], h=2.2, c='#c9c9c4'), dict(t='vertical', p=[542.6, 3512.6, 542, 3505.2], h=2.4), dict(t='vertical', p=[571.2, 3609.5, 571.8, 3617], h=2.3), dict(t='horizontal', p=[572.2, 3387.2, 571.4, 3379.4], h=2.3), dict(t='vertical', p=[402.9, 3298.3, 397.3, 3298.9], h=2.4), dict(t='vertical', p=[611.1, 3267.4, 618.9, 3266.7], h=2.4), dict(t='vertical', p=[706, 3256.2, 712.6, 3255.1], h=2.4), dict(t='vertical', p=[626, 3470.6, 631.5, 3470.9], h=2.4), dict(t='hoja', p=[526.5, 3396, 529.4, 3395.7], h=2.4), dict(t='hoja', p=[526.4, 3401.5, 529.3, 3401.2], h=2.4)] # las dos hojas de El Parque II quedan abiertas: por ahi se sube al parqueadero
TX = [dict(s='Prados de Mallorca', p=[536.6, 3326.5, 536.5, 3324.7], h=[1.2, 2.5], f='#efece2', c='#b5612c'), dict(s='Prados de Zaragoza', p=[532.9, 3331.6, 532.8, 3330.1], h=[1.2, 2.4], f='#efece2', c='#42566b'), dict(s='BOSQUES DE LA HACIENDA', p=[543.3, 3512.9, 542.6, 3505], h=[3.15, 3.85], f='', c='#2a2a28'), dict(s='Cañaverales', p=[571.4, 3618.4, 571.7, 3621.6], h=[2.1, 2.55], f='#eeece5', c='#86443f'), dict(s='Portales del Viento', p=[570.76, 3380.2, 571.28, 3385.6], h=[3.75, 4.35], f='', c='#5d6b78'), dict(s='CALLE 18 No. 66-67', p=[570.35, 3369.6, 570.5, 3371.2], h=[2.85, 3.1], f='', c='#4a4d50'), dict(s='Portón de Asturias', p=[396.4, 3298.95, 394.2, 3299.15], h=[1.1, 2.2], f='#efece2', c='#3c5a3a'),
      dict(s='FAVOR NO PARQUEAR', p=[565.6, 3601.5, 565.75, 3603.2], h=[1.35, 1.95], f='#eeece5', c='#8f2a24'), dict(s='10', p=[532.4, 3303.6, 532.36, 3303.1], h=[1.35, 1.85], f='#eeeeea', c='#a02622'), dict(s='VISITANTES', p=[532.62, 3306.2, 532.55, 3305.2], h=[1.2, 1.7], f='#e2b51c', c='#2a2a28')]
TX += [dict(s='EL PARQUE II', p=[534.54, 3405.2, 534.2, 3401.75], h=[3.12, 3.62], f='', c='#2b2320'), dict(s='Calle 18 No. 66-55', p=[534.5, 3404.9, 534.22, 3402.1], h=[2.7, 2.98], f='', c='#2b2320')]
W0 = lambda q: [round(v, 2) for z in q for v in z]
CO_ = [dict(t='piso', c='concreto', p=[549.6, 3362.4, 553.6, 3362, 554.9, 3379.6, 551, 3379.8]), dict(t='piso', c='asfalto', p=[564.4, 3610.2, 577, 3609.8, 577.4, 3617.4, 564.8, 3617.8]), dict(t='piso', c='concreto', p=[531.4, 3299.4, 537, 3299.2, 537.8, 3312, 532.4, 3312.4]), dict(t='piso', c='asfalto', p=[531.4, 3332.2, 540.6, 3331, 541.2, 3340.4, 532, 3340]), dict(t='piso', c='concreto', p=[384, 3287, 399.4, 3285, 399.8, 3297, 385, 3298.4]), dict(t='piso', c='asfalto', p=[575, 3260.4, 602, 3257.6, 602.4, 3270, 576, 3272]), dict(t='piso', c='ladrillo', p=[553.4, 3363.2, 571, 3361.6, 571.8, 3388.2, 555.4, 3388.8]), dict(t='piso', c='ladrillo', p=[583, 3378.6, 604, 3352.8, 632, 3349.8, 632, 3366.6, 645, 3366.8, 645, 3376.6, 600, 3382.6, 583, 3383.4]), dict(t='piso', c='concreto', p=[582, 3362.4, 562, 3364.2, 562.6, 3377.6, 582.4, 3377]),
       dict(t='piso', c='sintetico', p=[564.4, 3472.6, 613, 3470, 614.6, 3506.2, 583, 3507.6, 566.4, 3508.6]), dict(t='piso', c='concreto', p=[532.8, 3292.8, 536, 3292.6, 536.4, 3301.2, 533, 3301.3]), dict(t='piso', c='concreto', p=[533.4, 3340.8, 539.2, 3340.2, 539.8, 3350, 536.4, 3350.2]), dict(t='piso', c='concreto', p=[533, 3327.4, 538.4, 3327, 538.6, 3332, 533.3, 3332.2]),
       dict(t='piso', c='concreto', p=[404, 3280, 446, 3275.2, 446.6, 3280.6, 404.6, 3285.4]), dict(t='piso', c='asfalto', p=W0(aer(400, 3450)(765, 385, 890, 385, 890, 492, 800, 484, 765, 470))), dict(t='piso', c='asfalto', p=W0(A5(700, 545, 880, 575, 880, 505, 806, 500, 806, 535, 700, 532))), dict(t='piso', c='concreto', p=[379, 3210, 421, 3209, 421.6, 3248.6, 379.6, 3249])]
CO_ += [dict(t='piso', c='asfalto', p=[478.2, 3400.8, 540.8, 3394.4, 544.4, 3394, 544.6, 3402.8, 536, 3401.4, 526, 3402.1, 496, 3405, 478.4, 3406.8]), dict(t='piso', c='asfalto', p=[521.6, 3409.6, 538.8, 3407.8, 539.8, 3420.2, 522.8, 3420.3]), dict(t='piso', c='ladrillo', p=[484.2, 3437.6, 494, 3432.6, 494.4, 3435.6, 486.4, 3440, 484.4, 3440])]
elipse = lambda c, a, b, n=16, k=0: [round(v, 2) for i in range(n) for v in (c[0] + a * math.cos(i * 2 * math.pi / n) * (1 + k * math.sin(i * 2 * math.pi / n)), c[1] + b * math.sin(i * 2 * math.pi / n))]
CO_ += [dict(t='piscina', p=p) for p in (elipse((380.3, 3324), 6.4, 4.8, k=.18), W0(rect(464.5, 3359.5, 470.5, 3368.5, .08)), W0(rect(516, 3326.2, 524.5, 3331.2, .08)), elipse((565.8, 3371), 2.5, 5, k=.15), W0(rect(503.5, 3437.2, 510.5, 3442.6, .1)), W0(rect(609, 3418.6, 617.4, 3428, .05)), W0(rect(554.4, 3340, 560, 3348.6, .04)), W0(rect(649, 3328, 655.4, 3341, .06)), W0(rect(411.8, 3521, 418.6, 3535, .06)))]
def cob(w, *q): CO_.append(dict(t='cobertizo', w=w, p=W0(q)))
cob(4.4, *A1(560, 120.5, 788, 154.5)); cob(5.4, *A1(552, 155, 786, 190)); cob(5, *A1(670, 281, 788, 295)); cob(5.8, *A1(668, 330, 797, 346)); cob(6.4, *A1(941, 250, 947, 186)); cob(8.2, *A1(987, 256, 993, 190)); cob(8.2, *A1(1037, 260, 1041, 196)); cob(5.6, *A1(918, 275.5, 1035, 292)); cob(8.4, *A1(922, 330, 990, 340)); cob(8.6, *A3(776, 226, 779, 140))
CO_ += [dict(t='bahia', p=p, w=w) for p, w in (([560.2, 3379.6, 559.6, 3363.6], 5), ([532.8, 3301, 532.5, 3293], 4.2), ([533.4, 3341.4, 533.8, 3349.8], 4.8), ([404.5, 3285.4, 445.6, 3280.5], 4.5), ([385.2, 3298, 393.4, 3297.2], 5), ([578, 3269.9, 600, 3267.8], 5))]
CO_ += [dict(t='bahia', p=[607, 3353.4, 630, 3351], w=-5), dict(t='bolardos', p=[555, 3379.5, 554.3, 3364], n=1, w=5), dict(t='bolardos', p=[405, 3280, 446, 3275.1], n=1, w=5.2), dict(t='bolardos', p=[565.2, 3617.6, 568.6, 3617.4], w=1), dict(t='bolardos', p=[565.2, 3610.6, 565.3, 3610.7], w=1)]
CO_ += [dict(t='basuras', p=[557, 3387.9, 567, 3386.9], w=2.4), dict(t='marco', p=[571.2, 3379.2, 572, 3387.6], n=1, h=4.6), dict(t='garaje', p=[570.9, 3622.2, 570.6, 3617.8]), dict(t='letrero', p=[536.3, 3324.2, 536.5, 3326.9], h=3, c='#b09a78'), dict(t='letrero', p=[393.7, 3299.3, 396.9, 3299], h=2.7), dict(t='letrero', p=[532.6, 3329.2, 532.8, 3332.2], h=2.7)]
CO_ += [dict(t='matera', p=[535.3 + k * .06, 3312.9 + k * 2.1]) for k in range(4)] + [dict(t='sombrilla', p=p) for p in ([562.6, 3366], [562.8, 3376.6], [569, 3365.4])] + [dict(t='cono', p=[539, 3339.8])]
CO_ += [dict(t='cebra', p=[550.3, 3512.4, 549.8, 3505.6], w=2.4), dict(t='cebra', p=[566.2, 3610.6, 566.8, 3617.4], w=2.6), dict(t='resalto', p=[533.6, 3332.8, 534.2, 3339.2]), dict(t='pare', p=[537, 3336.4, 537.2, 3339.2]), dict(t='flecha', p=[538.6, 3334.3, 535.2, 3334.6]), dict(t='resalto', p=[569.4, 3379.8, 570, 3386.4]), dict(t='cebra', p=[569.6, 3610.4, 570, 3617.2], w=1, c='#d9a514')]
CO_ += [dict(t='placa', p=pk(0, 0) + pk(45, 0), w=39.5, h=HP), dict(t='rampa', p=pk(45, 2.3) + pk(62.8, 2.3), w=4.4, h=HP), dict(t='rampa', p=pk(45, 37) + pk(48.4, 37), w=1.7, h=HP, n=11), dict(t='toldo', p=pk(16.8, 26.5) + pk(29, 26.5), w=5.2, h=HP), dict(t='bahia', p=[524, 3420, 537, 3420], w=5)]
CO_ += [dict(t='juegos', p=[429.4, 3431, 430.8, 3430.85]), dict(t='resorte', p=[428.6, 3424.4]), dict(t='poste', p=[434.4, 3448.2], h=10)] + [dict(t='dado', p=[round(427.6 + k * .1, 2), round(3436 + k * 1.15, 2)]) for k in range(6)] + [dict(t='globo', p=p) for p in ([540, 3394.9], [524, 3396.6], [508, 3398.2], [492, 3399.8])]
CO_ += [dict(t='bordillo', p=p) for p in ([526.4, 3401.7, 534.3, 3400.8], [547.3, 3513.2, 543.2, 3513.6], [543, 3504.4, 547, 3504], [565, 3609.9, 569.6, 3609.8], [553.8, 3388.9, 556.6, 3388.7])]
for c in CO_:
    if c['t'] in ('piso', 'piscina') and not Polygon(list(zip(c['p'][::2], c['p'][1::2]))).exterior.is_ccw: c['p'] = [v for q in list(zip(c['p'][::2], c['p'][1::2]))[::-1] for v in q]
LE = {'Zathura Futbol 5', 'Cañaverales', 'Plano Base Arquitectos', 'Porton De Asturias', 'Prados de Mallorca', 'Prados de Zaragoza', 'Senderos del Limonar', 'Bosques De La Hacienda'}; D['let'] = [l for l in D['let'] if not (l[1] in LE and dentro(l[3], l[4]))]
X['por'] = [p for p in X['por'] if not any(math.dist(p[:2], q) < 1.5 for q in ((571.48, 3384.09), (400.81, 3300.02), (531.02, 3304.99), (531.25, 3335.83), (570.88, 3613.25), (615.45, 3267), (709.04, 3255.6)))]
X['can'] = [c for c in X['can'] if not (555 < c[1][0][0] / 100 < 675 and 3465 < c[1][0][1] / 100 < 3522 or 375 < c[1][0][0] / 100 < 425 and 3205 < c[1][0][1] / 100 < 3250)]
X['can'] += [['soccer', [cm([(x, 3473.8 - k), (x + 14.6, 3473 - k), (x + 16.4, 3506.2 - k), (x + 1.8, 3507 - k)])]] for k, x in enumerate((565.3, 581, 596.7))] + [['beachvolleyball', [cm(rect(x, y, x + 17.5, y + 8.6, .06))]] for x in (629.5, 648.5) for y in (3500.5, 3510)] + [['basketball_concreto', [cm(rect(384, y, 418, y + 16, .02))]] for y in (3213, 3230.5)]
bu = lambda pts, w: LineString(pts).buffer(w, cap_style=2); sep = Polygon([(425, 3482.5), (516, 3471), (546, 3467.4), (546, 3453.6), (425, 3468.4)]).difference(bu(K66n, 7.05)).difference(bu(K66s, 5.4)); sep = max(getattr(sep, 'geoms', [sep]), key=lambda p: p.area); anchos = sep.area / 118
def piso(zona, quita, pon_):
    for k, c in D['ch'].items():
        i, j = map(int, k.split(',')); T = D['t']; z = zona.intersection(box(i * T, j * T, i * T + T, j * T + T))
        if z.is_empty: continue
        for n in (*quita, *([pon_] if pon_ else [])):
            if n == pon_ and n not in c['s']: c['s'][n] = []
            if not c['s'].get(n) and n != pon_: continue
            g = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for r in c['s'][n]]); g = g.union(z) if n == pon_ else g.difference(z); c['s'][n] = [[cm(p.exterior.coords[:-1])] + [cm(h.coords[:-1]) for h in p.interiors] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .05]
if anchos > 1: piso(sep, ('asfalto',), 'separador')
piso(Polygon([(431, 3405.2), (478.2, 3400.6), (483, 3442.4), (436, 3447.6)]).buffer(1), ('patio', 'asfalto', 'sendero'), None); D['via'] = [v for v in D['via'] if not (v[1] == 'service' and math.dist(v[3][:2], (466.06, 3405.53)) < .1)] # el lote plano y sus dos calles: ahi va el parqueadero elevado
for c in CO_:
    if c['t'] in ('piso', 'piscina'): piso(Polygon(list(zip(c['p'][::2], c['p'][1::2]))).buffer(2.2 if c['t'] == 'piscina' else .1), (), 'patio')
    elif c['t'] == 'cobertizo': piso(LineString([c['p'][:2], c['p'][2:]]).buffer(c['w'] / 2, cap_style=2), (), 'patio')
for i in (hil16, ala, pvT, pvP, club, tB, tC, canP): piso(PO[i].buffer(1.6, join_style=2), (), 'patio')
piso(LineString(CALLE).buffer(1, cap_style=2, join_style=1), (), 'concreto'); piso(LineString([(552, 3355.2), (640, 3344.6)]).buffer(.9, cap_style=2), (), 'concreto')
OCUPA = prep(unary_union([Polygon(list(zip(c['p'][::2], c['p'][1::2]))).buffer(1) for c in CO_ if c['t'] in ('piso', 'piscina')] + [LineString([c['p'][:2], c['p'][2:]]).buffer(c['w'] / 2 + .5) for c in CO_ if c['t'] == 'cobertizo'] + [LineString([g['p'][:2], g['p'][2:]]).buffer(4) for g in G]))
VIAS = prep(unary_union([LineString(list(zip(v[3][::2], v[3][1::2]))).buffer(v[2] / 2 + .4) for v in D['via'] if len(v[3]) > 3 and any(X0 - 60 < v[3][k] < X1 + 60 and Y0 - 90 < v[3][k + 1] < Y1 + 60 for k in range(0, len(v[3]), 2))]))
FR = prep(unary_union([Polygon([pk(-1.2, -1.5), pk(47, -1.5), pk(47, 40.7), pk(-1.2, 40.7)]), LineString(CALLE).buffer(1.35), LineString([(541, 3394), (434, 3404.7)]).buffer(2.2), LineString([(541, 3398.5), (478, 3404)]).buffer(3.6)])); D['arb'] = [a for a in D['arb'] if not FR.contains(Point(a[:2]))]
def arbol(x, y, t, ya=False):
    if FR.contains(Point(x, y)): return
    if not ya and OCUPA.contains(Point(x, y)) or not ya and VIAS.contains(Point(x, y)): return
    if all(math.dist(a[:2], (x, y)) > 3 for a in D['arb']) and not solido.contains(Point(x, y)): D['arb'].append([round(x, 1), round(y, 1), t, 1])
eje = LineString([(428, 3474.9), (516, 3464.1), (544, 3460.7)])
for k in range(9): p = eje.interpolate(6 + k * 13); arbol(p.x, p.y, 'm') if anchos > 1 and sep.contains(p) else None
for t, h, guia, lado, paso, off, q in (('a', 0, C18n, -1, 9, -.6, [box(550, 3460, 575, 3534), box(550, 3603, 580, 3630)]), ('b', 0, C18n, 1, 11, -.6, [box(535, 3500, 560, 3516)]), ('a', 0, C16, -1, 14, -.7, []), ('a', 0, C18, -1, 11, -.7, [box(545, 3353, 570, 3460)]), ('a', 0, C18, 1, 13, -.7, [box(530, 3297, 545, 3352), box(530, 3391, 545, 3460)]), ('a', 0, K66s, -1, 12, -.7, [box(400, 3400, 420, 3480)]), ('a', 0, K66n, 1, 15, -.7, []), ('b', 0, K68, 1, 14, -.7, [box(380, 3270, 440, 3300)]), ('a', 0, C16n, -1, 10, -.6, [])):
    for l in borde(guia, lado, off=off, quita=q):
        g = LineString(l)
        for k in range(int(g.length // paso)): p = g.interpolate(paso * (k + .5)); arbol(p.x, p.y, t)
import random; rnd = random.Random(18)
def bosque(p, paso, tipos='mma'):
    p = Polygon(p); a, b, c, d = p.bounds
    for k in range(int((c - a) / paso) + 1):
        for j in range(int((d - b) / paso) + 1):
            x, y = a + (k + rnd.uniform(.15, .85)) * paso, b + (j + rnd.uniform(.15, .85)) * paso; t = rnd.choice(tipos)
            if p.contains(Point(x, y)) and all(math.dist(q[:2], (x, y)) > paso * .62 for q in D['arb']): arbol(x, y, t)
bosque(A1(590, 470, 1090, 520, 1090, 590, 760, 600, 705, 560, 590, 560), 11); bosque(A1(760, 600, 1090, 590, 1080, 719, 760, 719), 12); bosque(A6(352, 480, 660, 500, 660, 700, 400, 700), 11.5); bosque(A5(685, 190, 760, 182, 880, 230, 870, 300, 700, 285), 9.5); bosque(A5(845, 365, 940, 400, 1000, 560, 940, 640, 880, 520), 11); bosque([(341, 3225), (347, 3225), (351, 3400), (353, 3470), (343, 3470)], 9.5, 'ma')
for x, y, t in ((551.8, 3382, 'a'), (550.6, 3360, 'b')): arbol(x, y, t, True)
for x, y, t in [(557.4, 3360.6, 'b'), (563, 3359.6, 'b'), (569, 3359, 'b'), (555.4, 3350.4, 's'), (558, 3351.6, 's'), (561.6, 3349.6, 's'), (561.8, 3343, 's'), (533.6, 3345.6, 's'), (376, 3299, 's'), (384, 3296.6, 's'), (389, 3297, 's'), (548.6, 3503, 'b'), (548.8, 3514.6, 'b')]: arbol(x, y, t)
for x, y, t in ((431.4, 3415, 'a'), (427.4, 3413.6, 'a'), (432.2, 3422, 'b'), (426.8, 3419.6, 'a'), (433, 3437.6, 'a'), (431.8, 3442.6, 'b'), (488.6, 3429.6, 'b'), (487.4, 3443.6, 'a')): arbol(x, y, t)
for a, b, c, d in ((534, 3390.35, 427, 3401.35), (574, 3357.4, 628, 3351)):
    for k in range(int(math.dist((a, b), (c, d)) // 8)): u = (k + .5) * 8 / math.dist((a, b), (c, d)); arbol(a + (c - a) * u, b + (d - b) * u, 'ab'[k % 2])
D['neg'] = [n for n in D['neg'] if n[0] not in ('Portales del Viento', 'El Parque II')] + [['Portales del Viento', 'conjunto_residencial', 556, 3384, ''], ['El Parque II', 'conjunto_residencial', 531, 3404, 'Calle 18 # 66-55']] # nombre y direccion leidos en su porteria
for x, y, n in [(E[i]['nombre'] and CE[i][0], CE[i][1], i) for i in E]:
    p = PO[n].representative_point(); s = E[n]; F = [f for f in F if not (f['tipo'] in ('cuadra',) and PO[n].contains(Point(f['p'])))]; F.append(dict(nombre=s['nombre'], p=[round(p.x, 1), round(p.y, 1)], tipo='cuadra', lad=False, color=s['muro'].lstrip('L'), alto=s['alto'], foto=[dict(archivo='Estilo descrito a ojo desde la calle', autor='', licencia='solo referencia visual', fecha='2019-2026')]))
for g in G + TX: g['p'] = g['p'][2:] + g['p'][:2]
w = lambda n, o: (R / n).write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
f = R / 'cuadras.json'; K = json.load(open(f, encoding='utf8')) if f.exists() else {}; K['0,0'] = dict(ed={str(i): {k: v for k, v in s.items() if k not in ('nombre', 'alto')} for i, s in E.items()}, cercas=Q, portones=G, textos=TX, cosas=CO_, centros=CEN); w('cuadras.json', K); w('mundo.json', D); w('extras.json', X); (R / 'fachadas.json').write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding='utf8')
from collections import Counter
m = Counter()
for q in Q: m[q['t']] += round(LineString(list(zip(q['p'][::2], q['p'][1::2]))).length)
print(len(E), 'edificios', Counter(s['t'] for s in E.values()), 'cercas m', dict(m), 'separador ancho', round(anchos, 2), 'nuevos', tB, tC, club, 'arboles', len(D['arb']), 'curva', bool(cur))
