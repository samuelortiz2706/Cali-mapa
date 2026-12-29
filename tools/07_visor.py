"""Genera mapa.html (un solo archivo, sin red)."""
import numpy as np
from comun import *
M = json.loads((DATA / 'mapa.json').read_text(encoding='utf8')); N = json.loads((DATA / 'negocios.json').read_text(encoding='utf8')); N += json.loads((DATA / 'negocios_sin_confirmar.json').read_text(encoding='utf8')); V = json.loads((DATA / 'verificacion.json').read_text(encoding='utf8'))
# inversa polinomica para mostrar lat/lon en el visor
a, b, c, d = (min(M['zona'][::2]), min(M['zona'][1::2]), max(M['zona'][::2]), max(M['zona'][1::2]))
X, Y = [v.ravel() for v in np.meshgrid(np.linspace(a, c, 30), np.linspace(b, d, 60))]; lo, la = lonlat(X, Y)
p = np.linalg.lstsq(np.c_[Y / 1e5, X * X / 1e10, Y * Y / 1e10], la - LAT0, rcond=None)[0]; q = np.linalg.lstsq(np.c_[X / 1e5, X * Y / 1e10], lo - LON0, rcond=None)[0]
inv = dict(lat0=LAT0, lon0=LON0, a=p[0] / 1e5, b=p[1] / 1e10, e=p[2] / 1e10, c=q[0] / 1e5, d=q[1] / 1e10)
err = max(np.abs(LAT0 + inv['a'] * Y + inv['b'] * X * X + inv['e'] * Y * Y - la).max(), np.abs(LON0 + inv['c'] * X + inv['d'] * X * Y - lo).max()) * 111320; assert err < .01, err
pos = {n: v['p'][2 * i:2 * i + 2] for v in M['vias'] for i, n in enumerate(v['nd'])}
for v in M['vias']: del v['nd']
D = {k: M[k] for k in ('meta', 'zona', 'vias', 'edificios', 'areas', 'lineas', 'puntos', 'barrios', 'mio')}
D |= dict(inv=inv, negocios=[{k: v for k, v in n.items() if v != '' and k not in ('id', 'lat', 'lon', 'vigencia')} | ({'d': 1} if n['vigencia'] != 'confirmado' else {}) for n in N], control=[dict(x=c['x'], y=c['y'], n=c['cruce']) for c in V['intersecciones']], ruta=[w for n in V['rutas'][0]['nodos'] for w in pos[n]])
j = json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
(RAIZ / 'mapa.html').write_text((RAIZ / 'tools/visor_plantilla.html').read_text(encoding='utf8').replace('/*DATOS*/', j), encoding='utf8')
print('mapa.html', round((RAIZ / 'mapa.html').stat().st_size / 1e6, 2), 'MB; error de la inversa', err, 'm')
