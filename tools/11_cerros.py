"""Relieve real de los alrededores (Terrain Tiles de AWS, z11) -> juego/src/datos/cerros.json: rejilla de alturas en metros sobre la base de la zona."""
import io, json, math, urllib.request as u, concurrent.futures as cf
import numpy as np
from PIL import Image
from comun import *
ZM = 11; n = 2 ** ZM
def tl(lon, lat): return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
R, P = 22000, 220
x0, y0 = tl(*lonlat(-R - 500, R + 500)); x1, y1 = tl(*lonlat(R + 500, -R - 500)); X0, Y0 = int(x0), int(y0)
ts = [(x, y) for x in range(X0, int(x1) + 1) for y in range(Y0, int(y1) + 1)]
def b(t):
    a = np.asarray(Image.open(io.BytesIO(u.urlopen(u.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{ZM}/{t[0]}/{t[1]}.png', headers={'User-Agent': 'city-map-builder/1.0'}), timeout=60).read())).convert('RGB'), 'float32'); return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
M = np.zeros(((int(y1) - Y0 + 1) * 256, (int(x1) - X0 + 1) * 256), 'float32')
with cf.ThreadPoolExecutor(8) as x:
    for t, a in zip(ts, x.map(b, ts)): M[(t[1] - Y0) * 256:(t[1] - Y0 + 1) * 256, (t[0] - X0) * 256:(t[0] - X0 + 1) * 256] = a
def alt(x, y):
    a, c = tl(*lonlat(x, y)); i, j = int((c - Y0) * 256), int((a - X0) * 256); return float(M[i - 1:i + 2, j - 1:j + 2].mean())
from shapely.geometry import Point
z = zona(cargar()); base = np.median([alt(*z.representative_point().coords[0])] + [alt(x, y) for x, y in z.exterior.coords[::8]])
k = int(2 * R / P) + 1; H = []
for i in range(k):
    for j in range(k):
        x, y = -R + j * P, R - i * P; d = z.distance(Point(x, y)); f = min(1, max(0, (d - 350) / 2500)); f = f * f * (3 - 2 * f)
        H.append(round((alt(x, y) - base) * f - (0 if d > 350 else 3)))  # dentro de la zona el juego es plano
(RAIZ / 'juego/src/datos/cerros.json').write_text(json.dumps(dict(r=R, p=P, n=k, h=H), separators=(',', ':'))); print('base', base, 'msnm; min/max', min(H), max(H), k * k, 'teselas', len(ts))
print('altura real en la zona, extremos', [(round(alt(x, y))) for x, y in z.exterior.coords[::12]])
