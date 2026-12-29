"""OSM + Overture + alturas -> data/mapa.json (metros). No inventa geometria: solo recorta, proyecta y clasifica."""
import collections, statistics, sys
import duckdb, numpy as np, rasterio
from rasterio.features import rasterize
from rasterio.transform import rowcol
from shapely import wkt, STRtree, prepare, make_valid
from shapely.geometry import Point
from shapely.ops import transform as strans
from pyproj import Transformer
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)
from comun import *
els = cargar(); Z = zona(els); prepare(Z)
C = collections.Counter
R2 = lambda ps: [round(v, 2) for p in ps for v in p[:2]]
def num(v):
    m = re.search(r'\d+(\.\d+)?', str(v or '').replace(',', '.')); return float(m[0]) if m else None
informe = {}
# ---------- vias ----------
DEF_CARR = {'trunk': 3, 'primary': 3, 'secondary': 2, 'tertiary': 2}
ANCHO_CARRIL = {'trunk': 3.5, 'primary': 3.5, 'secondary': 3.3, 'tertiary': 3.2}
ANCHO_FIJO = {'footway': 2, 'path': 1.5, 'cycleway': 2, 'steps': 2, 'pedestrian': 4, 'track': 3, 'service': 4, 'corridor': 2, 'living_street': 5}
vias, omit = [], C(); est = C()
for e in els:
    t = e.get('tags', {}); h = t.get('highway')
    if e['type'] != 'way' or not h: continue
    if h in ('proposed', 'construction', 'raceway', 'platform', 'bus_stop', 'elevator', 'rest_area', 'services', 'abandoned', 'razed') or t.get('area') == 'yes': omit[h] += 1; continue
    ps = linea(e); den = [Z.contains(Point(p)) for p in ps]
    ow = t.get('oneway'); una = 1 if ow in ('yes', '1', 'true') or (t.get('junction') in ('roundabout', 'circular') and ow != 'no') else -1 if ow in ('-1', 'reverse') else 0
    base = h.replace('_link', ''); car = num(t.get('lanes')); ancho = num(t.get('width'))
    ce = ae = 0
    if h in MOTOR and h != 'service' and not car:
        ce = 1; car = 1 if h.endswith('_link') else DEF_CARR.get(base, 2) if una else 2
    if not ancho: ae = 1; ancho = ANCHO_FIJO.get(h) or (car or 2) * ANCHO_CARRIL.get(base, 3.0) + (0.6 if base in DEF_CARR else 0)
    k = 0
    while k < len(ps) - 1:  # tramos con al menos un extremo dentro
        if not (den[k] or den[k + 1]): k += 1; continue
        j = k + 1
        while j < len(ps) - 1 and (den[j] or den[j + 1]): j += 1
        v = dict(id=e['id'], t=h, a=round(ancho, 1), p=R2(ps[k:j + 1]), nd=e['nodes'][k:j + 1])
        if t.get('name'): v['n'] = t['name']
        if t.get('alt_name'): v['alt'] = t['alt_name']
        if car: v['c'] = int(car)
        if ce: v['ce'] = 1   # carriles por defecto
        if ae: v['ae'] = 1   # ancho calculado
        if una: v['u'] = una
        if t.get('bridge') and t['bridge'] != 'no': v['br'] = 1
        if t.get('tunnel') and t['tunnel'] != 'no': v['tu'] = t['tunnel']
        if num(t.get('layer')): v['ly'] = int(float(t['layer']))
        for a, b in (('surface', 'sf'), ('service', 'sv'), ('junction', 'j'), ('access', 'ac'), ('footway', 'fw'), ('turn:lanes', 'tl'), ('maxspeed', 'ms'), ('sidewalk', 'sw'), ('lit', 'lit'), ('busway', 'bw'), ('cycleway', 'cy'), ('motor_vehicle', 'mv'), ('bus', 'bus'), ('psv', 'psv')):
            if t.get(a): v[b] = t[a]
        vias.append(v); k = j
