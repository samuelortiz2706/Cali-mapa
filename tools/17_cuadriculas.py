"""Divide el mapa en cuadriculas de 400 x 400 m para modelarlas una por una. Escribe data/cuadriculas.json; el campo 'estado' se conserva al volver a correr.
La primera, 0,0, contiene la unidad El Parque y el edificio de Smart Fit."""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent; L, X0, Y0 = 400, 300, 3220
D = json.load(open(R / 'juego/src/datos/mundo.json', encoding='utf8')); S = R / 'data/cuadriculas.json'
viejo = {c['id']: c for c in json.load(open(S, encoding='utf8'))['cuadriculas']} if S.exists() else {}; C = {}
def pon(x, y, k): c = C.setdefault((int((x - X0) // L), int((y - Y0) // L)), dict(edificios=0, negocios=0)); c[k] += 1
vis = {i for c in D['ch'].values() for i in c['e']}
for i in vis: r = D['ed'][i][0][0]; n = len(r) / 2; pon(sum(r[::2]) / n / 100, sum(r[1::2]) / n / 100, 'edificios')
for q in D['neg']: pon(q[2], q[3], 'negocios')
o = sorted(C, key=lambda k: (max(abs(k[0]), abs(k[1])), k)); l = [dict(id=f'{i},{j}', x=[X0 + i * L, X0 + i * L + L], y=[Y0 + j * L, Y0 + j * L + L], **C[i, j], estado=viejo.get(f'{i},{j}', {}).get('estado', 'pendiente')) for i, j in o]
S.write_text(json.dumps(dict(lado=L, cuadriculas=l), ensure_ascii=False, indent=1), encoding='utf8'); print(len(l), 'cuadriculas', l[0])
