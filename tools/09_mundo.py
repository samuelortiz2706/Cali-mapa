"""data/mapa.json + negocios.json -> juego/src/datos/mundo.json: superficies sin solapes por chunk, fachadas y letreros."""
import collections, math, random, statistics
import numpy as np
from shapely import STRtree, prepare
from shapely.geometry import Point, box
from shapely.geometry.polygon import orient
from comun import *
M = json.loads((DATA / 'mapa.json').read_text(encoding='utf8')); N = json.loads((DATA / 'negocios.json').read_text(encoding='utf8'))
import shapely
from shapely.geometry.base import BaseGeometry
# precision fija de 1 cm: evita uniones y restas degeneradas
solo = lambda g: g if g.geom_type in ('Polygon', 'MultiPolygon') else MultiPolygon(partes(g))
def _dif(a, b):
    if a.geom_type in ('LineString', 'MultiLineString'): return shapely.difference(a, b)
    return solo(shapely.difference(solo(a), solo(b), grid_size=.01))
BaseGeometry.difference = _dif
unary_union = lambda l: shapely.union_all(list(l), grid_size=.01)
from niveles import niveles
T = 200; random.seed(66)
pp = lambda r: list(zip(r[::2], r[1::2]))
Z = Polygon(pp(M['zona'])); prepare(Z)
PR = {'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'unclassified', 'living_street'}
base = lambda v: v['t'].replace('_link', '')
alt, sube, cortes = niveles(M['vias'])
V = [v for v in M['vias'] if not (v.get('tu') and v['tu'] != 'building_passage' and v.get('ly', -1) < 0)]
for v in V: v['g'] = LineString(pp(v['p']))
# ---------- niveles ----------
elev = [v for v in V if any(alt.get(n, 0) > .02 for n in v['nd'])]
print('puentes que suben', len(sube), 'vias con rampa', len(elev), 'altura maxima', max(alt.values()), 'cruces malos', cortes)
# ---------- superficies ----------
ide = {id(v) for v in elev}; planas = [v for v in V if id(v) not in ide]
def cinta(v, extra=0): return v['g'].buffer(v['a'] / 2 + extra, cap_style='round', quad_segs=6)
CONC = {'concrete', 'concrete:plates', 'concrete:lanes', 'paving_stones', 'sett', 'cobblestone', 'bricks'}
TIE = {'unpaved', 'ground', 'dirt', 'gravel', 'earth', 'compacted', 'fine_gravel', 'grass', 'sand'}
clase = lambda v: 'concreto' if v.get('sf') in CONC else 'tierra' if v.get('sf') in TIE else 'asfalto'
motp = [v for v in planas if base(v) in PR or v['t'] == 'service']; peat = [v for v in planas if v not in motp and v['t'] not in ('track', 'bridleway')] + [v for v in planas if v['t'] in ('track', 'bridleway')]
for v in motp: v['cin'] = cinta(v)
tv = STRtree([v['cin'] for v in motp]); tp = STRtree([v['g'] for v in peat])
Ed = [Polygon(pp(e['r'][0]), [pp(r) for r in e['r'][1:]]) for e in M['edificios']]; Ed = [g if g.is_valid else g.buffer(0) for g in Ed]; te = STRtree(Ed)
Ar = [(Polygon(pp(a['r'][0]), [pp(r) for r in a['r'][1:]]).buffer(0), a) for a in M['areas']]; ta = STRtree([a[0] for a in Ar])
AGL = [(LineString(pp(l['p'])).buffer((l.get('a') or {'rio': 12, 'quebrada': 5, 'canal': 4}[l['t']]) / 2, cap_style='flat'), l) for l in M['lineas'] if l['t'] in ('rio', 'quebrada', 'canal') and not l.get('tu')]
SUELO = {'bosque': 'bosque', 'matorral': 'bosque', 'pasto': 'pasto', 'parque': 'pasto', 'golf': 'pasto', 'humedal': 'pasto', 'cultivo': 'pasto', 'juegos': 'arena', 'arena': 'arena', 'cancha': 'cancha', 'piscina': 'piscina', 'pista': 'pista', 'plaza': 'plaza', 'parqueadero': 'parqueo', 'obra': 'tierra', 'agua': 'agua', 'separador': 'separador'}
def ani(g, m=.3):
    o = []
    for q in partes(g):
        if q.area < m: continue
        q = orient(q.simplify(.04), 1.0)
        if q.is_empty or q.area < m: continue
        o.append([[round(c * 100) for p in r.coords[:-1] for c in p[:2]] for r in [q.exterior, *q.interiors] if r is q.exterior or Polygon(r).area > .2])
    return o
# las vias que salen del limite llevan su suelo y un borde, para que no queden lineas pintadas sobre pasto
Zs = unary_union([Z] + [v['g'].buffer(v['a'] / 2 + 6) for v in V if not Z.contains(v['g'])]); prepare(Zs)
a0, b0, a1, b1 = Zs.bounds; ch = {}
cen = collections.Counter(); arb, luz = [], []
sep_tot = []
def bloque(i, j):
    rnd = random.Random(i * 1009 + j); arb = []; cen = collections.Counter()
    if True:
        B = box(i * T, j * T, i * T + T, j * T + T); L = B.intersection(Zs)
        if L.is_empty: return None
        W = B.buffer(30); vs = [motp[k] for k in tv.query(W, 'intersects')]; S = collections.defaultdict(list)
        por = {c: unary_union([v['cin'] for v in vs if clase(v) == c]) for c in ('asfalto', 'concreto', 'tierra')}
        todo = unary_union(list(por.values())); r = todo.buffer(3).buffer(-3)  # radio de giro en las esquinas
        esq = r.difference(todo); asf = por['asfalto'].union(esq); con = por['concreto'].difference(asf); tie = por['tierra'].difference(asf).difference(con); cal = r
        calle = [v for v in vs if base(v) in PR]
        ed = unary_union([Ed[k] for k in te.query(W, 'intersects')])
        princ = unary_union([v['cin'] for v in calle if base(v) in ('trunk', 'primary', 'secondary', 'tertiary')])
        sep = princ.buffer(7).buffer(-7.05).difference(cal).difference(ed).buffer(-.25).buffer(.25)  # hueco real entre calzadas paralelas
        ac = unary_union([v['g'].buffer(v['a'] / 2 + (2.6 if base(v) in ('secondary', 'primary', 'tertiary') else 1.9), quad_segs=6) for v in calle if base(v) != 'trunk'])
        agua = unary_union([g for g, l in AGL] + [Ar[k][0] for k in ta.query(W, 'intersects') if Ar[k][1]['t'] == 'agua']).intersection(W).difference(cal)
        ac = ac.difference(cal).difference(ed.buffer(.05)).difference(sep).difference(agua).buffer(-.2).buffer(.2)
        pe = unary_union([v['g'].buffer(v['a'] / 2, cap_style='flat') for v in (peat[k] for k in tp.query(W, 'intersects'))]).difference(cal).difference(ac).difference(ed).difference(sep) if len(peat) else Polygon()
        for g, t in ((asf, 'asfalto'), (con, 'concreto'), (tie, 'tierra'), (ac, 'anden'), (sep, 'separador'), (pe, 'sendero'), (ed.buffer(4.5, quad_segs=2).difference(cal).difference(ac).difference(sep).difference(agua), 'patio'), (agua.difference(ac), 'agua')):
            S[t] += ani(g.intersection(L)); cen[t] += g.intersection(L).area
        ars = []
        for k in ta.query(L, 'intersects'):
            g, a = Ar[k]; t = SUELO.get(a['t'])
            if t and t != 'agua':
                q = ani(g.intersection(L).difference(agua))
                if q: ars.append([k, t, q])
        ars.sort(key=lambda q: q[0])  # de mayor a menor area
        res = dict(s=dict(S), a=[q[1:] for q in ars], e=[], v=[])
        # arboles por regla (OSM casi no los trae): parques, bosques, separadores y andenes
        libre = L.difference(unary_union([cal, ed.buffer(1.5), agua, pe.buffer(.6)])); prepare(libre)
        no = unary_union([Ar[k][0].buffer(1) for k in ta.query(W, 'intersects') if Ar[k][1]['t'] in ('cancha', 'pista', 'piscina', 'juegos', 'parqueadero')])
        def siembra(g, dens, tipo, sep_min=3.5):
            g = g.intersection(libre).difference(no)
            if g.is_empty or g.area < 4: return
            x0, y0, x1, y1 = g.bounds; prepare(g); n = int(g.area * dens); q = []
            for _ in range(n * 12):
                if len(q) >= n: break
                p = (rnd.uniform(x0, x1), rnd.uniform(y0, y1))
                if all(math.dist(p, o) > sep_min for o in q) and g.contains(Point(p)): q.append(p)
            for p in q: arb.append((round(p[0], 1), round(p[1], 1), tipo, 1))
        for k in ta.query(L, 'intersects'):
            g, a = Ar[k]; d = {'bosque': .012, 'matorral': .006, 'parque': .0035, 'golf': .0018, 'humedal': .004, 'universidad': .0016, 'residencial': .0012, 'colegio': .001}.get(a['t'])
            if d: siembra(g.intersection(L), d, 'm')
        for l in partes(sep.intersection(L)):
            if l.area > 8: siembra(l.buffer(-.4), .012, 's', 8)
        siembra(ac.intersection(L).buffer(-.55), .009, 'a', 9)
    return f'{i},{j}', res, arb, cen
import concurrent.futures as cf
with cf.ThreadPoolExecutor(10) as ex:
    for q in ex.map(lambda k: bloque(*k), [(i, j) for i in range(int(a0 // T), int(a1 // T) + 1) for j in range(int(b0 // T), int(b1 // T) + 1)]):
        if q: ch[q[0]] = q[1]; arb += q[2]; cen.update(q[3])
# ---------- marcas viales ----------
gr = collections.defaultdict(list)
for v in motp:
    if base(v) not in PR: continue
    for k, n in enumerate(v['nd']): gr[n] += [v] * (1 if k in (0, len(v['nd']) - 1) else 2)
pos = {n: p for v in V for n, p in zip(v['nd'], pp(v['p']))}
cru = [Point(pos[n]).buffer(max(v['a'] for v in l) / 2 + 2.2) for n, l in gr.items() if len(l) >= 3]; tc = STRtree(cru)
def lin(g, tipo, an):
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'LineString' or q.length < 2: continue
        # se reparte por chunks
        i0, j0, i1, j1 = [int(c // T) for c in q.bounds]
        for i in range(i0, i1 + 1):
            for j in range(j0, j1 + 1):
                c = ch.get(f'{i},{j}')
                if c is None: continue
                w = q.intersection(box(i * T, j * T, i * T + T, j * T + T))
                for s in getattr(w, 'geoms', [w]):
                    if s.geom_type == 'LineString' and s.length > .5: c['v'].append([tipo, round(an * 100), round(h(s) if callable(h) else 0), [round(z * 100) for p in s.coords for z in p]])
h = lambda s: 0
for v in motp:
    b = base(v)
    if b not in PR or v['t'] == 'living_street' or 'c' not in v: continue
    g = v['g']; tap = [cru[k] for k in tc.query(g, 'intersects')]; 
    if tap: 
        g = g.difference(unary_union(tap))
    if g.is_empty: continue
    n = v['c']; w = v['a']; car = w / n
    for q in getattr(g, 'geoms', [g]):
        if q.length < 4: continue
        for k in range(1, n):
            o = -w / 2 + k * car
            z = q.offset_curve(o) if abs(o) > .01 else q
            if z.is_empty: continue
            medio = not v.get('u') and k == n / 2
            if b == 'residential' and v.get('ce') and not medio: continue
            lin(z, 'a' if medio and b != 'residential' else 'd' if not medio else 'm', .12)
        if b in ('trunk', 'primary', 'secondary'):
            for s in (-1, 1): lin(q.offset_curve(s * (w / 2 - .3)), 'b', .12)
# pasos peatonales reales de OSM
for p in M['puntos']:
    if p['t'] not in ('cruce_peatonal', 'cruce_semaforo', 'semaforo'): continue
    vv = [v for v in gr.get(p['id'], [])]
    if not vv: continue
    v = vv[0]; k = v['nd'].index(p['id']); q = pp(v['p']); a, b = q[max(0, k - 1)], q[min(len(q) - 1, k + 1)]; d = math.dist(a, b) or 1
    p['ux'], p['uy'], p['w'] = round((b[0] - a[0]) / d, 3), round((b[1] - a[1]) / d, 3), v['a']; p['u'] = v.get('u', 0)
    c = ch.get(f"{int(p['p'][0] // T)},{int(p['p'][1] // T)}")
    if c is not None and p['t'] != 'semaforo': c['v'].append(['z', round(v['a'] * 100), 0, [round(p['p'][0] * 100), round(p['p'][1] * 100), round(p['ux'] * 1000), round(p['uy'] * 1000)]])
# postes de luz por regla en vias principales y residenciales
tcal = STRtree([v['cin'] for v in motp])
for v in motp:
    b = base(v)
    if b not in PR or v['t'].endswith('_link') or v['g'].length < 12: continue
    paso = 32 if b != 'residential' else 38
    for k in range(int(v['g'].length // paso) + 1):
        s = min(v['g'].length - .1, paso / 2 + k * paso); a, c = v['g'].interpolate(max(0, s - .5)), v['g'].interpolate(min(v['g'].length, s + .5)); d = a.distance(c) or 1
        ux, uy = (c.x - a.x) / d, (c.y - a.y) / d; o = v['a'] / 2 + .6; x, y = (a.x + c.x) / 2 + uy * o, (a.y + c.y) / 2 - ux * o; P_ = Point(x, y)
        if Z.contains(P_) and not len(tcal.query(P_, 'intersects')) and not len(te.query(P_, 'intersects')): luz.append([round(x, 2), round(y, 2), round(-uy, 3), round(ux, 3)])
# ---------- edificios ----------
ejes = [v for v in motp if base(v) in PR]; tj = STRtree([v['g'] for v in ejes]); tacc = STRtree([v['g'] for v in motp])
eds = []
def frente(k):
    """Arista del edificio que da a la calle: la mas cercana y mejor orientada."""
    r = pp(orient(Ed[k], 1.0).exterior.coords.__array__()[:, :2].ravel().tolist()) if Ed[k].geom_type == 'Polygon' else None
    if not r: return None
    best = None
    for (x0, y0), (x1, y1) in zip(r, r[1:]):
        l = math.dist((x0, y0), (x1, y1))
        if l < 2.5: continue
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; nx, ny = (y1 - y0) / l, -(x1 - x0) / l; p = Point(mx + nx * .1, my + ny * .1)
        q = ejes[tj.nearest(p)]['g']; c = q.interpolate(q.project(p)); d = p.distance(c) or .1; co = (nx * (c.x - mx) + ny * (c.y - my)) / d
        s = d + 25 * (1 - co) - min(l, 12) * .4
        if best is None or s < best[0]: best = (s, x0, y0, x1, y1, nx, ny, l, d)
    return best
fr = {}
for k, e in enumerate(M['edificios']):
    g = Ed[k]; q = max(partes(g), key=lambda a: a.area); q = orient(q, 1.0); c = q.centroid; f = frente(k); fr[k] = f
    rr = [[round(z * 100) for p in r.coords[:-1] for z in p] for r in [q.exterior, *q.interiors]]; fi = -1
    if f:
        ce = [(round(f[1] * 100), round(f[2] * 100))]; ex = list(zip(rr[0][::2], rr[0][1::2])); fi = min(range(len(ex)), key=lambda i: math.dist(ex[i], ce[0]))
    key = f'{int(c.x // T)},{int(c.y // T)}'
    if key in ch: ch[key]['e'].append(k)
    eds.append([rr, round(e['h'] * 10), e['u'], fi, round(e.get('mn', 0) * 10), round(f[8]) if f else 99])
# ---------- letreros ----------
let = []; usados = collections.defaultdict(list); direc = collections.defaultdict(list); LIBRE = {'conjunto_residencial', 'parque', 'universidad', 'colegio', 'gasolinera', 'deporte', 'centro_comercial', 'iglesia'}
cxy = {}
for n in N:
    if n.get('centro_comercial'): direc[n['centro_comercial']].append([n['nombre'], n['categoria']]); continue
    p = Point(n['x'], n['y']); k = int(te.nearest(p)); d = Ed[k].distance(p)
    if n['categoria'] in LIBRE or d > 35 or not fr.get(k):
        via = ejes[tj.nearest(p)]; g = via['g']; c = g.interpolate(g.project(p)); dd = p.distance(c) or .1; o = min(dd, via['a'] / 2 + 3.2); x, y = c.x + (p.x - c.x) / dd * o, c.y + (p.y - c.y) / dd * o
        if dd > 90: x, y = p.x, p.y  # lejos de la calle: se queda en su punto
        if len(te.query(Point(x, y), 'intersects')): x, y = c.x + (p.x - c.x) / dd * (via['a'] / 2 + 1), c.y + (p.y - c.y) / dd * (via['a'] / 2 + 1)
        for _ in range(12):
            if all(math.dist((x, y), o_) > 2.6 for o_ in cxy.get('t', [])): break
            ux, uy = -(p.y - c.y) / dd, (p.x - c.x) / dd; x += ux * 2.8; y += uy * 2.8
        cxy.setdefault('t', []).append((x, y))
        let.append(['t', n['nombre'], n['categoria'], round(x, 2), round(y, 2), round((c.x - p.x) / dd, 3), round((c.y - p.y) / dd, 3), 300, 0])
    else: usados[k].append(n)
for k, l in usados.items():
    s, x0, y0, x1, y1, nx, ny, L_, d = fr[k]; hmax = M['edificios'][k]['h']; ux, uy = (x1 - x0) / L_, (y1 - y0) / L_
    l.sort(key=lambda n: (n['x'] - x0) * ux + (n['y'] - y0) * uy); cap = max(1, int(L_ // 4)); pisos = max(1, int(hmax // 3))
    nf = min(pisos, math.ceil(len(l) / cap)); por = math.ceil(len(l) / nf)
    for i, n in enumerate(l):
        f, c = divmod(i, por); en = min(por, len(l) - f * por); an = L_ / en; t = (c + .5) * an
        if en == 1 and L_ > 9: t = min(max((n['x'] - x0) * ux + (n['y'] - y0) * uy, 4), L_ - 4); an = 8
        let.append(['f', n['nombre'], n['categoria'], round(x0 + ux * t, 2), round(y0 + uy * t, 2), round(nx, 3), round(ny, 3), round(min(an - .3, 7) * 100), f])
rp = [a for a in let if a[0] == 't']
print('letreros', collections.Counter(a[0] for a in let), 'en directorio', sum(map(len, direc.values())), {k: round(v) for k, v in cen.items()}, 'arboles regla', len(arb), 'postes', len(luz))
nal = {n['nombre']: n for n in N}
dirs = []
for mn, l in direc.items():
    t = next((a for a in let if a[1] == mn), None)
    if t: dirs.append([mn, t[3], t[4], t[5], t[6], [a[0] for a in sorted(l)]])
for p in M['puntos']:
    if p['t'] == 'arbol': arb.append((round(p['p'][0], 1), round(p['p'][1], 1), 'o', 0))
for l in M['lineas']:
    if l['t'] == 'arboles':
        g = LineString(pp(l['p']))
        for k in range(int(g.length // 8) + 1): q = g.interpolate(k * 8); arb.append((round(q.x, 1), round(q.y, 1), 'o', 0))
# huellas detectadas por IA (Google/Microsoft) que no parecen edificios: sobre la calzada, o de menos de 25 m2 pegadas a un edificio de OSM
_ed = [Polygon(list(zip(e[0][0][::2], e[0][0][1::2]))).buffer(0) for e in eds]; _t = STRtree(_ed)
_as = [Polygon(list(zip(r[0][::2], r[0][1::2])), [list(zip(q[::2], q[1::2])) for q in r[1:]]).buffer(0) for c in ch.values() for r in c['s'].get('asfalto') or []]; _ta = STRtree(_as)
fuera = []
for i, (e, g) in enumerate(zip(M['edificios'], _ed)):
    if e['f'] == 'OSM' or not g.area: continue
    if sum(_as[k].intersection(g).area for k in _ta.query(g, 'intersects')) > .5 * g.area: fuera.append((i, 'sobre calzada'))
    elif g.area < 25e4 and any(k != i and M['edificios'][k]['f'] == 'OSM' and _ed[k].distance(g) < 120 for k in _t.query(g.buffer(120))): fuera.append((i, 'pegada a edificio de OSM'))
_f = {i for i, _ in fuera}
for c in ch.values(): c['e'] = [i for i in c['e'] if i not in _f]
json.dump([dict(id=M['edificios'][i]['id'], motivo=m, area_m2=round(_ed[i].area / 1e4)) for i, m in fuera], open(RAIZ / 'data/edificios_descartados.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
print('huellas descartadas', collections.Counter(m for _, m in fuera))
# ---------- objetos fuera de la calzada ----------
_vc = [v['g'].buffer(v['a'] / 2) for v in V if base(v) in PR or v['t'] == 'service']; _tv = STRtree(_vc)
libre_de = lambda x, y, r: not len(_tv.query(Point(x, y).buffer(r), 'intersects')) and not len(te.query(Point(x, y).buffer(r), 'intersects'))
_n = len(arb); arb = [a for a in arb if libre_de(a[0], a[1], .35)]; print('arboles quitados de la calzada o de edificios', _n - len(arb)); _sin = collections.Counter()
_vp = [v for v in V if base(v) in PR]; _tp = STRtree([v['g'] for v in _vp])
for p in M['puntos']:
    x, y = p['p']; q = None
    if p['t'] in ('semaforo', 'cruce_semaforo') and 'ux' in p:
        s = -1 if p['u'] < 0 else 1; ux, uy = p['ux'] * s, p['uy'] * s # si el nodo esta en el centro del cruce, el poste retrocede por su via hasta la esquina
        q = min(((b * .5 + o + (3 if l < 0 else 0), [round(x - ux * b + uy * o * l, 2), round(y - uy * b - ux * o * l, 2)]) for b in range(0, 26, 2) for k in range(8) for l in (1, -1) for o in [p['w'] / 2 + .7 + k * .6] if libre_de(x - ux * b + uy * o * l, y - uy * b - ux * o * l, .3)), default=(0, None))[1]
    elif p['t'] == 'paradero':
        v = _vp[_tp.nearest(Point(x, y))]; c = v['g'].interpolate(v['g'].project(Point(x, y))); d = math.dist((c.x, c.y), (x, y)); i = v['g'].project(Point(x, y)); a, b = v['g'].interpolate(max(0, i - 1)), v['g'].interpolate(i + 1); l = math.dist((a.x, a.y), (b.x, b.y)) or 1; nx, ny = (b.y - a.y) / l, -(b.x - a.x) / l # derecha de la via
        if d > .3 and (x - c.x) * nx + (y - c.y) * ny < 0: nx, ny = -nx, -ny
        for k in range(24):
            o = max(d, v['a'] / 2 + 1.7) + k * .4
            if libre_de(c.x + nx * o, c.y + ny * o, 1.25): q = [round(c.x + nx * o, 2), round(c.y + ny * o, 2), round(-nx, 3), round(-ny, 3)]; break
    else: continue
    if q: p['q'] = q
    else: _sin[p['t']] += 1
print('sin lugar libre, no se dibujan', dict(_sin))
D = dict(meta=M['meta'], t=T, zona=M['zona'], ch=ch, ed=eds, let=let, dir=dirs, arb=arb, luz=luz,
    pun=[{k: q for k, q in p.items() if k not in ('id', 'e')} for p in M['puntos'] if p['t'] in ('semaforo', 'cruce_semaforo', 'paradero', 'porteria', 'reductor', 'torre_electrica', 'pare', 'camara', 'banca')],
    mur=[[l['t'], l['p']] for l in M['lineas'] if l['t'] in ('muro', 'reja')], bar=[[b['n'], b['r'][0]] for b in M['barrios']], mio=M['mio'],
    ele=[dict(p=v['p'], h=[round(alt.get(n, 0), 2) for n in v['nd']], a=v['a'], c=v.get('c', 1), u=v.get('u', 0), t=v['t'], b=1 if any(v is q for q in sube) else 0, co=v.get('co', [])) for v in elev],
    pue=[[v['p'], v['a']] for v in planas if 'br' in v],
    via=[[v.get('alt') or v.get('n') or '', v['t'], v['a'], v['p'], v.get('u', 0), v.get('c', 0), v['nd']] for v in V if base(v) in PR or v['t'] == 'service'],
    neg=[[n['nombre'], n['categoria'], n['x'], n['y'], n.get('centro_comercial', '')] for n in N])
for d in D['via']: d[6] = None  # el grafo de trafico se agrega en la fase 6
D['via'] = [d[:6] for d in D['via']]
o = RAIZ / 'juego/src/datos'; o.mkdir(parents=True, exist_ok=True); (o / 'mundo.json').write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
print('MB', (o / 'mundo.json').stat().st_size / 1e6, 'chunks', len(ch), {k: round(len(json.dumps(v)) / 1e6, 2) for k, v in D.items()})
