"""Verificacion de la fase 1. Lee data/mapa.json (lo que usara el juego) y lo compara con el OSM crudo."""
import collections, heapq, math
from pyproj import Geod
from comun import *
G = Geod(ellps='WGS84'); M = json.loads((DATA / 'mapa.json').read_text(encoding='utf8')); els = cargar()
crudo = {}
for e in els:
    if e['type'] == 'way' and e.get('tags', {}).get('highway'):
        for n, g in zip(e['nodes'], e['geometry']): crudo[n] = (g['lat'], g['lon'])
juego, nom, cls, choque = {}, collections.defaultdict(set), collections.Counter(), 0
R = {'trunk': 6, 'primary': 5, 'secondary': 4, 'tertiary': 3, 'residential': 1, 'unclassified': 1}
for v in M['vias']:
    for i, n in enumerate(v['nd']):
        p = (v['p'][2 * i], v['p'][2 * i + 1]); choque = max(choque, math.dist(p, juego.setdefault(n, p)))
        if v['t'] in PRINCIPAL and v.get('n'): nom[n].add(v['n']); cls[n] = max(cls[n], 0) + R.get(v['t'], 0)
def esperado(lat, lon):  # posicion respecto al origen por geodesica, sin usar la proyeccion del juego
    az, _, d = G.inv(LON0, LAT0, lon, lat); return d * math.sin(math.radians(az)), d * math.cos(math.radians(az))
cz = xy(LON0, LAT0); sur, nor = M['meta']['sur'], M['meta']['norte']
cand = [n for n, s in nom.items() if len(s) >= 2]; ctrl, usados = [], set()
for k in range(15):
    a, b = sur + (nor - sur) * k / 15, sur + (nor - sur) * (k + 1) / 15
    c = sorted((n for n in cand if a <= crudo[n][0] < b and frozenset(nom[n]) not in usados), key=lambda n: (-cls[n], n))
    n = c[0]; usados.add(frozenset(nom[n])); la, lo = crudo[n]; x, y = juego[n]; X, Z3 = x, -y  # coordenadas de Three.js
    ex, ey = esperado(la, lo)
    ctrl.append(dict(cruce=' × '.join(sorted(nom[n])), nodo=n, lat=la, lon=lo, x=X, z=Z3, y=y, esperado_x=round(ex, 3), esperado_z=round(-ey, 3), error_m=round(math.hypot(X - ex, -Z3 - ey), 4)))
todos = [math.dist(juego[n], esperado(*crudo[n])) for n in juego]
pares = [abs(math.dist((a['x'], a['y']), (b['x'], b['y'])) - G.inv(a['lon'], a['lat'], b['lon'], b['lat'])[2]) for a, b in zip(ctrl, ctrl[1:])]
# orientacion: norte arriba, este a la derecha
u = {k: next(e for e in els if e['type'] == 'relation' and e['id'] == i) for k, i in dict(hac=9138199, ice=6784907).items()}; ph, pi = poligono(u['hac']), poligono(u['ice'])
bol = [v for v in M['vias'] if v.get('n') == 'Autopista Simón Bolívar']; c13 = [v for v in M['vias'] if v.get('n') == 'Calle 13' and v['t'] == 'secondary']; mx = lambda V: sum(sum(v['p'][::2]) for v in V) / sum(len(v['p']) / 2 for v in V)
ori = dict(icesi_al_sur_de_la_hacienda=pi.centroid.y < ph.centroid.y, simon_bolivar_al_este_de_calle_13=mx(bol) > mx(c13))
# ---------- rutas ----------
giros = collections.defaultdict(list)
for g in M['giros']:
    f = [m[1] for m in g['m'] if m[2] == 'from']; t = [m[1] for m in g['m'] if m[2] == 'to']; via = [m[1] for m in g['m'] if m[2] == 'via' and m[0] == 'n']
    if f and t and via and g['r']: giros[via[0]].append((g['r'][:2], set(f), set(t)))
def grafo_juego():
    A = collections.defaultdict(list)
    for v in M['vias']:
        if v['t'] not in MOTOR or v.get('ac') in ('no', 'private') or v.get('mv') == 'no' or v.get('sv') in ('parking_aisle', 'driveway') or v.get('bw') or v.get('bus') == 'designated' : continue
        for i in range(len(v['nd']) - 1):
            a, b, q = v['nd'][i], v['nd'][i + 1], v['p']; d = math.dist(q[2 * i:2 * i + 2], q[2 * i + 2:2 * i + 4])
            if v.get('u', 0) >= 0: A[a].append((b, d, v['id'], v.get('n')))
            if v.get('u', 0) <= 0: A[b].append((a, d, v['id'], v.get('n')))
    return A
