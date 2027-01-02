"""Cuadricula 0,-1 (Carrera 69 a Carrera 70, Calle 16 a Calle 25): Castilla Grande, Balcones del Limonar III, Hacienda Real, Senderos del Limonar, clinica Valle del Lili y los dos parques.
Estilo de cada sitio descrito a ojo mirando las vistas de calle mas recientes que hay (mayo de 2013 a octubre de 2026 segun la calle) y la vista aerea; no hay ninguna imagen aqui.
Va despues de 18_cuadra_00.py y se puede repetir. Escribe la clave 0,-1 de cuadras.json y ajusta mundo.json, extras.json y fachadas.json."""
import json, math, random
from collections import Counter
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep
R = Path(__file__).resolve().parent.parent / 'juego/src/datos'; L = lambda n: json.load(open(R / n, encoding='utf8'))
D, X, F, K = L('mundo.json'), L('extras.json'), L('fachadas.json'), L('cuadras.json'); X0, Y0, X1, Y1 = 300, 2820, 700, 3220
mt = lambda r: [(a / 100, b / 100) for a, b in zip(r[::2], r[1::2])]; cm = lambda p: [round(v * 100) for q in p for v in q[:2]]; dentro = lambda x, y: X0 <= x <= X1 and Y0 <= y <= Y1
W0 = lambda q: [round(v, 2) for z in q for v in z]; par = lambda p: list(zip(p[::2], p[1::2]))
def cen(i): r = mt(D['ed'][i][0][0]); return sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)
CE = {i: cen(i) for c in D['ch'].values() for i in c['e']}; CE = {i: c for i, c in CE.items() if X0 - 30 < c[0] < X1 + 50 and Y0 - 30 < c[1] < Y1 + 25}
rect = lambda x0, y0, x1, y1, g=0: [(x0 + (x1 - x0) * a + g * (y1 - y0) * b, y0 + (y1 - y0) * b - g * (x1 - x0) * a) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
def nuevo(p, h, uso='residencial'):
    c = Polygon(p).centroid
    for i, q in CE.items():
        if math.dist(q, (c.x, c.y)) < 1.2: D['ed'][i][1] = h * 10; return i
    D['ed'].append([[cm(p)], h * 10, uso, 0, 0, 20]); i = len(D['ed']) - 1; D['ch'][f"{int(c.x // D['t'])},{int(c.y // D['t'])}"]['e'].append(i); CE[i] = (c.x, c.y); return i
def planta(i, p, h): D['ed'][i][0] = [cm(p)]; D['ed'][i][1] = h * 10; CE[i] = cen(i)
# ---------- Edificios. Numeros: los del mapa abierto. Plantas corregidas o nuevas: medidas en la vista aerea y en los bordes de los datos
fuera = {7024, 558, 6836, 6854, 6855, 8416, 8400, 8403, 8461} & set(CE) # arboles y cobertizos tomados por edificio, mitades de un mismo bloque y la porteria corrida
for c in D['ch'].values(): c['e'] = [i for i in c['e'] if i not in fuera]
for i in fuera: CE.pop(i); D['ed'][i][0] = [[0, 0, 100, 0, 100, 100]]
HC, HB, HH = 18.2, 22.4, 29
planta(6833, rect(435.3, 3073, 513.3, 3096.6, .045), HC); planta(6837, rect(429.6, 3032.6, 462.6, 3055.4, .03), HC); planta(6838, rect(428.8, 3005.2, 462, 3027.6, .03), HC); planta(6839, rect(427.4, 2980.3, 460.4, 3001.6, .03), HC)
planta(6858, rect(368.8, 3035.6, 426.8, 3058.4, .035), HB); planta(6857, rect(398.6, 2992.2, 423, 3014, .03), HB); planta(6856, rect(377.4, 2999, 398.2, 3011.6, .03), 3.4)
bN = nuevo(rect(362.4, 3079, 410, 3102, .035), HB); bS = nuevo(rect(351, 2995.6, 377, 3018, .03), HB); bP = nuevo(rect(426.2, 3100.6, 430.8, 3104.4, .03), 3)
cP = nuevo(rect(503, 2977.2, 509.2, 2984.8), 3.9); hS = nuevo(rect(625.6, 3103.2, 685.6, 3115.6, .045), HH); hP = nuevo(rect(688.6, 3101.6, 695, 3107.4, .04), 3.5); hC = nuevo(rect(634.4, 3128.6, 643, 3137, .04), 3.4); sO = nuevo(rect(663.6, 3209.8, 673, 3214.2), 3.3); sE = nuevo(rect(678.8, 3209.4, 688, 3214), 3.3); sC = nuevo(rect(651.6, 3200.4, 666.4, 3209, .03), 4)
planta(831, [(562, 3082.4), (557, 3008.4), (605.6, 3005.2), (608.8, 3052.2), (614.9, 3051.8), (616.8, 3078.6)], 13.5)
# Frente de Hacienda Real sobre la Calle 25: tercera torre sobre un piso de locales (foto de octubre de 2026); obra de la clinica sobre la Carrera 69, posicion aproximada
hE = nuevo(rect(707.8, 3111, 720.4, 3147.2, .034), 32.2); hL = nuevo(rect(707.4, 3101.2, 721.2, 3151.2, .034), 5.5, 'comercio'); lO = nuevo(rect(619, 3070.6, 643, 3088.4, .05), 13.2, 'salud')
lC, lT = nuevo([(560.4, 3007.8), (560, 2984.3), (596.3, 2981.8), (598, 3005.3)], 11, 'salud'), nuevo([(643.6, 3049.8), (639.4, 2985.4), (663.3, 2983.7), (667.8, 3048.1)], 20, 'salud'); lN, lS = nuevo([(609, 3051.9), (608.6, 3045.8), (642.9, 3043.6), (643.3, 3049.6)], 9, 'salud'), nuevo([(598.3, 3004.9), (598, 3000), (640.2, 2997.1), (640.5, 3002.1)], 4.5, 'salud')
LR, BL = 'L#ad7059', '#e6e4de'
CAS = dict(t='balcon', n=7, muro=LR, faja='#e4e2dc', culata=LR, nudo='#e4e2dc', pret=LR, nombre='Castilla Grande'); BAL = dict(t='balcon', n=8, muro='#dcdad3', faja='#d6d4cc', culata='#e2e0da', nudo='#cfc6a6', pret='#dddbd4', bajo='#c9b98d', nombre='Balcones del Limonar III')
HAC = dict(t='hacienda', n=11, muro='#c4c3bf', franja='#c2272b', nombre='Hacienda Real'); SEN = dict(t='balcon', n=9, muro='L#b57a5e', faja='#e3dfd4', culata='#e3dfd4', nudo='#d9d3c4', nombre='Senderos del Limonar'); LIL = dict(t='clinica', n=3, muro='#eceeed', modo='lamas', nombre='Fundación Valle del Lili - Sede Limonar')
CAB = dict(t='caseta', n=1, muro=BL, base=BL, cinta=BL); E = {}
def pon(st, h, *pp):
    for i in pp: E[i] = dict(st, alto=h); D['ed'][i][1] = h * 10
pon(CAS, HC, 6833, 6837, 6838, 6839); pon(BAL, HB, 6858, 6857, bN, bS); pon(HAC, HH, hS); pon(HAC, HH, 8402); pon(SEN, 24.5, 8405, 8399, 8398)
pon(dict(HAC, n=12), 32.2, hE); pon(dict(t='locales', n=1, muro='#77787a', franja='#c2272b', nombre='Locales de Hacienda Real'), 5.5, hL); pon(dict(t='obra', n=4, muro='#a9a59c', nombre='Obra de la Fundación Valle del Lili'), 13.2, lO); pon(LIL, 13.5, 831); pon(dict(LIL, modo='ciega'), 11, lC); pon(dict(LIL, modo='torre', n=5), 20, lT); pon(dict(LIL, modo='corredor', n=2), 9, lN); pon(dict(LIL, modo='corredor', n=1), 4.5, lS)
pon(dict(CAB, muro=LR, base=LR, cinta='#eceae4', faldon=1.15, nombre='Portería de Castilla Grande'), 3.9, cP); pon(dict(CAB, ciego=1, nombre='Caseta de Balcones del Limonar III'), 3, bP); pon(dict(CAB, muro='#c4c3bf', base='#c2272b', cinta='#b9b8b3', faldon=.9, nombre='Portería de Hacienda Real'), 3.5, hP)
pon(dict(CAB, nombre='Salón comunal de Balcones del Limonar III'), 3.4, 6856); pon(dict(CAB, nombre='Cuarto de la piscina de Balcones del Limonar III'), 3.2, 6679); pon(dict(CAB, ciego=1, nombre='Cuarto de Balcones del Limonar III'), 2.8, 6840); pon(dict(CAB, nombre='Salón comunal de Hacienda Real'), 3.4, hC)
pon(dict(CAB, muro=LR, base=LR, cinta=BL, nombre='Salón comunal de Castilla Grande'), 3.4, 6834); pon(dict(CAB, muro=LR, base=LR, cinta=BL, ciego=1, nombre='Cuarto de la piscina de Castilla Grande'), 3, 6835); pon(dict(CAB, nombre='Caseta de la clínica'), 3, 7022); pon(dict(LIL, modo='ciega', n=1), 4.2, 7023); pon(dict(CAB, muro='L#b57a5e', base='L#b57a5e', cinta='L#b57a5e', nombre='Portería de Senderos del Limonar'), 3.3, sO, sE); pon(dict(CAB, tejado='#8a4a3a', nombre='Salón comunal de Senderos del Limonar'), 4, sC); pon(dict(CAB, ciego=1, nombre='Cuarto de Senderos del Limonar'), 3, 8401)
# ---------- Lados de cada edificio: 1 fachada, 2 culata, 0 pegado a otro
PO = {i: Polygon(mt(D['ed'][i][0][0])).buffer(0) for i in CE}
for i, s in E.items():
    p = PO[i].simplify(.35); p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area); a = list(p.exterior.coords)[:-1]; a = a if p.exterior.is_ccw else a[::-1]; n = len(a); lg = [math.dist(a[k], a[(k + 1) % n]) for k in range(n)]; mx = max(lg); s['l'] = []; D['ed'][i][0] = [cm(a)]
    for k in range(n):
        (x0, y0), (x1, y1) = a[k], a[(k + 1) % n]; l = lg[k]; nx, ny = (y1 - y0) / l, (x0 - x1) / l
        libre = l > 2 and all(not any(q.contains(Point(x0 + (x1 - x0) * u + nx * f, y0 + (y1 - y0) * u + ny * f)) for j, q in PO.items() if j != i) for u in (.15, .5, .85) for f in (.4, 1.7))
        s['l'].append(0 if not libre else 1 if l >= 9 and (l > mx * .45 or s['t'] == 'hacienda') and not (i in (bS, 6857) and abs(ny) < .5) else 2)