mot = [v for v in vias if v['t'] in PRINCIPAL]
informe['vias'] = dict(tramos=len(vias), por_tipo=dict(C(v['t'] for v in vias).most_common()), vehiculares=len(mot), sin_nombre=sum('n' not in v for v in mot),
    carriles_por_defecto=sum('ce' in v for v in mot), ancho_calculado=sum('ae' in v for v in mot), sin_superficie=sum('sf' not in v for v in mot),
    puentes=sum('br' in v for v in vias), tuneles=sum('tu' in v for v in vias), glorietas=len({v['id'] for v in vias if v.get('j') in ('roundabout', 'circular')}), omitidas=dict(omit))
giros = [dict(id=e['id'], r=e['tags'].get('restriction'), m=[(m['type'][0], m['ref'], m['role']) for m in e['members']]) for e in els if e['type'] == 'relation' and e.get('tags', {}).get('type') == 'restriction']
idv = {v['id'] for v in vias}; giros = [g for g in giros if all(m[1] in idv for m in g['m'] if m[0] == 'w')]
# ---------- areas ----------
areas, conj = [], []
TA = [('natural', {'water': 'agua', 'wood': 'bosque', 'scrub': 'matorral', 'grassland': 'pasto', 'sand': 'arena', 'wetland': 'humedal'}),
      ('leisure', {'park': 'parque', 'garden': 'parque', 'pitch': 'cancha', 'playground': 'juegos', 'golf_course': 'golf', 'swimming_pool': 'piscina', 'track': 'pista', 'common': 'parque', 'sports_centre': 'deporte', 'dog_park': 'parque', 'fitness_station': 'juegos'}),
      ('landuse', {'grass': 'pasto', 'recreation_ground': 'parque', 'forest': 'bosque', 'meadow': 'pasto', 'residential': 'residencial', 'retail': 'comercio', 'commercial': 'comercio', 'industrial': 'industrial', 'reservoir': 'agua', 'farmland': 'cultivo', 'plant_nursery': 'cultivo', 'construction': 'obra', 'greenfield': 'pasto', 'military': 'militar', 'religious': 'religioso', 'garages': 'industrial'}),
      ('amenity', {'parking': 'parqueadero', 'university': 'universidad', 'school': 'colegio', 'college': 'colegio', 'hospital': 'salud', 'clinic': 'salud', 'fuel': 'gasolinera'}),
      ('shop', {'mall': 'centro_comercial'}), ('waterway', {'riverbank': 'agua'}), ('highway', {'pedestrian': 'plaza', 'footway': 'plaza', 'service': 'parqueadero'}), ('place', {'square': 'plaza'}), ('area:highway', {'traffic_island': 'separador'})]
def ring(g): return [R2(r.coords[:-1]) for r in [g.exterior, *g.interiors]]
for e in els:
    t = e.get('tags', {})
    if e['type'] == 'node' or ('building' in t and t['building'] != 'no'): continue
    tipo = next((m[t[k]] for k, m in TA if t.get(k) in m and (k != 'highway' or t.get('area') == 'yes')), None)
    if t.get('shop') == 'mall': tipo = 'centro_comercial'
    if not tipo: continue
    g = poligono(e)
    if g is None: continue
    g = g.intersection(Z)
    for q in partes(g):
        if q.area < 3: continue
        a = dict(id=e['type'][0] + str(e['id']), t=tipo, r=ring(q))
        if t.get('name'): a['n'] = t['name']
        if t.get('sport'): a['s'] = t['sport']
        areas.append((q, a))