A = grafo_juego()
def ruta(o, d):
    ini = (None, o, None); D = {ini: 0}; P = {}; Q = [(0, 0, ini)]; c = 0
    while Q:
        k, _, s = heapq.heappop(Q)
        if k > D[s]: continue
        if s[1] == d:
            r = [s]
            while s in P: s = P[s]; r.append(s)
            return k, r[::-1]
        for b, w, vid, n in A[s[1]]:
            if b == s[0]: continue
            if s[2] is not None and any((t == 'no' and s[2] in f and vid in to) or (t == 'on' and s[2] in f and vid not in to) for t, f, to in giros.get(s[1], [])): continue
            t = (s[1], b, vid)
            if k + w < D.get(t, 1e18): D[t] = k + w; P[t] = s; c += 1; heapq.heappush(Q, (k + w, c, t))
    return None
def cercano(p, cond): return min((n for n in A if cond(n)), key=lambda n: math.dist(juego[n], p))
from shapely.geometry import Point
c = ph.centroid
o = cercano((c.x, c.y), lambda n: ph.contains(Point(juego[n])) and nom.get(n))
d = min((n for n in nom if 'Calle 18' in nom[n] and 'Carrera 122' in nom[n]), key=lambda n: Point(juego[n]).distance(pi))
nodo_id = {(e['id']): e for e in els if e['type'] == 'way'}
rutas = []
for t, a, b in (('La Hacienda → Icesi', o, d), ('Icesi → La Hacienda', d, o)):
    r = ruta(a, b); assert r, 'NO HAY RUTA ' + t
    L, S_ = r; ns = [s[1] for s in S_]
    geo = sum(G.inv(crudo[p][1], crudo[p][0], crudo[q][1], crudo[q][0])[2] for p, q in zip(ns, ns[1:]))
    hueco = 0  # cada tramo debe existir en la via cruda con nodos consecutivos
    for s in S_[1:]:
        w = nodo_id[s[2]]['nodes']; assert any({w[i], w[i + 1]} == {s[0], s[1]} for i in range(len(w) - 1)), 'tramo que no existe en OSM'
    calles = [];
    for s in S_[1:]:
        n = next((v.get('n') for v in (nodo_id[s[2]]['tags'],) if v), None); n = nodo_id[s[2]]['tags'].get('alt_name') or nodo_id[s[2]]['tags'].get('name') or '(enlace sin nombre)'
        dd = math.dist(juego[s[0]], juego[s[1]])
        if calles and calles[-1][0] == n: calles[-1][1] += dd
        else: calles.append([n, dd])
    rutas.append(dict(ruta=t, metros_juego=round(L, 1), metros_datos=round(geo, 1), diferencia_m=round(abs(L - geo), 2), tramos=len(ns) - 1, por=[f'{n} ({m:.0f} m)' for n, m in calles if m > 60], nodos=ns))
# conectividad de la red vehicular dentro de la zona (sin sentidos)
ad = collections.defaultdict(set)
for v in M['vias']:
    if v['t'] in PRINCIPAL:
        for p, q in zip(v['nd'], v['nd'][1:]): ad[p].add(q); ad[q].add(p)
for v in M['vias']:
    if v['t'] == 'service':
        for p, q in zip(v['nd'], v['nd'][1:]): ad[p].add(q); ad[q].add(p)
vis, comp = set(), []
for n in ad:
    if n in vis: continue
    pil, k = [n], {n}
    while pil:
        for q in ad[pil.pop()]:
            if q not in k: k.add(q); pil.append(q)
    vis |= k; comp.append(k)
comp.sort(key=len, reverse=True); g0 = comp[0]
suel = [v for v in M['vias'] if v['t'] in PRINCIPAL and v['nd'][0] not in g0]
res = dict(intersecciones=ctrl, error_max_15_m=max(c['error_m'] for c in ctrl), nodos_comprobados=len(todos), error_max_todos_m=round(max(todos), 4), error_max_distancia_entre_cruces_m=round(max(pares), 4),
    descuadre_entre_vias_m=round(choque, 4), orientacion=ori, rutas=rutas, red=dict(componentes=len(comp), pct_nodos_conectados=round(100 * len(g0) / len(ad), 2), vias_sueltas=[dict(id=v['id'], tipo=v['t'], nombre=v.get('n')) for v in suel]))
(DATA / 'verificacion.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf8')
for c in ctrl: print(f"{c['cruce'][:62]:62} {c['lat']:.6f} {c['lon']:.6f} X={c['x']:8.2f} Z={c['z']:8.2f} err={c['error_m']}")
print({k: v for k, v in res.items() if k not in ('intersecciones', 'rutas')})
for r in rutas: print({k: v for k, v in r.items() if k != 'nodos'})