# lamas solo hacia la Calle 18 (oriente de la calle): los demas lados son cajas casi ciegas
s = E[831]; a = mt(D['ed'][831][0][0]); s['l'] = [v and (1 if a[k][0] < 563 and a[(k + 1) % len(a)][0] < 563 else 2) for k, v in enumerate(s['l'])]
# la torre sale del techo de los locales: no se tapan entre si; 3 es la fachada a la Calle 25
for i, v in ((hE, 3), (hL, 1)):
    a = mt(D['ed'][i][0][0]); n = len(a); E[i]['l'] = []
    for k in range(n): (x0, y0), (x1, y1) = a[k], a[(k + 1) % n]; E[i]['l'].append(v if y1 - y0 > 9 else 1 if y0 - y1 > 9 and i == hE else 2)
# ---------- Cerramientos
calle = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for k, c in D['ch'].items() if 0 <= int(k.split(',')[0]) < 5 and 13 <= int(k.split(',')[1]) < 17 for n in ('asfalto', 'concreto', 'anden', 'separador') for r in c['s'].get(n) or []]).buffer(.05); PC = prep(calle); macizo = unary_union([q.buffer(-.15) for q in PO.values()]); solido = unary_union([q.buffer(.25) for q in PO.values()])
def borde(guia, lado, off=.45, tope=16, quita=(), solo=None):
    g = LineString(guia); n = int(g.length // 1.5); P = []
    for k in range(n + 1):
        s = g.length * k / n; p, a, b = g.interpolate(s), g.interpolate(max(0, s - 1)), g.interpolate(min(g.length, s + 1)); d = a.distance(b); nx, ny = -(b.y - a.y) / d * lado, (b.x - a.x) / d * lado; t = 0
        while t < tope and PC.contains(Point(p.x + nx * t, p.y + ny * t)): t += .1
        P.append(None if t >= tope else (p.x + nx * (t + off), p.y + ny * (t + off), t))
    for k, p in enumerate(P):
        v = sorted(q[2] for q in P[max(0, k - 5):k + 6] if q)
        if p and abs(p[2] - v[len(v) // 2]) > .9: P[k] = None
    T, a = [], []
    for p in P + [None]:
        if p: a.append(p[:2])
        else: T += [a] if len(a) > 2 else []; a = []
    if not T: return []
    q = unary_union([LineString(t).simplify(.12) for t in T]).difference(solido)
    for z in quita: q = q.difference(z)
    if solo: q = q.intersection(solo)
    r = [list(z.coords) for z in getattr(q, 'geoms', [q]) if z.length > 1.5]; return [z if lado > 0 else z[::-1] for z in r]
Q = []
def cerca(t, h, guia, lado, **k):
    ex = {z: k.pop(z) for z in ('c', 'pico', 'tela') if z in k}
    for l in borde(guia, lado, **k): Q.append(dict(t=t, h=h, p=W0(l), **ex))
def une(t, h, *q, **k): # recorta contra los edificios, que tambien hacen de cierre; est=1: lindero estimado, no se ve desde la calle
    g = LineString(q).difference(macizo)
    for z in getattr(g, 'geoms', [g]):
        if z.length > .25: Q.append(dict(t=t, h=h, p=W0(z.coords), **k))
C16 = [(335, 2998), (338, 3045), (341, 3092)]; CUR = [(341, 3092), (343, 3098), (346, 3103), (349, 3108), (353, 3112), (358, 3115), (363, 3117), (369, 3119), (380, 3118)]; K69 = [(421, 3114), (432, 3114), (529, 3104)]; K69e = [(529, 3104), (561, 3100), (576, 3099), (622, 3095), (698, 3091), (733, 3089)]
C18 = [(521, 2988), (525, 3047), (529, 3104)]; RAMAL = [(544, 2946), (537, 2950), (531, 2957), (526, 2963), (522, 2971), (520, 2979), (521, 2988)]; K70 = [(544, 2946), (553, 2945), (574, 2943), (641, 2938), (655, 2939), (670, 2943), (681, 2947), (698, 2957), (706, 2963.4)]
K70s = [(364, 2946), (564, 2929), (619, 2925), (644, 2923), (663, 2919), (681, 2912)]; C16s = [(326, 2856), (328, 2885), (330, 2925)]; fx = lambda y: round(511.5 + .069 * (y - 3020), 2)
# Balcones del Limonar III
cerca('picos', 2.5, C16, -1, quita=[box(300, 2900, 360, 2993)]); cerca('picos', 2.5, CUR, -1, quita=[box(371.5, 3090, 400, 3130)])
K['_'] = Q; fin = max((p for q in Q for p in par(q['p'])), key=lambda p: p[0] + p[1]); ini = min((p for q in Q for p in par(q['p'])), key=lambda p: p[1]); del K['_']
une('picos', 2.5, (416.6, 3103), (374.4, 3104.7), fin); une('picos', 2.5, ini, (ini[0] + .6, 2992.2), (351, 2991.6), (424.4, 2989.2), (428.2, 2988.9)); une('picos', 2.5, (426.3, 3104.2), (425.6, 3103.4)); une('picos', 2.5, (433.2, 3104.1), (430.7, 3104.2))
une('seto', 2.2, (433.2, 3104.1), (432.6, 3072), (428.4, 3056), (428.2, 3030), (427.8, 2990), (427.6, 2977), pico=1, est=1)
# Castilla Grande: ladrillo, reja y seto por los tres frentes
cerca('ladrilloseto', 2.1, K69, -1, c='v', solo=box(433.2, 3080, 540, 3130)); cerca('ladrilloseto', 2.1, C18, 1, solo=box(500, 3068, 530, 3102))
esq = [p for q in Q if q['t'] == 'ladrilloseto' for p in par(q['p'])]; oe = min(esq, key=lambda p: p[0]); no = max((p for p in esq if p[1] > 3100), key=lambda p: p[0]); ne = max((p for p in esq if p[0] > 510 and p[1] < 3101), key=lambda p: p[1]); su = min((p for p in esq if p[0] > 510), key=lambda p: p[1])
une('ladrilloseto', 2.1, oe, (433.2, 3104.1)) if math.dist(oe, (433.2, 3104.1)) < 9 else None; une('ladrilloseto', 2.1, ne, no); une('ladrilloseto', 2.1, (fx(3066.8), 3066.8), su); une('ladrilloseto', 2.1, (fx(2996.6), 2996.6), (fx(3066.8), 3066.8)); une('tapia', 2.3, (509.6, 2994.2), (fx(2996.6), 2996.6)); une('zinc', 2.6, (509.4, 2991.8), (509.6, 2994.2), c='#25282a')
une('ladrilloseto', 2.1, (427.6, 2977), (503.2, 2972.9), (509.4, 2973.1)); une('ladrilloseto', 2.1, (509.4, 2973.1), (509.3, 2977.4))
# Clinica: valla blanca por la Calle 18, la Carrera 69 y la Carrera 70, con sus tres entradas de carro
cerca('valla', 2.2, C18, -1, quita=[box(520, 3042.4, 545, 3048.4), box(520, 2950, 545, 2990)]); cerca('valla', 2.2, RAMAL, -1); cerca('valla', 2.2, K69e, -1, quita=[box(556.6, 3080, 565.6, 3110), box(613, 3070, 740, 3110)]); cerca('valla', 2.2, K70, 1, quita=[box(548.4, 2935, 557, 2975), box(572, 2935, 636, 2975)]); une('valla', 2.2, (572, 2950.3), (579.5, 2954), (592, 2961.8), (600, 2964), (608, 2962.8), (619, 2956.8), (632, 2949.6), (636, 2947.2))
une('valla', 2.2, (547.6, 2951.6), (543, 2952)); une('valla', 2.2, (547.6, 2951.6), (548.2, 2954), (549.2, 2958), (549.3, 2968)); une('valla', 2.2, (557, 2953.6), (555.7, 2958), (555.5, 2962)); cerca('zinc', 2.4, K69e, -1, c='#dfe1df', tela='#1f9fb5', solo=box(613, 3070, 716, 3110))
pz = [p for q in Q if q['t'] == 'zinc' for p in par(q['p']) if p[0] > 690]; eN = max(pz); eS = max((p for q in Q if q['t'] == 'valla' for p in par(q['p']) if 2940 < p[1] < 2990), key=lambda p: p[0]); une('valla', 2.2, eS, (709.6, 2988), (711.4, 3004), (713.8, 3040), eN) # Calle 25
# Hacienda Real y Senderos del Limonar
une('barras', 2.3, (623.2, 3100.6), (688.8, 3097.7), (688.9, 3101.8)); une('barras', 2.3, (695.2, 3105.9), (696.2, 3105.8)); une('barras', 2.3, (701.2, 3105.4), (704.6, 3105.2)); une('mallaseto', 2.1, (626.2, 3164.4), (624.4, 3140), (623.2, 3100.6), est=1); une('muro', 2.3, (704.6, 3105.2), (706.4, 3160.6), est=1); une('muro', 2.3, (706.4, 3160.6), (626.2, 3164.4), est=1)
une('barras', 2.3, (632.8, 3236.6), (629.6, 3214), (627.4, 3170.4), est=1); une('barras', 2.3, (627.4, 3170.4), (668, 3166.6), est=1); une('panel', 2.1, (668, 3166.6), (724, 3164.7)); une('panel', 2.1, (707.4, 3163), (707.2, 3152.2))
K68 = [(686, 3246), (700, 3244.6), (727, 3242)]; C25 = [(737.6, 3232), (736.4, 3210), (734.6, 3180), (733, 3150)]; vc = sorted((math.dist(p, (736, 3200)), par(v[3])) for v in D['via'] if len(v[3]) > 3 for p in [LineString(par(v[3])).interpolate(LineString(par(v[3])).project(Point(736, 3200))).coords[0]])[0][1]; C25 = [p for p in LineString(vc).segmentize(5).coords if 3160 < p[1] < 3236]; C25 = C25 if C25[0][1] > C25[-1][1] else C25[::-1]
n = len(Q); cerca('ladrilloseto', 1.9, K68, -1, solo=box(692, 3226, 729, 3245)); a = [p for q in Q[n:] for p in par(q['p'])]; n = len(Q); cerca('panel', 2.1, C25, -1, solo=box(700, 3164, 740, 3232)); b = [p for q in Q[n:] for p in par(q['p'])]; assert a and b, (a, b, C25)
une('ladrilloseto', 1.9, (693.6, 3228), min(a)); une('ladrilloseto', 1.9, max(a), max(b, key=lambda p: p[1])); une('barras', 2.3, (724, 3164.7), min(b, key=lambda p: p[1])); une('barras', 2.3, (687.6, 3213.6), (694, 3213.3)); une('tapia', 2.2, (662.4, 3212), (664, 3212))
# Predios sin construir al sur de la Carrera 70: postes y alambre
cerca('alambre', 1.3, K70s, -1, off=1); cerca('alambre', 1.3, C16s, -1, off=1)
# ---------- Portones, letreros y piezas
G = [dict(t='vertical', p=[509.3, 2985, 509.4, 2991.8], h=2.4), dict(t='vertical', p=[425.6, 3103.4, 416.6, 3103.7], h=2.4), dict(t='horizontal', p=[701.2, 3105.4, 696.2, 3105.8], h=2.3, c='#b4b6b5'), dict(t='hoja', p=[557.8, 3097.4, 557.4, 3093.4], h=2.2, c='#e4e5e2'), dict(t='hoja', p=[564.4, 3096.8, 564.2, 3092.8], h=2.2, c='#e4e5e2')] # las hojas de la clinica quedan abiertas
G += [dict(t='vertical', p=[678.8, 3213.6, 673, 3213.8], h=2.3)]
TX = [dict(s='SENDEROS DEL LIMONAR', p=[678.3, 3214.32, 673.5, 3214.48], h=[2.9, 3.24], f='', c='#3a3d3f', a=1), dict(s='Castilla Grande', p=[509.85, 2978, 509.85, 2984], h=[2.9, 3.85], f='', c='#3a3d3f'), dict(s='BALCONES DEL LIMONAR III', p=[424.6, 3103.75, 417.6, 3104], h=[3.05, 3.55], f='', c='#25282a', a=1), dict(s='HACIENDA REAL', p=[688.9, 3098.9, 694, 3098.65], h=[.35, 1.1], f='#a9a8a3', c='#2c2d2e', a=1),
      dict(s='FUNDACIÓN VALLE DEL LILI', p=[642.5, 2985.05, 660.5, 2983.75], h=[16.6, 18.4], f='', c='#2f6d52', a=1), dict(s='SEDE LIMONAR', p=[647.5, 2984.7, 655.5, 2984.15], h=[15.4, 16.2], f='', c='#2f6d52', a=1)]
CO = []; C = lambda t, p, **k: CO.append(dict(t=t, p=[round(v, 2) for v in p], **k)); ps = lambda c, *q: C('piso', W0(q), c=c)
ps('asfalto', (361.6, 3061.4), (425, 3059.2), (425.6, 3103.2), (413, 3103.7), (412.6, 3077.6), (361.9, 3079.4)); ps('asfalto', (361, 3022), (426.4, 3016.6), (427, 3033.4), (367.6, 3035.4), (368.4, 3061), (361, 3061)); ps('asfalto', (374.2, 3105), (416.6, 3103.6), (425.4, 3103.4), (425.8, 3111.8), (374.4, 3113.4))
ps('concreto', (509.6, 2985), (518, 2984.6), (518.6, 2993.4), (510, 2994)); ps('concreto', (fx(2997), 2997), (fx(2997) + 6.3, 2997), (fx(3066.6) + 6.3, 3066.6), (fx(3066.6), 3066.6)); ps('asfalto', (499.6, 2986), (509, 2986), (509.2, 2994), (fx(2997) - 3.6, 2997), (fx(3066) - 3.6, 3066.4), (455, 3069), (455, 3059.6), (501, 3057.4)); ps('concreto', (475, 3010), (489.6, 3009.4), (490.4, 3031), (475.8, 3031.6))
ps('asfalto', (532.6, 3043), (551.6, 3041.8), (552.4, 3054.4), (533.4, 3055.6)); ps('asfalto', (609.2, 3044.6), (642.6, 3042.6), (639.6, 3003), (606.4, 3005)); ps('asfalto', (669.4, 3049), (690, 3047.6), (686, 2986), (665.2, 2987.2)); ps('concreto', (565, 2962), (640, 2957.4), (656, 2960), (657, 2983), (560, 2981))
ps('asfalto', (628, 3118.2), (703, 3114.4), (705.6, 3156), (689, 3157), (688.6, 3143.4), (627, 3146)); ps('concreto', (632, 3127.4), (671, 3125.6), (671.6, 3139.6), (632.6, 3141.4)); ps('concreto', (689, 3094.4), (702.4, 3093.8), (703, 3105.4), (695, 3105.8), (695, 3101.4), (689, 3101.6)); ps('concreto', (637, 3198.6), (667, 3197), (667.6, 3211.4), (637.6, 3212.8)); ps('concreto', (452, 2961.4), (492, 2958.4), (492.6, 2966.4), (452.6, 2969.6))
C('piscina', W0(rect(349.4, 3043, 358.2, 3057, .03))); C('piscina', W0(rect(478.6, 3014.4, 486.6, 3027, .03))); C('piscina', W0(rect(654, 3129.6, 667, 3136.6, .04))); C('piscina', [round(v, 2) for k in range(14) for v in (643.6 + 4 * math.cos(k * math.pi / 7), 3206 + 3.6 * math.sin(k * math.pi / 7))])
VE = '#a9b7a4'; C('cobertizo', (497.4, 2998, 501.6, 3056), w=5, c=VE); C('cobertizo', (458, 3067.6, 506, 3064.4), w=5, c=VE); C('cobertizo', (378, 3022.6, 398, 3021.8), w=7.6)
C('bahia', (415.6, 3104.4, 375, 3105.8), w=5); C('bahia', (fx(2998), 2998.2, fx(3066), 3066), w=5); C('bahia', (424.8, 3062, 425.2, 3098), w=-4.8); C('bahia', (408, 3077.2, 364, 3078.8), w=-4.6); C('bahia', (424, 3060.2, 372, 3062.2), w=4.6); C('bahia', (424, 3034.4, 372, 3036.2), w=-4.6); C('bahia', (540, 3042.8, 551.4, 3042.1), w=-4.8)
for k in range(4): C('bahia', (612 + k * 7.4, 3041.4 - k * .5, 609.6 + k * 7.4, 3007 - k * .5), w=4.6)
C('bahia', (689, 3046, 685.2, 2989), w=4.8); C('bahia', (632, 3117.8, 684, 3115.4), w=-4.6); C('bahia', (684, 3142.6, 632, 3145), w=-4.6)
C('bolardos', (375, 3111.6, 415, 3110.2), w=5.2); C('bolardos', (fx(2998) + 5.7, 2998.2, fx(3066) + 5.7, 3066), n=1, w=5.2); C('marco', (425.9, 3103.5, 416.3, 3103.8), n=1, h=3.75, w=.85); C('marco', (509.3, 2984.6, 509.55, 2994.4), n=1, h=3.1, w=.5, c=LR); C('marco', (695.6, 3105.9, 701.5, 3105.5), n=1, h=4.1, w=.7, c='#c2272b'); C('letrero', (688.9, 3098.95, 694, 3098.7), h=1.2, c='#a9a8a3')
ps('concreto', (669.6, 3214.3), (691.6, 3213.6), (692, 3239.6), (670.4, 3241.6)); C('bahia', (679, 3215.4, 691, 3215), w=4.8); C('bahia', (691.4, 3219.6, 691.8, 3238), w=4.8); C('marco', (678.9, 3213.9, 672.9, 3214.1), n=1, h=3.3, w=.45, c='L#b57a5e'); C('bolardos', (679, 3240.4, 691.6, 3239.3), w=5); C('flecha', (676, 3235, 675.8, 3229))
C('resalto', (510.9, 2985.6, 511.2, 2991.6)); C('flecha', (516.6, 2990.4, 512.4, 2990.6)); C('pare', (559, 3094.6, 563, 3094.3)); C('resalto', (417.4, 3105, 425, 3104.8)); C('bordillo', (510, 2984.6, 517.4, 2984.3)); C('sombrilla', (412.6, 3105.4), c='#2f8fd0')
C('mata', (428, 2963.6, 441, 2962.6, 449, 2966)); C('mata', (494, 2964.4, 505, 2963.4)); C('mata', (415, 2967.4, 425, 2972)); C('mata', (685, 3096.2, 694, 3095.8))
for p in ((462, 2967.6, 464, 2967.45), (474, 2966.6, 476, 2966.45), (484, 2965.8, 486, 2965.65), (395, 2972.4, 397, 2972.3), (371, 3168, 372, 3166.2), (381, 3151, 383, 3149.8), (468, 3176.6, 469.6, 3175.4), (500, 3129.2, 502, 3129.4)): C('banca', p)
C('paradero', (351.6, 3206, 351.1, 3200.4)); C('juegos', (505, 3190, 506.4, 3189.9)); C('resorte', (501.4, 3186.6)); C('resorte', (509, 3194)); ps('concreto', (497, 3182), (513, 3181), (513.8, 3197), (497.8, 3198))
# Calle 25: parqueadero de los locales, jardineras y piso de la obra con su campamento
ps('asfalto', (721.3, 3100.6), (727.4, 3100.4), (729.4, 3163.4), (708.4, 3163.8), (708.6, 3151.6), (723, 3151.1)); ps('adopasto', (727.4, 3104), (730.2, 3103.9), (732.4, 3158), (729.3, 3158.2))
ps('concreto', (704.8, 3097.9), (721.6, 3096.6), (722, 3100.9), (705, 3101.6)); ps('cesped', (722, 3095.6), (729.4, 3095.3), (730.2, 3103.9), (722.2, 3100.2)); ps('cesped', (727.9, 3137), (731.2, 3136.9), (731.4, 3141.4), (728.1, 3141.5)); ps('cesped', (725.6, 3158.4), (732.2, 3158.1), (732.4, 3163.2), (725.8, 3163.4))
C('bahia', (722.5, 3104, 724, 3149.6), w=4.8); C('bahia', (724.6, 3163, 709.4, 3163.6), w=4.8); C('cebra', (712, 3154.6, 716, 3154.5), w=2.2, c='#2f7fc4')
for q in ((722.2, 3095.9, 729.2, 3095.6, 730, 3103.6), (722.3, 3100, 729.6, 3103.4), (728, 3137.1, 731, 3137, 731.2, 3141.2, 728.2, 3141.3, 728, 3137.1), (725.8, 3158.6, 732, 3158.3, 732.2, 3163, 726, 3163.2, 725.8, 3158.6), (709, 3097.4, 720, 3096.8)): C('mata', q)
ps('asfalto', (690, 3047.6), (686, 2986), (697, 2985.4), (700.6, 3046.8)); ps('tierra', (643.6, 3054), (668, 3051.6), (700.8, 3048), (697.4, 2990), (708.8, 2990), (713, 3040), (715, 3084.6), (643.6, 3088.6))
C('bahia', (697.2, 2990, 700, 3040), w=-4.6)
for a, b, w_, h_, c_ in (((660, 3080), (690, 3078.6), 5.2, 3, '#c9ccca'), ((647.4, 3083), (652, 3082.8), 4, 2.7, '#d5d6d2'), ((650, 3069.4), (682.4, 3064.8), 5.6, 3, '#bfc2c0'), ((697, 3080.4), (705.6, 3080), 3.2, 2.6, '#d9dad6'), ((703, 3067), (711, 3067.4), 2.5, 2.6, '#d9dad6'), ((703, 3071), (711.4, 3071.4), 2.5, 2.6, '#9fb0b8'), ((702.6, 3050.6), (709.6, 3050.8), 3, 2.6, '#d9dad6'), ((702.6, 3042), (708.4, 3042.2), 3, 2.6, '#2f6f9f'), ((701.6, 3031), (709, 3031.3), 2.6, 2.6, '#c8642c')): C('conte', (*a, *b), w=w_, h=h_, c=c_)
for p in ((400, 2972), (440, 2970), (480, 2963), (430, 3196), (376, 3176), (478, 3158), (566, 3166), (590, 3140), (584, 3200)): C('poste', p, h=9)
for p in ((478, 3034), (492, 3012), (474, 3008), (380, 3080.4), (400, 3074.6)): C('globo', p)
for c in CO:
    if c['t'] in ('piso', 'piscina') and not Polygon(par(c['p'])).exterior.is_ccw: c['p'] = W0(par(c['p'])[::-1])
LE = {'Castilla Grande', 'Balcones del Limonar III', 'Fundación Valle del Lili - Sede Limonar'}; D['let'] = [l for l in D['let'] if not (l[1] in LE and dentro(l[3], l[4]))]
X['por'] = [p for p in X['por'] if not any(math.dist(p[:2], q) < 1.5 for q in ((698.61, 3105.35), (551.52, 2967.52), (668.05, 3221.55)))]
# ---------- Pisos del mapa: separador de la Carrera 70, jardin de la clinica y pasto donde los datos ponian asfalto
def piso(zona, quita, pon_):
    for k, c in D['ch'].items():
        i, j = map(int, k.split(',')); T = D['t']; z = zona.intersection(box(i * T, j * T, i * T + T, j * T + T))
        if z.is_empty: continue
        for n in (*quita, *([pon_] if pon_ else [])):
            if n == pon_ and n not in c['s']: c['s'][n] = []
            if not c['s'].get(n) and n != pon_: continue
            g = unary_union([Polygon(mt(r[0]), [mt(h) for h in r[1:]]).buffer(0) for r in c['s'][n]]); g = g.union(z) if n == pon_ else g.difference(z); c['s'][n] = [[cm(p.exterior.coords[:-1])] + [cm(h.coords[:-1]) for h in p.interiors] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .05]
bu = lambda pts, w: LineString(pts).buffer(w, cap_style=2); K70n = [(364, 2960), (376, 2959), (400, 2957), (422, 2955), (493, 2950), (544, 2946), (553, 2945), (574, 2943), (646, 2938)]
sep = Polygon([p for p in K70n] + K70s[:4][::-1]).intersection(box(386, 2900, 634, 2980)).difference(bu(K70n, 4.7)).difference(bu(K70s, 4.7)); sep = max(getattr(sep, 'geoms', [sep]), key=lambda p: p.area); piso(sep, ('asfalto', 'concreto', 'anden'), 'separador')
JAR = Polygon([(532.6, 3056.2), (555.4, 3054.8), (558.6, 3098.2), (534.6, 3100.6)]).difference(bu(C18, 5)).difference(bu(K69e, 5)).difference(bu([(552, 2968), (552, 2979), (561, 3100)], 2.6)); piso(JAR, ('asfalto', 'concreto', 'patio'), None)
for c in CO:
    if c['t'] in ('piso', 'piscina'): piso(Polygon(par(c['p'])).buffer(2.2 if c['t'] == 'piscina' else .1), (), 'sendero' if c.get('c') == 'concreto' else 'patio') # sendero: ahi no crece pasto aunque la zona sea parque
    elif c['t'] == 'cobertizo': piso(LineString([c['p'][:2], c['p'][2:]]).buffer(c['w'] / 2, cap_style=2), (), 'patio')
for i in (bN, bS, bP, cP, hS, hP, hC, sC): piso(PO[i].buffer(1.6, join_style=2), (), 'patio')
# ---------- Arboles: por donde la vista aerea los muestra; cada pie exacto es aproximado
OCUPA = prep(unary_union([Polygon(par(c['p'])).buffer(.8) for c in CO if c['t'] in ('piso', 'piscina')] + [LineString([c['p'][:2], c['p'][2:]]).buffer(c['w'] / 2 + .5) for c in CO if c['t'] == 'cobertizo'] + [LineString([g['p'][:2], g['p'][2:]]).buffer(4) for g in G] + [LineString(par(c['p'])).buffer(5.5) for c in CO if c['t'] == 'conte'] + [LineString(par(q['p'])).buffer(.7) for q in Q]))
VIAS = prep(unary_union([LineString(par(v[3])).buffer(v[2] / 2 + .4) for v in D['via'] if len(v[3]) > 3 and any(X0 - 60 < v[3][k] < X1 + 60 and Y0 - 90 < v[3][k + 1] < Y1 + 60 for k in range(0, len(v[3]), 2))] + [Polygon(mt(r[0])).buffer(.3) for c in D['ch'].values() for r in c['s'].get('sendero') or [] if 280 < r[0][0] / 100 < 790 and 2800 < r[0][1] / 100 < 3240]).difference(sep))
D['arb'] = [a for a in D['arb'] if not (X0 <= a[0] <= 740 and Y0 <= a[1] <= Y1 and (OCUPA.contains(Point(a[:2])) or solido.contains(Point(a[:2]))))]; REJ = {}
for a in D['arb']: REJ.setdefault((a[0] // 12, a[1] // 12), []).append(a)
def cercano(x, y, r): return any(math.dist(a[:2], (x, y)) < r for i in (-1, 0, 1) for j in (-1, 0, 1) for a in REJ.get((x // 12 + i, y // 12 + j), []))
def arbol(x, y, t, ya=False, r=3):
    if not ya and (OCUPA.contains(Point(x, y)) or VIAS.contains(Point(x, y))) or solido.contains(Point(x, y)) or cercano(x, y, r): return
    a = [round(x, 1), round(y, 1), t, 1]; D['arb'].append(a); REJ.setdefault((a[0] // 12, a[1] // 12), []).append(a)
rnd = random.Random(19)
def bosque(p, paso, tipos='mma'):
    p = Polygon(p); a, b, c, d = p.bounds
    for k in range(int((c - a) / paso) + 1):
        for j in range(int((d - b) / paso) + 1):
            x, y = a + (k + rnd.uniform(.15, .85)) * paso, b + (j + rnd.uniform(.15, .85)) * paso; t = rnd.choice(tipos)
            if p.contains(Point(x, y)): arbol(x, y, t, r=paso * .62)
def fila(a, b, paso, t, ya=True):
    n = max(1, int(math.dist(a, b) // paso))
    for k in range(n): u = (k + .5) / n; arbol(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, t, ya)
g = LineString([(388, 2950.2), (493, 2942.2), (560, 2937), (630, 2931.6)])
for k in range(int(g.length // 12)): p = g.interpolate(6 + k * 12); arbol(p.x, p.y, 'a' if k % 3 else 'p', True) if sep.contains(p) else None
fila((fx(3000) - 1.7, 3000), (fx(3066) - 1.7, 3066), 5.6, 'b'); fila((431, 3068), (427.9, 3058), 5, 'm'); fila((434, 3100.6), (512, 3098), 9, 'p')
bosque([(342, 2905), (556, 2888), (560, 2822), (334, 2822)], 7.6, 'mmmo'); bosque([(341, 2924), (556, 2906), (556, 2888), (342, 2900)], 6.6, 'mmma'); bosque([(560, 2906), (650, 2899), (668, 2892), (664, 2884), (560, 2894)], 7.5, 'ma') # monte cerrado y el borde arbolado del potrero
bosque([(360, 3127), (527, 3112), (534, 3200), (533, 3222), (430, 3222), (360, 3222)], 11, 'mma'); bosque([(448, 3112), (528, 3108), (534, 3190), (482, 3222), (440, 3222)], 11, 'mmb'); bosque([(541, 3106), (620, 3100), (624, 3236), (548, 3236)], 10.5, 'mma')
bosque([(531.6, 3057), (553, 3056), (556, 3094), (535, 3097)], 9.4, 'mma'); bosque([(529, 2966), (548, 2958), (549, 3000), (551, 3040), (531, 3041)], 9, 'mmo'); bosque([(558, 2955), (700, 2962), (702, 3000), (690, 3080), (694, 3040), (690, 2986), (660, 2980), (557, 2978)], 9, 'mma')
bosque([(352, 2990.6), (424, 2988), (428, 2976), (424, 2964), (380, 2966), (352, 2978)], 8.5, 'mma'); bosque([(430, 2974), (504, 2970.6), (508, 2960), (440, 2963)], 9, 'mma'); bosque([(464, 3000), (495, 2998), (497, 3056), (466, 3057)], 10.5, 'mmp'); bosque([(462, 2978), (498, 2976), (496, 2998), (464, 3000)], 9, 'mma')
for a, b, t in (((346.5, 2996), (348.5, 3040), 'a'), ((341.3, 3000), (347, 3088), 'm'), ((645, 2947.6), (676, 2951), 'p'), ((352, 3122), (366, 3126), 'a'), ((347.6, 3062), (349.6, 3092), 'a'), ((627, 3099.2), (686, 3096.6), 'p'), ((726.4, 3170), (728, 3228), 'p')): fila(a, b, 7.5, t, False)
# Calle 25: arboles por fuera y por dentro de la valla de la clinica, palmas de los locales y el separador con la Autopista
bosque([(713, 2990), (722.6, 2990), (726, 3034), (729, 3082), (717, 3084), (714.4, 3040)], 6.4, 'mmao'); bosque([(700, 2972), (709, 2990), (697, 2986), (690, 2966)], 7, 'mmp'); arbol(692, 3074.6, 'm', True)
for x, y, t in ((726.6, 3098.4, 'm'), (724.4, 3097.6, 'p'), (729.8, 3139.2, 'p'), (729.2, 3160.8, 'p'), (716, 3097, 'p'), (711, 3097.3, 'p'), (664, 3090.2, 'p'), (680, 3089.5, 'p'), (700, 3088.4, 'p')): arbol(x, y, t, True, 2)
bosque([(738.5, 3012), (744, 3008), (751, 3080), (757, 3140), (760, 3205), (742, 3205), (737.5, 3090)], 7.4, 'mmma'); bosque([(700, 2922), (722, 2922), (731, 2984), (716, 2966), (698, 2950)], 8, 'mmma')
# ---------- Salida
N_ = [['Condominio Hacienda Real', 'conjunto_residencial', 697, 3098, '']]; D['neg'] = [n for n in D['neg'] if n[0] not in {q[0] for q in N_}] + N_
F = [f for f in F if not (f['tipo'] == 'cuadra' and any(PO[i].contains(Point(f['p'])) for i in E))]
for i in sorted(E, key=lambda i: i == hL):
    p = PO[i].representative_point(); s = E[i]; p = PO[hL].difference(PO[hE]).representative_point() if i == hL else p; F.append(dict(nombre=s['nombre'], p=[round(p.x, 1), round(p.y, 1)], tipo='cuadra', lad=False, color=s['muro'].lstrip('L'), alto=s['alto'], foto=[dict(archivo='Estilo descrito a ojo desde la calle', autor='', licencia='solo referencia visual', fecha='2013-2026')]))
w = lambda n, o: (R / n).write_text(json.dumps(o, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
K['0,0']['ed']['8404']['culata'] = '#e3dfd4' # mismo conjunto, mitad norte: sus culatas son blancas
N_ = [['StartFit', 'gimnasio', 722, 3126, ''], ['Kuty', 'panaderia', 722.8, 3140, ''], ['IPUC', 'iglesia', 721.6, 3106, '']]; D['neg'] = [n for n in D['neg'] if n[0] not in {q[0] for q in N_} or not (700 < n[2] < 740)] + N_
f_ = lambda y0, y1: [round(722.35 + .034 * (y0 - 3101), 2), y0, round(722.35 + .034 * (y1 - 3101), 2), y1]
TX += [dict(s='IPUC', p=f_(3104, 3109), h=[3.16, 3.84], f='', c='#f2f2ee', a=1), dict(s='START FIT', p=f_(3124, 3130), h=[3.16, 3.84], f='#5d1c22', c='#f2f2ee', a=1), dict(s='KUTY', p=f_(3138.4, 3142), h=[3.16, 3.84], f='#2a1715', c='#f2f2ee', a=1)]
K['0,-1'] = dict(ed={str(i): {k: v for k, v in s.items() if k not in ('nombre', 'alto')} for i, s in E.items()}, cercas=Q, portones=G, textos=TX, cosas=CO, centros={str(i): [round(v, 2) for v in CE[i]] for i in E}); w('cuadras.json', K); w('mundo.json', D); w('extras.json', X); (R / 'fachadas.json').write_text(json.dumps(F, ensure_ascii=False, indent=1), encoding='utf8')
m = Counter()
for q in Q: m[q['t']] += round(LineString(par(q['p'])).length)
print(len(E), 'edificios', dict(Counter(s['t'] for s in E.values())), 'cercas m', dict(m), 'separador', round(sep.area), 'arboles', len(D['arb']), {i: E[i]['l'] for i in E})
