"""Fecha de la ultima edicion en OSM de cada negocio -> data/raw/osm_fechas.json (sin datos de usuarios)"""
import json, pathlib, time, urllib.request, urllib.parse
R = pathlib.Path(__file__).resolve().parent.parent / 'data'
q = '[out:json][timeout:120][bbox:3.330,-76.546,3.405,-76.518];(' + ''.join(f'nwr["{k}"]["name"];' for k in ('shop', 'amenity', 'office', 'leisure', 'healthcare', 'tourism', 'craft', 'landuse', 'building')) + ');out meta;'
for u in ['https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']:
    try:
        r = urllib.request.Request(u, urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'city-map-builder/1.0'})
        d = json.loads(urllib.request.urlopen(r, timeout=150).read()); assert d['elements'] and not d.get('remark'); break
    except Exception as e: print('fallo', u, e); time.sleep(5)
else: raise SystemExit('No se pudo descargar')
f = {e['type'][0] + str(e['id']): max(e['timestamp'][:10], (e['tags'].get('check_date') or '')[:10]) for e in d['elements']}
(R / 'raw/osm_fechas.json').write_text(json.dumps(f), encoding='utf8'); print(len(f), 'fechas')
