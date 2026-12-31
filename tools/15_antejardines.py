"""Hasta donde cabe un antejardin frente a cada casa sin tocar anden, calzada, arboles ni vecinos. Sale a juego/src/datos/antejardines.json
Solo mide el espacio libre real; el tipo de cerca lo pone el estilo general del barrio en mundo.ts."""
import json, math
from pathlib import Path
from shapely.geometry import LineString, Point, Polygon
from shapely.strtree import STRtree
R = Path(__file__).resolve().parent.parent / 'juego/src/datos'
D = json.load(open(R / 'mundo.json', encoding='utf8')); X = json.load(open(R / 'extras.json', encoding='utf8'))
par = lambda r, k=100: [(a / k, b / k) for a, b in zip(r[::2], r[1::2])]
ed = [Polygon(par(e[0][0])).buffer(0) for e in D['ed']]; o = [(g, i) for i, g in enumerate(ed)]
for v in D['via']:
    if len(v[3]) > 3: o.append((LineString(par(v[3], 1)).buffer(v[2] / 2 + .3), -1))
for c in D['ch'].values():
    for n in ('anden', 'separador', 'sendero', 'agua', 'asfalto'):
        for r in c['s'].get(n) or []: o.append((Polygon(par(r[0]), [par(q) for q in r[1:]]).buffer(0), -1))
    for t, l in c['a']:
        if t in ('piscina', 'cancha', 'parqueo', 'plaza', 'pista'): o += [(Polygon(par(r[0])).buffer(0), -1) for r in l]
for _, p in D['mur']: o.append((LineString(par(p, 1)).buffer(.2), -1))
for a in D['arb']: o.append((Point(a[0], a[1]).buffer(.45), -1))
for a in D['luz']: o.append((Point(a[0], a[1]).buffer(.35), -1))
for p in X['por']: o.append((Point(p[0], p[1]).buffer(p[4] / 2 + 1), -1))
t = STRtree([g for g, _ in o]); let = STRtree([Point(l[3], l[4]) for l in D['let']]); sal = {}; puestos = []; nc = 0
for i, e in enumerate(D['ed']):
    if e[4] or e[3] < 0 or not (e[2] == 'casa' or e[2] in ('sin_dato', 'residencial') and e[1] < 110): continue
    nc += 1; r = par(e[0][0]); a = r[e[3]]; b = r[(e[3] + 1) % len(r)]; l = math.dist(a, b)
    if l < 3.5 or l > 26: continue
    ux, uy = (b[0] - a[0]) / l, (b[1] - a[1]) / l; nx, ny = uy, -ux; P = lambda s, f: (a[0] + ux * s + nx * f, a[1] + uy * s + ny * f)
    if len(let.query(Polygon([P(0, -.8), P(l, -.8), P(l, 2), P(0, 2)]), 'intersects')): continue # tiene negocio: el frente queda abierto
    for d in (4.2, 3.6, 3, 2.5, 2, 1.6):
        g = Polygon([P(.12, .06), P(l - .12, .06), P(l - .12, d + .12), P(.12, d + .12)])
        if any(o[k][1] != i for k in t.query(g, 'intersects')): continue
        if any(q.intersects(g) for q in puestos[-400:]): continue
        sal[i] = round(d * 10); puestos.append(g); break
(R / 'antejardines.json').write_text(json.dumps(sal, separators=(',', ':')))
print('casas', nc, 'con antejardin', len(sal), {d: list(sal.values()).count(d) for d in sorted(set(sal.values()))})