# separadores: OSM casi nunca los dibuja; quedan implicitos entre calzadas
areas.sort(key=lambda a: -a[0].area)
informe['areas'] = dict(C(a['t'] for _, a in areas).most_common())
# ---------- lineas ----------
lineas = []
for e in els:
    t = e.get('tags', {})
    if e['type'] != 'way' or not e.get('geometry'): continue
    tipo = {'river': 'rio', 'stream': 'quebrada', 'canal': 'canal', 'drain': 'canal', 'ditch': 'canal'}.get(t.get('waterway')) or ({'tree_row': 'arboles'}.get(t.get('natural'))) or \
        (('tren_' + t['railway']) if t.get('railway') in ('rail', 'abandoned', 'disused', 'light_rail') else None) or \
        ({'fence': 'reja', 'wall': 'muro', 'hedge': 'seto', 'retaining_wall': 'muro'}.get(t.get('barrier'))) or ({'line': 'cable_alta', 'minor_line': 'cable'}.get(t.get('power')))
    if not tipo: continue
    for g in getattr(LineString(linea(e)).intersection(Z), 'geoms', [LineString(linea(e)).intersection(Z)]):
        if g.geom_type != 'LineString' or g.is_empty: continue
        l = dict(id=e['id'], t=tipo, p=R2(g.coords))
        if t.get('name'): l['n'] = t['name']
        if num(t.get('width')): l['a'] = num(t['width'])
        if t.get('tunnel') and t['tunnel'] != 'no': l['tu'] = t['tunnel']
        lineas.append(l)
informe['lineas'] = dict(C(l['t'] for l in lineas).most_common())
# ---------- puntos ----------
puntos = []
for e in els:
    if e['type'] != 'node': continue
    t = e['tags']; h = t.get('highway'); tipo = None
    if h in ('traffic_signals', 'crossing', 'bus_stop', 'stop', 'give_way', 'street_lamp', 'speed_camera', 'turning_circle', 'mini_roundabout'):
        tipo = {'traffic_signals': 'semaforo', 'crossing': 'cruce_peatonal', 'bus_stop': 'paradero', 'stop': 'pare', 'give_way': 'ceda', 'street_lamp': 'poste_luz', 'speed_camera': 'camara', 'turning_circle': 'retorno', 'mini_roundabout': 'mini_glorieta'}[h]
        if h == 'crossing' and t.get('crossing') == 'traffic_signals': tipo = 'cruce_semaforo'
    elif t.get('natural') == 'tree': tipo = 'arbol'
    elif t.get('barrier') in ('gate', 'lift_gate', 'sliding_gate', 'swing_gate', 'chain', 'bollard'): tipo = 'porteria'
    elif t.get('power') in ('pole', 'tower'): tipo = {'pole': 'poste', 'tower': 'torre_electrica'}[t['power']]
    elif t.get('railway') in ('level_crossing', 'crossing'): tipo = 'paso_nivel'
    elif t.get('traffic_calming'): tipo = 'reductor'
    elif t.get('amenity') in ('bench', 'waste_basket', 'fountain'): tipo = {'bench': 'banca', 'waste_basket': 'caneca', 'fountain': 'fuente'}[t['amenity']]
    elif t.get('place') in ('neighbourhood', 'suburb', 'quarter'): tipo = 'barrio'
    if not tipo: continue
    p = xy(e['lon'], e['lat'])
    if not Z.contains(Point(p)): continue
    q = dict(id=e['id'], t=tipo, p=R2([p]))
    if t.get('name'): q['n'] = t['name']
    if t.get('species') or t.get('genus') or t.get('leaf_type'): q['e'] = t.get('species') or t.get('genus') or t.get('leaf_type')
    puntos.append(q)
informe['puntos'] = dict(C(p['t'] for p in puntos).most_common())
barrios = []
for e in els:
    t = e.get('tags', {})
    if e['type'] == 'relation' and t.get('boundary') == 'administrative' and t.get('place') in ('neighbourhood', 'suburb', 'quarter') and t.get('name'):
        g = poligono(e)
        for q in partes(g.intersection(Z)) if g is not None else []:
            if q.area > 500: barrios.append(dict(n=t['name'], id=e['id'], r=ring(q)))
