"""Texturas CC0 de Poly Haven empaquetadas: <i>_c.jpg = color con algo de AO; <i>_n.jpg = normal x, normal y, rugosidad."""
import io, json, urllib.request as u, concurrent.futures as cf
import numpy as np
from PIL import Image
from comun import RAIZ
L = 'asphalt_04 concrete_floor_worn_001 concrete_pavement leafy_grass forrest_ground_01 dry_ground_01 pavement_06 brick_wall_003 painted_plaster_wall clay_roof_tiles_02 corrugated_iron_02 brushed_concrete bark_brown_02'.split()
D = RAIZ / 'juego/src/tex'; D.mkdir(parents=True, exist_ok=True)
G = lambda q: u.urlopen(u.Request(q, headers={'User-Agent': 'city-map-builder/1.0'}), timeout=60).read()
def b(F, *ks):
    k = next(k for k in ks if k in F); return Image.open(io.BytesIO(G(F[k]['1k']['jpg']['url']))).convert('RGB')
def h(a):
    i, n = a
    F = json.loads(G(f'https://api.polyhaven.com/files/{n}')); c, nr = b(F, 'Diffuse', 'diffuse', 'col_01', 'col_1'), b(F, 'nor_gl')
    if 'arm' in F: arm = b(F, 'arm')
    else: r = b(F, 'Rough').convert('L'); arm = Image.merge('RGB', (b(F, 'AO').convert('L') if 'AO' in F else Image.new('L', r.size, 255), r, r))
    C, N, A = [np.asarray(x.resize((1024, 1024)), 'float32') for x in (c, nr, arm)]
    C = C * (.45 + .55 * A[..., :1] / 255); N = N.copy(); N[..., 2] = A[..., 1]
    Image.fromarray(C.clip(0, 255).astype('uint8')).save(D / f'{i}_c.jpg', quality=84); Image.fromarray(N.astype('uint8')).save(D / f'{i}_n.jpg', quality=88, subsampling=0)
    l = ((C / 255) ** 2.2).mean((0, 1)); info = json.loads(u.urlopen(u.Request(f'https://api.polyhaven.com/info/{n}', headers={'User-Agent': 'city-map-builder/1.0'}), timeout=60).read())
    return dict(n=n, med=[round(float(x), 4) for x in l], m=round(info.get('dimensions', [2000])[0] / 1000, 2), autor=', '.join(info['authors']))
with cf.ThreadPoolExecutor(6) as x: R = list(x.map(h, enumerate(L)))
(D / 'info.json').write_text(json.dumps(R, indent=1), encoding='utf8'); print(*R, sep='\n'); print(sum(f.stat().st_size for f in D.iterdir()) / 1e6, 'MB')
