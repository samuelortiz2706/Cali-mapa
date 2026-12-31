"""Canchas con su deporte, parqueaderos, porterias, reductores, torres y lineas de alta tension, todo de OSM. Sale a juego/src/datos/extras.json"""
import json, math
from pathlib import Path
R = Path(__file__).resolve().parent.parent
M = json.load(open(R / 'data/mapa.json', encoding='utf8')); O = json.load(open(R / 'data/raw/osm.json', encoding='utf8'))
bar = {e['id']: e['tags'].get('barrier') for e in O['elements'] if e['type'] == 'node' and e.get('tags')}
pie = {'footway', 'path', 'steps', 'cycleway', 'pedestrian'}; seg = []
for v in M['vias']:
    p = v['p']
    for i in range(0, len(p) - 3, 2): seg.append((p[i], p[i + 1], p[i + 2], p[i + 3], v['a'], v['t'] in pie))
def via(x, y, solo=False):
    b = (1e9,)
    for ax, ay, bx, by, a, q in seg:
        if solo and q: continue
        dx, dy = bx - ax, by - ay; l = math.hypot(dx, dy)
        if not l: continue
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / l / l)); d = math.hypot(ax + dx * t - x, ay + dy * t - y)
        if d < b[0]: b = (d, dx / l, dy / l, a, q)
    return b
def cm(r): return [[round(v * 100) for v in q] for q in (r if isinstance(r[0], list) else [r])]
X = dict(can=[[a.get('s') or '', cm(a['r'])] for a in M['areas'] if a['t'] == 'cancha'], par=[cm(a['r']) for a in M['areas'] if a['t'] == 'parqueadero'], por=[], red=[], tor=[p['p'] for p in M['puntos'] if p['t'] == 'torre_electrica'], alt=[l['p'] for l in M['lineas'] if l['t'] == 'cable_alta'])
# torres de alta tension que el dato deja sobre la calzada: se corren, con su cable, al sitio libre mas cercano
from shapely.geometry import LineString as _L, Point as _P, Polygon as _G
from shapely.strtree import STRtree as _S
_D = json.load(open(Path(__file__).resolve().parents[1] / 'juego/src/datos/mundo.json', encoding='utf8')); _o = [_L(list(zip(v[3][::2], v[3][1::2]))).buffer(v[2] / 2) for v in _D['via'] if len(v[3]) > 3] + [_G([(a / 100, b / 100) for a, b in zip(e[0][0][::2], e[0][0][1::2])]).buffer(0) for e in _D['ed']]; _t = _S(_o)
def _cabe(x, y, r): return not len(_t.query(_P(x, y).buffer(r), 'intersects'))
_mv = {}
for t in X['tor']:
    if all(_cabe(t[0] + a, t[1] + b, .35) for a in (-3, 3) for b in (-3, 3)): continue # las cuatro patas
    for r in (4.6, 3.4, 2.4):
        q = next(((t[0] + math.cos(a / 24 * 6.2832) * d, t[1] + math.sin(a / 24 * 6.2832) * d) for d in [k * .5 for k in range(1, 50)] for a in range(24) if _cabe(t[0] + math.cos(a / 24 * 6.2832) * d, t[1] + math.sin(a / 24 * 6.2832) * d, r)), None)
        if q: _mv[tuple(t)] = [round(q[0], 2), round(q[1], 2)]; break
print('torres corridas', _mv); X['tor'] = [_mv.get(tuple(t), t) for t in X['tor']]
for l in X['alt']:
    for k in range(0, len(l), 2):
        for a, b in _mv.items():
            if math.dist(a, l[k:k + 2]) < 2: l[k:k + 2] = b
for p in M['puntos']:
    x, y = p['p']
    if p['t'] == 'porteria':
        d, ux, uy, a, q = via(x, y); k = {'lift_gate': 1, 'chain': 2, 'sliding_gate': 3}.get(bar.get(p['id']), 0)
        if d < 2: X['por'].append([x, y, round(ux, 3), round(uy, 3), round(min(a, 9), 1), k, int(q)])
    if p['t'] == 'reductor':
        d, ux, uy, a, q = via(x, y, True); d < 2 and X['red'].append([x, y, round(ux, 3), round(uy, 3), round(a, 1)])
f = R / 'juego/src/datos/extras.json'; f.write_text(json.dumps(X, separators=(',', ':')), encoding='utf8'); print({k: len(v) for k, v in X.items()}, f.stat().st_size)