informe['barrios'] = len({b['id'] for b in barrios})
# estaciones MIO
mio = []
for e in els:
    t = e.get('tags', {})
    if t.get('public_transport') == 'station' or t.get('amenity') == 'bus_station' or (t.get('building') == 'transportation') or (t.get('public_transport') == 'platform' and e['type'] != 'node'):
        g = Point(xy(e['lon'], e['lat'])) if e['type'] == 'node' else poligono(e) if poligono(e) is not None else LineString(linea(e)) if e['type'] == 'way' else None
        if g is None or not g.intersects(Z): continue
        c = g.representative_point(); m = dict(id=e['type'][0] + str(e['id']), p=R2([(c.x, c.y)]), k=t.get('building') or t.get('public_transport') or t.get('amenity'))
        if t.get('name'): m['n'] = t['name']
        if g.geom_type == 'Polygon': m['r'] = ring(g)
        mio.append(m)
informe['mio'] = dict(total=len(mio), nombres=sorted({m['n'] for m in mio if 'n' in m}))
# ---------- edificios ----------
ed = []; malos = 0
for e in els:
    t = e.get('tags', {})
    if 'building' not in t or t['building'] in ('no', 'ruins') or e['type'] == 'node': continue
    g = poligono(e)
    if g is None: malos += 1; continue
    for q in partes(g):
        if q.area > 4 and Z.contains(q.centroid): ed.append(dict(g=q, id=e['type'][0] + str(e['id']), f='OSM', b=t['building'], n=t.get('name'), h=num(t.get('height')), pi=num(t.get('building:levels')), tags=t))
nosm = len(ed); tree = STRtree([x['g'] for x in ed])
ejes = [(LineString(list(zip(v['p'][::2], v['p'][1::2]))), v) for v in vias if v['t'] in PRINCIPAL and 'br' not in v and 'tu' not in v]
teje = STRtree([a[0] for a in ejes])
desc = C(); nov = []
for i, ds, w in duckdb.sql(f"select id, sources[1].dataset, wkt from '{(RAW / 'overture_building.parquet').as_posix()}' where sources[1].dataset<>'OpenStreetMap'").fetchall():
    for q in partes(make_valid(strans(xy, wkt.loads(w)))):
        if q.area < 8 or not Z.contains(q.centroid): continue
        sup = sum(q.intersection(ed[k]['g']).area for k in tree.query(q, 'intersects'))
        if sup / q.area > .15: desc['duplicado de OSM'] += 1; continue
        if any(q.intersection(ejes[k][0]).length > 2 for k in teje.query(q, 'intersects')): desc['encima de una calzada (falso positivo)'] += 1; continue
        if sup > 0.5:
            r = q.difference(unary_union([ed[k]['g'].buffer(.05) for k in tree.query(q, 'intersects')])); r = max(partes(r), key=lambda a: a.area, default=None)
            if r is None or r.area < 8: desc['duplicado de OSM'] += 1; continue
            q = r
        nov.append(dict(g=q, id=i, f={'Google Open Buildings': 'Google', 'Microsoft ML Buildings': 'Microsoft'}.get(ds, ds), b=None, n=None, h=None, pi=None, tags={}))
# duplicados entre Google y Microsoft
tn = STRtree([x['g'] for x in nov]); fuera = set()
for i, x in enumerate(nov):
    if i in fuera: continue
    for j in tn.query(x['g'], 'intersects'):
        if j != i and j not in fuera and x['g'].intersection(nov[j]['g']).area > .3 * min(x['g'].area, nov[j]['g'].area):
            fuera.add(j if x['g'].area >= nov[j]['g'].area else i)
            if i in fuera: break
