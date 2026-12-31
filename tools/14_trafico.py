"""Red para el trafico -> juego/src/datos/red.json: nodos, tramos, velocidades, giros prohibidos, ruta T31, andenes y policia. Todo sale de OSM."""
import json, collections, pyproj
from comun import RAIZ
from niveles import niveles
M = json.load(open(RAIZ / 'data/mapa.json', encoding='utf8')); W = json.load(open(RAIZ / 'juego/src/datos/mundo.json', encoding='utf8')); O = json.load(open(RAIZ / 'data/raw/osm.json', encoding='utf8'))['elements']
niveles(M['vias']) # mismos vertices que en mundo.json
tr = pyproj.Transformer.from_crs('EPSG:4326', M['meta']['proj'], always_xy=True); tag = {(e['type'], e['id']): e.get('tags', {}) for e in O}
clave = lambda p: tuple(p); via = {}
for i, v in enumerate(W['via']): via.setdefault(clave(v[3]), i)
T31 = {m['ref'] for e in O if e['type'] == 'relation' and e.get('tags', {}).get('ref') == 'T31' for m in e['members'] if m['type'] == 'way'}
VEL = dict(residential=30, tertiary=40, tertiary_link=30, secondary=50, secondary_link=30, primary=60, primary_link=40, trunk=60, trunk_link=40)
S = [v for v in M['vias'] if (v['t'] in VEL or v['id'] in T31) and clave(v['p']) in via]; uso = collections.Counter(); ext = set()
for v in S:
    uso.update(v['nd']); ext |= {v['nd'][0], v['nd'][-1]}
nod = {}; tramos = []; por = collections.defaultdict(list); nreal = 0
idn = lambda n: nod.setdefault(n, len(nod))
for v in S:
    nd = v['nd']; k = via[clave(v['p'])]; ms = tag.get(('way', v['id']), {}).get('maxspeed', ''); r = ms.isdigit(); nreal += r; vm = int(ms) if r else VEL.get(v['t'], 50); a = 0
    for i in range(1, len(nd)):
        if uso[nd[i]] > 1 or nd[i] in ext:
            por[v['id']].append(len(tramos)); tramos.append([k, a, i, idn(nd[a]), idn(nd[i]), vm, int(v['id'] in T31)]); a = i
giros = []
for g in M['giros']:
    f = [m[1] for m in g['m'] if m[2] == 'from']; t = [m[1] for m in g['m'] if m[2] == 'to']; n = [m[1] for m in g['m'] if m[2] == 'via' and m[0] == 'n']
    if f and t and n and n[0] in nod: giros.append([nod[n[0]], [x for q in f for x in por[q]], [x for q in t for x in por[q]], int(g['r'].startswith('only'))])
pie = [v for v in M['vias'] if v['t'] in ('footway', 'path', 'pedestrian') and len(v['p']) >= 4]; alto = {clave(e['p']) for e in W['ele']}; pie = [v for v in pie if clave(v['p']) not in alto]; np_ = {}
ap = [[np_.setdefault(v['nd'][0], len(np_)), np_.setdefault(v['nd'][-1], len(np_)), v['p']] for v in pie]
nodos = {e['id']: (e['lon'], e['lat']) for e in O if e['type'] == 'node' and 'lat' in e}; pol = []; ks = W['ch']
for e in O:
    t = e.get('tags', {})
    if t.get('amenity') != 'police': continue
    b = e.get('bounds'); lo, la = (e['lon'], e['lat']) if 'lon' in e else ((b['minlon'] + b['maxlon']) / 2, (b['minlat'] + b['maxlat']) / 2); x, y = tr.transform(lo, la)
    if f'{int(x // W["t"])},{int(y // W["t"])}' in ks: pol.append([t.get('name', 'Policía'), round(x, 1), round(y, 1)])
json.dump(dict(e=tramos, n=len(nod), g=giros, pie=ap, pol=pol), open(RAIZ / 'juego/src/datos/red.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('tramos', len(tramos), 'nodos', len(nod), 'giros', len(giros), 'T31', sum(t[6] for t in tramos), 'con velocidad de OSM', nreal, 'de', len(S), 'andenes', len(ap), 'policia', pol)
