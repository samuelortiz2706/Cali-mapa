"""Alturas de Google Open Buildings 2.5D Temporal (2023, CC BY 4.0): recorta la zona a data/raw/alturas_2023.tif"""
import json, pathlib, urllib.request as u, urllib.parse as p, concurrent.futures as cf, os
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
import rasterio
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds
from rasterio.merge import merge
S, W, N, E = 3.330, -76.546, 3.402, -76.520
RAW = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'raw'
B = 'https://storage.googleapis.com/storage/v1/b/open-buildings-temporal-data/o?'
names, tok = [], ''
while True:
    q = dict(prefix='v1/geotiffs/8e30c_2023_06_30/', maxResults=1000)
    if tok: q['pageToken'] = tok
    r = json.loads(u.urlopen(B + p.urlencode(q), timeout=60).read())
    names += [i['name'] for i in r.get('items', []) if i['name'].endswith('.tif')]
    tok = r.get('nextPageToken')
    if not tok: break
print(len(names), 'teselas en la celda')
def prueba(n):
    try:
        with rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/' + n) as d:
            a = transform_bounds('EPSG:4326', d.crs, W, S, E, N); b = d.bounds
            return n if a[0] < b.right and a[2] > b.left and a[1] < b.top and a[3] > b.bottom else None
    except Exception as e: return 'ERR ' + str(e)[:80]
with cf.ThreadPoolExecutor(12) as ex: res = [x for x in ex.map(prueba, names) if x]
print(res)
ds = [rasterio.open('/vsicurl/https://storage.googleapis.com/open-buildings-temporal-data/' + n) for n in res if not n.startswith('ERR')]
d = ds[0]; print(d.crs, d.res, d.descriptions, d.dtypes, d.nodata)
a = transform_bounds('EPSG:4326', d.crs, W, S, E, N)
arr, tr = merge(ds, bounds=a)
# Se guarda compacto: 1 de cada 2 pixeles (1 m; el dato real del modelo es de ~4 m).
# Banda 1 = altura en decimetros; banda 2 = presencia de edificio en % (0 donde no hay dato)
import numpy as np
h, pr = arr[1, ::2, ::2], arr[2, ::2, ::2]
sal = np.stack([np.where(h > 0, h * 10, 0), np.where(pr > 0, pr * 100, 0)]).round().astype('uint16')
tr = tr * rasterio.Affine.scale(2)
prof = dict(driver='GTiff', height=sal.shape[1], width=sal.shape[2], count=2, dtype='uint16', crs=d.crs, transform=tr, compress='deflate', predictor=2)
with rasterio.open(RAW / 'alturas_2023.tif', 'w', **prof) as o:
    o.write(sal)
print(sal.shape, sal.max(axis=(1, 2)))