desc['duplicado entre Google y Microsoft'] = len(fuera)
ed += [x for i, x in enumerate(nov) if i not in fuera]
# uso del edificio: etiqueta propia o del area que lo contiene
TB = {'house': 'casa', 'detached': 'casa', 'semidetached_house': 'casa', 'terrace': 'casa', 'apartments': 'torre', 'residential': 'residencial', 'university': 'universidad', 'school': 'colegio', 'college': 'colegio',
      'commercial': 'comercio', 'retail': 'comercio', 'supermarket': 'comercio', 'office': 'oficina', 'hospital': 'salud', 'clinic': 'salud', 'church': 'iglesia', 'chapel': 'iglesia', 'religious': 'iglesia', 'cathedral': 'iglesia',
      'hotel': 'hotel', 'industrial': 'bodega', 'warehouse': 'bodega', 'roof': 'cubierta', 'transportation': 'mio', 'parking': 'parqueadero', 'storage_tank': 'tanque'}
ORD = ['universidad', 'colegio', 'salud', 'centro_comercial', 'comercio', 'gasolinera', 'industrial', 'residencial']
ua = [(g, a['t']) for g, a in areas if a['t'] in ORD]; tu = STRtree([a[0] for a in ua])
for x in ed:
    u = TB.get(x['b'])
    if not u:
        t = x['tags']; am = t.get('amenity')
        u = 'comercio' if t.get('shop') or am in ('restaurant', 'fast_food', 'cafe', 'bank', 'bar', 'pharmacy') else 'iglesia' if am == 'place_of_worship' else 'colegio' if am in ('school', 'kindergarten') else 'salud' if am in ('hospital', 'clinic', 'doctors') else 'oficina' if t.get('office') else 'universidad' if am == 'university' else 'cubierta' if am == 'fuel' else None
    if not u:
        c = x['g'].centroid; k = {ua[i][1] for i in tu.query(c, 'within')}
        u = next((o for o in ORD if o in k), None); u = {'centro_comercial': 'comercio', 'industrial': 'bodega', 'gasolinera': 'cubierta'}.get(u, u)
    x['u'] = u or 'sin_dato'
# alturas satelitales: percentil de los pixeles con presencia de edificio
with rasterio.open(RAW / 'alturas_2023.tif') as d: H, P, T, crs = d.read(1), d.read(2), d.transform, d.crs
aU = Transformer.from_crs(PROJ, crs, always_xy=True).transform
lab = rasterize(((strans(aU, x['g']), i + 1) for i, x in enumerate(ed)), H.shape, transform=T, dtype='int32')
m = (lab > 0) & (P >= 34) & (H > 0); L, V = lab[m], H[m] / 10
o = np.argsort(L, kind='stable'); L, V = L[o], V[o]; ini = np.searchsorted(L, np.arange(1, len(ed) + 2))
tot = np.bincount(lab.ravel(), minlength=len(ed) + 1)
for i, x in enumerate(ed):
    v = V[ini[i]:ini[i + 1]]; x['sat'] = {q: float(np.percentile(v, q)) for q in (50, 75, 90)} if len(v) >= max(4, .3 * tot[i + 1]) else None
# control: satelite contra pisos conocidos de OSM
MP = 3.0
cal = [(x['pi'], x['sat']) for x in ed if x['pi'] and x['sat'] and x['pi'] < 60 and x['u'] != 'cubierta']
informe['control_alturas'] = {str(q): dict(n=len(cal), error_mediano_m=round(statistics.median(abs(s[q] - p * MP) for p, s in cal), 2), sesgo_mediano_m=round(statistics.median(s[q] - p * MP for p, s in cal), 2)) for q in (50, 75, 90)}
informe['control_alturas_por_pisos_p75'] = {f'{a}-{b}': (len(z), round(statistics.median(z), 1)) for a, b in ((1, 1), (2, 2), (3, 4), (5, 7), (8, 12), (13, 40)) if (z := [s[75] - p * MP for p, s in cal if a <= p <= b])}
SQ = 75
# altura satelital creible: >= 2.2 m y no mas esbelta que 4 veces el lado (evita que una torre vecina contamine un anexo)
for x in ed: x['hs'] = x['sat'][SQ] if x['sat'] and 2.2 <= x['sat'][SQ] <= 4 * x['g'].area ** .5 else None
TAM = lambda a: 'a<40' if a < 40 else 'b<120' if a < 120 else 'c<400' if a < 400 else 'd400+'
con = collections.defaultdict(list)
for x in ed:
    v = x['h'] or (x['pi'] and x['pi'] * MP) or x['hs']
    if v: con[x['u'], TAM(x['g'].area)].append(v)
