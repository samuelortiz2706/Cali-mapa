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
for p in M['puntos']:
    x, y = p['p']
    if p['t'] == 'porteria':
        d, ux, uy, a, q = via(x, y); k = {'lift_gate': 1, 'chain': 2, 'sliding_gate': 3}.get(bar.get(p['id']), 0)
        if d < 2: X['por'].append([x, y, round(ux, 3), round(uy, 3), round(min(a, 9), 1), k, int(q)])
    if p['t'] == 'reductor':
        d, ux, uy, a, q = via(x, y, True); d < 2 and X['red'].append([x, y, round(ux, 3), round(uy, 3), round(a, 1)])
f = R / 'juego/src/datos/extras.json'; f.write_text(json.dumps(X, separators=(',', ':')), encoding='utf8'); print({k: len(v) for k, v in X.items()}, f.stat().st_size)
