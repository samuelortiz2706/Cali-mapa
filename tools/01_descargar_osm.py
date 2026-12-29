"""Descarga OSM (Overpass) a data/raw/osm.json. Uso: python tools/01_descargar_osm.py [S W N E]"""
import sys, json, time, urllib.request, urllib.parse, pathlib
RAW = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'raw'
b = [float(x) for x in sys.argv[1:5]] or [3.318, -76.560, 3.405, -76.510]
bb = ','.join(map(str, b))
# Todo lo etiquetado en la zona, con geometria completa, mas los nodos de las vias (para la topologia)
q = f'[out:json][timeout:240][bbox:{bb}];(nwr[~"."~"."];);out body geom;'
for url in ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter']:
    for intento in range(2):
        try:
            r = urllib.request.Request(url, urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'city-map-builder/1.0', 'Accept': '*/*'})
            t = urllib.request.urlopen(r, timeout=300).read()
            d = json.loads(t)
            if d.get('remark'): raise RuntimeError(d['remark'])
            assert d['elements']
            (RAW / 'osm.json').write_bytes(t)
            print(url, len(t), 'bytes', len(d['elements']), 'elementos', d['osm3s']); sys.exit()
        except Exception as e:
            print('fallo', url, e); time.sleep(8)
sys.exit('No se pudo descargar OSM')