med = {k: statistics.median(v) for k, v in con.items() if len(v) >= 8}
DEF = {'casa': 6, 'torre': 15, 'residencial': 6, 'universidad': 9, 'colegio': 6, 'comercio': 5, 'oficina': 12, 'salud': 9, 'iglesia': 9, 'hotel': 15, 'bodega': 7, 'cubierta': 4.5, 'mio': 4.5, 'parqueadero': 4, 'tanque': 6, 'sin_dato': 6}
sal = []
for x in ed:
    if x['h']: h, s = x['h'], 'altura_osm'
    elif x['pi']: h, s = max(2.5, x['pi'] * MP), 'pisos_osm'
    elif x['hs']: h, s = x['hs'], 'satelite'
    else: h, s = (3 if x['g'].area < 25 else med.get((x['u'], TAM(x['g'].area)), DEF[x['u']])), 'estimada_tipo'
    r = dict(id=x['id'], f=x['f'], u=x['u'], h=round(h, 1), hf=s, r=ring(x['g'].simplify(.05)))
    if x['pi']: r['pi'] = int(x['pi'])
    if x['n']: r['n'] = x['n']
    if x['tags'].get('building:min_level') or x['tags'].get('min_height'): r['mn'] = num(x['tags'].get('min_height')) or num(x['tags'].get('building:min_level')) * MP
    sal.append(r)
hf = C(r['hf'] for r in sal)
informe['edificios'] = dict(total=len(sal), por_fuente=dict(C(r['f'] for r in sal)), por_uso=dict(C(r['u'] for r in sal).most_common()), origen_altura=dict(hf),
    pct={k: round(100 * v / len(sal), 1) for k, v in hf.items()}, descartados=dict(desc), poligonos_osm_invalidos=malos, medianas_por_tipo_m={' '.join(k): round(v, 1) for k, v in sorted(med.items())}, pct_area_estimada=round(100 * sum(x['g'].area for x, r in zip(ed, sal) if r['hf'] == 'estimada_tipo') / sum(x['g'].area for x in ed), 1), mas_altos=sorted(((r['h'], r['hf'], r['u'], r.get('n')) for r in sal), key=lambda q: -q[0])[:12])
a, b, c, d = Z.bounds; s, w = lonlat(a, b)[::-1]; n, e_ = lonlat(c, d)[::-1]
informe['zona'] = dict(sur=round(s, 5), oeste=round(w, 5), norte=round(n, 5), este=round(e_, 5), area_km2=round(Z.area / 1e6, 2), largo_m=round(d - b), ancho_m=round(c - a))
mapa = dict(meta=dict(lat0=LAT0, lon0=LON0, proj=PROJ, ejes='x=este, y=norte, metros; en Three.js X=x, Z=-y', osm='2026-12-29', overture='2026-12-16.0', **informe['zona']),
            zona=R2(Z.exterior.coords[:-1]), vias=vias, giros=giros, edificios=sal, areas=[a for _, a in areas], lineas=lineas, puntos=puntos, barrios=barrios, mio=mio)
(DATA / 'mapa.json').write_text(json.dumps(mapa, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
(DATA / 'informe_mapa.json').write_text(json.dumps(informe, ensure_ascii=False, indent=1), encoding='utf8')
print(json.dumps(informe, ensure_ascii=False, indent=1)); print('mapa.json MB', (DATA / 'mapa.json').stat().st_size / 1e6, 'giros', len(giros))
