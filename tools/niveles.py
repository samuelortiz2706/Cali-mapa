"""Alturas de los puentes. OSM dice que via es puente y por encima de que pasa, no su altura: aqui se calcula la minima razonable.
La altura nace SOLO donde el puente cruza otra via y baja con pendiente dentro del mismo puente; no se contagia a las calles vecinas."""
import collections, heapq, math
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
PIE = {'footway', 'cycleway', 'steps', 'path', 'pedestrian'}; LUZ = 5.4; PASO = 9.
pp = lambda r: list(zip(r[::2], r[1::2]))
sub = lambda v: v.get('tu') and v['tu'] != 'building_passage' and v.get('ly', -1) < 0
def divide(v, cortes, nuevo):
    """Agrega vertices en las distancias dadas y cada PASO metros, sin mover el trazado."""
    q = pp(v['p']); P = []; N = []; s = 0; cortes = sorted(cortes)
    for i in range(len(q) - 1):
        L = math.dist(q[i], q[i + 1]); P += q[i]; N.append(v['nd'][i]); t = {round(c - s, 2) for c in cortes if s + .4 < c < s + L - .4} | {round(L * k / max(1, math.ceil(L / PASO)), 2) for k in range(1, math.ceil(L / PASO))}
        u = 0
        for d in sorted(t):
            if d - u < .4 or L - d < .4: continue
            u = d; P += [round(q[i][0] + (q[i + 1][0] - q[i][0]) * d / L, 2), round(q[i][1] + (q[i + 1][1] - q[i][1]) * d / L, 2)]; nuevo[0] -= 1; N.append(nuevo[0])
        s += L
    v['p'] = P + list(q[-1]); v['nd'] = N + [v['nd'][-1]]
def niveles(vias):
    V = [v for v in vias if not sub(v)]; g = {id(v): LineString(pp(v['p'])) for v in V}; tm = STRtree([g[id(v)] for v in V]); cru = []; nuevo = [0]
    for v in V:
        if 'br' not in v: continue
        for k in tm.query(g[id(v)], 'crosses'):
            u = V[k]
            if u is v or set(u['nd']) & set(v['nd']) or u.get('ly', 1 if 'br' in u else 0) >= v.get('ly', 1) or u['t'] in PIE and 'br' not in u: continue
            x = g[id(v)].intersection(g[id(u)]); cru += [(v, u, (p.x, p.y)) for p in getattr(x, 'geoms', [x]) if p.geom_type == 'Point']
    sube = {id(v): v for v, _, _ in cru}; cerca = {id(v) for v in sube.values()}; todo = STRtree([g[id(v)] for v in V])
    for v in sube.values(): cerca |= {id(V[k]) for k in todo.query(g[id(v)].buffer(90))}
    cort = collections.defaultdict(list)
    for v, u, p in cru: s = g[id(v)].project(Point(p)); m = u['a'] / 2 + 1.2; cort[id(v)] += [s - m, s, s + m]; cort[id(u)] += [g[id(u)].project(Point(p))]
    for v in V:
        if id(v) in cerca: divide(v, cort[id(v)], nuevo)
    ad = collections.defaultdict(list); de = collections.defaultdict(set)
    for v in V:
        q = pp(v['p'])
        for i in range(len(q) - 1): d = math.dist(q[i], q[i + 1]); [ad[a].append((b, d, v)) for a, b in ((v['nd'][i], v['nd'][i + 1]), (v['nd'][i + 1], v['nd'][i]))]
        for n in v['nd']: de[n].add(id(v))
    # punta de un puente peatonal que no conecta con nada en los datos: termina en escalera
    tope = {}
    for v in sube.values():
        if v['t'] in PIE:
            for lado in (1, -1):
                q, n = pp(v['p'])[::lado], v['nd'][::lado]; s = 0
                if len(de[n[0]]) > 1: continue
                for i in range(len(q)): s += math.dist(q[i], q[i - 1]) if i else 0; tope[n[i]] = min(tope.get(n[i], 99), s * .55)
    def pend(v): return .55 if v['t'] == 'steps' else (.12 if 'br' in v or v['t'] == 'cycleway' else .42) if v['t'] in PIE else .08 if id(v) in sube or v['t'] in ('trunk', 'primary', 'secondary') or v['t'].endswith('_link') else .11
    def en(v, alt, p):
        q = pp(v['p']); i = min(range(len(q)), key=lambda i: math.dist(q[i], p)); return alt.get(v['nd'][i], 0)
    alt = {}
    for _ in range(4):
        sem = {}
        for v, u, p in cru:
            H = en(u, alt, p) + (LUZ if u['t'] not in PIE else 3.2); m = u['a'] / 2 + 1.3
            for n, q in zip(v['nd'], pp(v['p'])):
                if math.dist(q, p) <= m: sem[n] = max(sem.get(n, 0), H)
        alt = {}; Q = [(-h, n) for n, h in sem.items()]; heapq.heapify(Q)
        while Q:
            h, n = heapq.heappop(Q); h = min(-h, tope.get(n, 99))
            if h <= alt.get(n, 0): continue
            alt[n] = h
            for m, d, v in ad[n]:
                if (k := h - d * pend(v)) > max(.05, alt.get(m, 0)): heapq.heappush(Q, (-k, m))
    # columnas cada 16 m, nunca sobre una via que pasa por debajo
    vt = [v for v in V if v['t'] not in PIE]; tv = STRtree([LineString(pp(v['p'])) for v in vt])
    for v in sube.values():
        q = pp(v['p']); L = LineString(q); v['co'] = []; n = max(1, round(L.length / 16)); h = [alt.get(k, 0) for k in v['nd']]; s = [L.project(Point(x)) for x in q]
        for k in range(n + 1):
            for des in (0, 2, -2, 4, -4, 6, -6):
                d = min(L.length, max(0, L.length * k / n + des)); p = L.interpolate(d); i = next((i for i in range(len(s) - 1) if s[i] <= d <= s[i + 1]), len(s) - 2); z = h[i] + (h[i + 1] - h[i]) * (d - s[i]) / max(.01, s[i + 1] - s[i])
                if z < 2: break
                if all(vt[j] is v or LineString(pp(vt[j]['p'])).distance(p) > vt[j]['a'] / 2 + .7 for j in tv.query(p.buffer(12))): v['co'].append([round(p.x, 2), round(p.y, 2), round(z, 2)]); break
    # control: via elevada que no es puente y corta a otra sin conectarse
    G = [LineString(pp(v['p'])) for v in V]; te = STRtree(G); mal = []
    for a, v in enumerate(V):
        if max(alt.get(n, 0) for n in v['nd']) < .4: continue
        for k in te.query(G[a], 'crosses'):
            u = V[k]
            if set(u['nd']) & set(v['nd']): continue
            x = G[a].intersection(G[k]); p = x if x.geom_type == 'Point' else x.geoms[0]; p = (p.coords[0]); d = en(v, alt, p) - en(u, alt, p)
            if .3 < abs(d) < 2.4: mal.append((v['id'], v['t'], u['id'], u['t'], round(d, 1), [round(c) for c in p]))
    return alt, list(sube.values()), mal
