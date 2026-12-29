"""Proyeccion, zona y utilidades compartidas."""
import json, pathlib, re, unicodedata
from pyproj import Transformer
from shapely.geometry import LineString, Polygon, MultiPolygon, box
from shapely.ops import unary_union, polygonize, linemerge
RAIZ = pathlib.Path(__file__).resolve().parent.parent
RAW, DATA = RAIZ / 'data' / 'raw', RAIZ / 'data'
# Transversal de Mercator centrada en la zona, k=1: x = este (m), y = norte (m).
# En Three.js: X = x, Z = -y (norte = -Z), con lo que el mapa no queda en espejo.
LAT0, LON0 = 3.3660, -76.5310
PROJ = f'+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +ellps=WGS84 +units=m +no_defs'
_f = Transformer.from_crs('EPSG:4326', PROJ, always_xy=True)
_i = Transformer.from_crs(PROJ, 'EPSG:4326', always_xy=True)
def xy(lon, lat): return _f.transform(lon, lat)
def lonlat(x, y): return _i.transform(x, y)
MOTOR = {'trunk', 'primary', 'secondary', 'tertiary', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link',
         'unclassified', 'residential', 'living_street', 'service', 'road'}
PRINCIPAL = MOTOR - {'service'}
def cargar():
    return json.loads((RAW / 'osm.json').read_text(encoding='utf8'))['elements']
def linea(e): return [xy(g['lon'], g['lat']) for g in e['geometry']]
def poligono(e):
    """Poligono en metros de una via cerrada o de una relacion multipoligono."""
    if e['type'] == 'way':
        p = linea(e)
        if len(p) < 4 or e['nodes'][0] != e['nodes'][-1]: return None
        g = Polygon(p)
    elif e['type'] == 'relation':
        an = {'outer': [], 'inner': []}
        for m in e.get('members', []):
            if m['type'] == 'way' and m.get('geometry') and all(m['geometry']):
                an['inner' if m['role'] == 'inner' else 'outer'].append(LineString([xy(q['lon'], q['lat']) for q in m['geometry']]))
        if not an['outer']: return None
        g = unary_union(list(polygonize(unary_union(an['outer']))))
        if an['inner']: g = g.difference(unary_union(list(polygonize(unary_union(an['inner'])))))
    else: return None
    if not g.is_valid: g = g.buffer(0)
    return g if not g.is_empty and g.area > 0.5 else None
def partes(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g]
    return [q for q in getattr(g, 'geoms', []) for q in partes(q)] if hasattr(g, 'geoms') else []
def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
def zona(els):
    """400 m a cada lado de los ejes del corredor + La Hacienda, Unicentro, Javeriana e Icesi enteros."""
    ejes = []
    # (nombre, tipos, lat min, lat max): ejes que pide el proyecto, con sus tramos
    LAT_FIN = 3.33850 - 500 / 110574  # 500 m al sur del cruce Canasgordas - Carrera 125 (entrada sur de la Icesi)
    for nom, tipos, a, b, lomin, lomax in [
        ('Calle 13', {'secondary', 'primary', 'tertiary'}, 3.3640, 3.3985, -76.5400, -76.5350),
        ('Calle 16', {'secondary', 'tertiary', 'primary'}, 3.3636, 3.3985, -76.5330, -76.5270),
        ('Carrera 70', {'tertiary', 'secondary', 'primary'}, 3.3905, 3.3945, -76.5388, -76.5235),
        ('Calle 18', {'secondary'}, LAT_FIN - .002, 3.3645, -76.5340, -76.5290)]:
        n = 0
        for e in els:
            t = e.get('tags', {})
            if e['type'] == 'way' and t.get('name') == nom and t.get('highway') in tipos:
                c = LineString(linea(e)).intersection(box(*xy(lomin, a), *xy(lomax, b)))
                if not c.is_empty: ejes.append(c); n += 1
        assert n, 'sin eje ' + nom
    por = {(e['type'], e['id']): e for e in els}
    enteros = [poligono(por['relation', i]) for i in (9138199, 6784907, 6784925)]  # La Hacienda, Icesi, Javeriana
    uni = [poligono(e) for e in els if e.get('tags', {}).get('shop') == 'mall' and 'unicentro' in norm(e['tags'].get('name')) and e['type'] != 'node']
    assert all(enteros) and uni, 'falta un poligono de referencia'
    z = unary_union([unary_union(ejes).buffer(400)] + [p.buffer(60) for p in enteros + uni])
    z = z.buffer(200).buffer(-200)  # rellena el hueco entre las Calles 13 y 16
    z = z.intersection(box(-9e4, xy(LON0, LAT_FIN)[1], 9e4, 9e4))
    z = max(partes(z), key=lambda p: p.area)
    return Polygon(z.exterior).simplify(2)
