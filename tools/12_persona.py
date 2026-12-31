"""Persona CC0 de MakeHuman -> juego/src/datos/persona.bin (+ json): cuerpo, ropa sacada de la malla y esqueleto reducido."""
import json, sys, numpy as np, collections
from pathlib import Path
from comun import RAIZ
S = Path(sys.argv[1]); V, UV, F, FT, gr, g = [], [], [], [], [], ''
for l in open(S / 'base.obj', encoding='utf8'):
    a = l.split()
    if not a: continue
    if a[0] == 'v': V.append([float(x) for x in a[1:4]])
    elif a[0] == 'g': g = a[1]
    elif a[0] == 'f': F.append([int(x.split('/')[0]) - 1 for x in a[1:]]); gr.append(g)
V = np.array(V); N0 = len(V)
def tgt(n, w):
    for l in open(S / f'{n}.target', encoding='utf8'):
        a = l.split()
        if len(a) == 4 and a[0] != '#': V[int(a[0])] += w * np.array([float(x) for x in a[1:]])
# personaje principal: rostro ancho y lleno, mandibula redonda, sonrisa abierta y cuerpo macizo, segun la foto de referencia
RASGOS = {'caucasian-male-young': .72, 'african-male-young': .08, 'asian-male-young': .20, 'universal-male-young-averagemuscle-averageweight': .45, 'universal-male-young-averagemuscle-maxweight': .25, 'universal-male-young-maxmuscle-averageweight': .30,
  'neck-scale-horiz-incr': .35}
NOM = sys.argv[2] if len(sys.argv) > 2 else 'persona' # 'hombre' y 'mujer': cuerpos genericos para los peatones
# rasgos de la cabeza ajustados por minimos cuadrados a puntos medidos en la foto de frente
if NOM == 'mujer': RASGOS = {'caucasian-female-young': .62, 'african-female-young': .18, 'asian-female-young': .20, 'universal-female-young-averagemuscle-averageweight': 1}
elif NOM == 'hombre': RASGOS = {'caucasian-male-young': .60, 'african-male-young': .22, 'asian-male-young': .18, 'universal-male-young-averagemuscle-averageweight': 1}
else: RASGOS.update(json.load(open(RAIZ / 'tools/rostro.json')))
for n, w in RASGOS.items(): tgt(n, w)
sk = json.load(open(S / 'default.mhskel', encoding='utf8')); W = json.load(open(S / 'default_weights.mhw', encoding='utf8'))['weights']; J = {k: V[v].mean(0) for k, v in sk['joints'].items()}; B = sk['bones']
H = [('cadera', None, 'spine05'), ('col1', 'cadera', 'spine04'), ('col2', 'col1', 'spine02'), ('cuello', 'col2', 'neck01'), ('cabeza', 'cuello', 'head')]
for s, m in (('I', 'L'), ('D', 'R')): H += [(f'clav{s}', 'col2', f'clavicle.{m}'), (f'brazo{s}', f'clav{s}', f'upperarm01.{m}'), (f'ante{s}', f'brazo{s}', f'lowerarm01.{m}'), (f'mano{s}', f'ante{s}', f'wrist.{m}'), (f'dedos{s}', f'mano{s}', f'finger3-1.{m}'), (f'dedob{s}', f'dedos{s}', f'finger3-2.{m}'), (f'pulgar{s}', f'mano{s}', f'finger1-2.{m}'), (f'muslo{s}', 'cadera', f'upperleg01.{m}'), (f'pierna{s}', f'muslo{s}', f'lowerleg01.{m}'), (f'pie{s}', f'pierna{s}', f'foot.{m}'), (f'punta{s}', f'pie{s}', f'toe3-1.{m}')]
ix = {h[0]: i for i, h in enumerate(H)}; org = {h[2]: h[0] for h in H}
def mapa(b):
    import re
    s = 'I' if b.endswith('.L') else 'D'
    m = re.match(r'finger([2-5])-(\d)', b)
    if m: return ('dedos' if m[2] == '1' else 'dedob') + s
    if re.match(r'finger1-[23]', b): return 'pulgar' + s
    if b.startswith('toe'): return 'punta' + s
    if b.startswith('spine05') or b.startswith('pelvis') or b == 'root': return 'cadera'
    while b:
        if b in org: return org[b]
        b = B[b]['parent']
    return 'cadera'
P = np.zeros((N0, len(H)))
for b, l in W.items():
    k = ix[mapa(b)]
    for i, w in l: P[i, k] += w
P[P.sum(1) == 0, 0] = 1; P /= P.sum(1, keepdims=True); pj = np.array([J[B[h[2]]['head']] for h in H]); dom = P.argmax(1)
def normales(X, f):
    n = np.zeros_like(X)
    for q in f:
        a = np.cross(X[q[2]] - X[q[0]], X[q[-1]] - X[q[1]])
        for i in q: n[i] += a
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
cu = [f for f, q in zip(F, gr) if q == 'body']; ojos = [f for f, q in zip(F, gr) if q in ('helper-l-eye', 'helper-r-eye')]; pes = [f for f, q in zip(F, gr) if 'eyelashes' in q]
NB = normales(V, cu); piso = V[[i for f in cu for i in f]][:, 1].min(); y = V[:, 1]
vec = collections.defaultdict(set)
for f in cu:
    for a, b in zip(f, f[1:] + f[:1]): vec[a].add(b); vec[b].add(a)
def alisa(X, idx, n, l=.5):
    X = X.copy(); idx = [i for i in idx if vec[i]]
    for _ in range(n):
        Y = X.copy()
        for i in idx: Y[i] = X[i] * (1 - l) + l * X[list(vec[i])].mean(0)
        X = Y
    return X
nom = lambda *n: [ix[a + s] for a in n for s in 'ID']; suma = lambda *n: P[:, [ix[a] if a in ix else 0 for a in n]].sum(1)
br = P[:, nom('brazo')].sum(1); an = P[:, nom('ante', 'mano', 'dedos', 'dedob', 'pulgar')].sum(1); pi = P[:, nom('pie', 'punta')].sum(1); pn = P[:, nom('muslo', 'pierna')].sum(1); ca = suma('cabeza') + suma('cuello')
def lon(i, a, b): q = pj[ix[b]] - pj[ix[a]]; return ((V[i] - pj[ix[a]]) @ q) / (q @ q)
bz = np.array([max(lon(i, 'brazoI', 'anteI'), 0) if V[i, 0] > 0 else max(lon(i, 'brazoD', 'anteD'), 0) for i in range(N0)]); cint = pj[ix['cadera'], 1] + .55; cue = pj[ix['cuello'], 1]
def region(c): return [f for f in cu if all(c(i) for i in f)]
camF = region(lambda i: y[i] > cint - 1.45 and ca[i] < .93 and an[i] < .45 and not (br[i] > .5 and bz[i] > .80) and y[i] < cue + .75)
panF = region(lambda i: y[i] < cint + .15 and y[i] > piso + (5.0 if NOM == 'persona' else .75) and br[i] + an[i] < .1); zapF = region(lambda i: pi[i] > .25 and y[i] < piso + 1.05)
idx0 = {i for f in cu for i in f}; cab = pj[ix['cabeza']]; ctop = y[[i for f in cu for i in f]].max(); cz = V[[i for i in range(13380) if y[i] > ctop - 1.6]][:, 2].mean()
_c = [i for i in idx0 if ca[i] > .8]; _e = max(_c, key=lambda i: V[i, 0]); ore = np.array([V[_e, 1], V[_e, 2]]) # oreja
def linea_pelo(i): # dm por dentro del borde del pelo; el shader usa la misma funcion en metros
    d = V[i, 2] - cz; h = ctop - y[i]; a = min(1, max(0, (.50 - d) / .35)); b = min(1, max(0, (-.05 - d) / .45)); L = .60 + .62 * a * a * (3 - 2 * a) + .80 * b * b * (3 - 2 * b)
    o = 9 if abs(V[i, 0]) < .5 else np.hypot((y[i] - ore[0] + .02) / 1.15, V[i, 2] - ore[1] - .02) - .34
    return min(L - h, o)
pelF = region(lambda i: ca[i] > .6 and linea_pelo(i) > -.18)
idx = lambda f: sorted({i for q in f for i in q})
OUT = []; K = dict(piel=0, camisa=1, pantalon=2, zapato=3, pelo=4, ojo=5, pestana=6, suela=7, diente=8)
def pieza(k, f, X, col=None):
    OUT.append((K[k], f, X, normales(X, f), col))
ocu = set()
tapa = lambda i: (camb(i) or panb(i) or (ca[i] > .6 and linea_pelo(i) > .2) or pi[i] > .55)
def camb(i): return i in S_c and y[i] > cint - .7 and y[i] < cue - .75 and not (br[i] > .5 and bz[i] > .42)
def panb(i): return y[i] < cint + .05 and y[i] > piso + (6.3 if NOM == 'persona' else 1.25) and br[i] + an[i] < .1
S_c = {i for q in camF for i in q}
def interior(f): # caras de piel tapadas por la ropa, con margen en los bordes
    v = {i for q in f for i in q}; b = {i for q in cu if tuple(q) not in S_ for i in q} & v; return v - b
pie_ = {i for q in zapF for i in q}
for f in (camF, panF, zapF, pelF):
    S_ = {tuple(q) for q in f}; v = interior(f); v2 = {i for i in v if all(j in v for j in vec[i])}; ocu |= v2
ocu = {i for i in idx0 if tapa(i)}
# cavidad de la boca y fosas: piel de la cabeza cuya normal mira hacia adentro
frente = {}
for f in cu:
    if ca[f[0]] > .9:
        q = V[f].mean(0); kx, ky = round(q[0] / .09), round(q[1] / .09)
        if q[2] > cz: frente[kx, ky] = max(frente.get((kx, ky), -99), q[2])
def dentro(f):
    if ca[f[0]] <= .9: return False
    q = V[f].mean(0); return q[2] > cz + .1 and abs(q[0]) < .42 and q[2] < frente.get((round(q[0] / .09), round(q[1] / .09)), -99) - .22
piel = [f for f in cu if not all(i in ocu for i in f) and not all(i in pie_ for i in f) and not dentro(f)]
col = np.ones((N0, 3)); pieza('piel', piel, V)
idx = lambda f: sorted({i for q in f for i in q})
def reduce_(X, f, meta, quieto=()):
    """Colapsa aristas (cuadricas) sin crear vertices: se conservan pesos y normales originales. El borde queda fijo."""
    import heapq
    T = [t for q in f for t in ([(q[0], q[1], q[2])] + ([(q[0], q[2], q[3])] if len(q) == 4 else []))]; viva = [True] * len(T); de = collections.defaultdict(set); ar = collections.Counter(); Q = collections.defaultdict(lambda: np.zeros((4, 4)))
    def nn(t): return np.cross(X[t[1]] - X[t[0]], X[t[2]] - X[t[0]])
    for k, t in enumerate(T):
        n = nn(t); l = np.linalg.norm(n) + 1e-12; p = np.append(n / l, -(n / l) @ X[t[0]])
        for i in t: de[i].add(k); Q[i] += np.outer(p, p) * l
        for a, b in ((0, 1), (1, 2), (2, 0)): ar[frozenset((t[a], t[b]))] += 1
    fijo = {i for e, c in ar.items() if c != 2 for i in e} | set(quieto); ver = collections.Counter(); h = []
    def mete(a, b):
        if a in fijo: return
        v = np.append(X[b], 1); heapq.heappush(h, (float(v @ (Q[a] + Q[b]) @ v) + 1e-4 * float(((X[a] - X[b]) ** 2).sum()) + 2e-3 * float(np.abs(P[a] - P[b]).sum()), a, b, ver[a], ver[b]))
    vecs = lambda i: {j for k in de[i] for j in T[k]} - {i}
    for e in ar: a, b = tuple(e); mete(a, b); mete(b, a)
    n = len(T)
    while n > meta and h:
        _, a, b, va, vb = heapq.heappop(h)
        if va != ver[a] or vb != ver[b] or b not in vecs(a) or len(vecs(a) & vecs(b)) != 2: continue
        cam = [(k, tuple(b if i == a else i for i in T[k])) for k in de[a] if b not in T[k]]; ok = True
        for k, t in cam:
            u, w = nn(T[k]), nn(t)
            if u @ w < .5 * np.linalg.norm(u) * np.linalg.norm(w) or np.linalg.norm(w) < 1e-7: ok = False; break
        if not ok: continue
        for k in list(de[a]):
            if b in T[k]:
                viva[k] = False; n -= 1
                for i in T[k]: de[i].discard(k)
        for k, t in cam: T[k] = t; de[b].add(k)
        del de[a]; Q[b] = Q[b] + Q[a]; ver[a] += 1; ver[b] += 1
        for j in vecs(b): mete(b, j); mete(j, b)
    return [t for t, v in zip(T, viva) if v]
# parpados y labios se conservan completos
_o = [V[idx([f for f, q in zip(F, gr) if q == g])].mean(0) for g in ('helper-l-eye', 'helper-r-eye')]; rasgo = [i for i in idx0 if ca[i] > .9 and V[i, 2] > cz + .3 and (min(((V[i, 0] - o[0]) / .24) ** 2 + ((V[i, 1] - o[1]) / .16) ** 2 for o in _o) < 1 or (V[i, 0] / .36) ** 2 + ((V[i, 1] - _o[0][1] + .76) / .16) ** 2 < 1)]; print('fijos', len(rasgo))
k_, f_, X_, n_, c_ = OUT[0]; OUT[0] = (k_, reduce_(X_, f_, 8300, rasgo), X_, n_, c_)
C1 = alisa(V, idx(camF), 7) + NB * .11
if NOM == 'mujer': # la camiseta cae recta sobre el pecho, sin tocar hombros ni mangas
    lz = (np.clip(1 - br * 5, 0, 1) * np.clip((V[:, 2] - cz + .9) / .5, 0, 1) * np.clip((cue - .75 - y) / .5, 0, 1))[:, None]; C1 = C1 * (1 - lz) + (alisa(V, idx(camF), 60) + NB * .11 + np.array([0, 0, .30])) * lz
tor = np.clip(1 - np.abs(y - (cint - .1)) / 1.6, 0, 1)[:, None]; C1 += NB * .09 * tor; C1 += NB * (.06 * np.clip((bz - .1) * 2, 0, 1) * (br > .4))[:, None]
P1 = alisa(V, idx(panF), 4) + NB * .13; baja = np.clip((cint - 1.2 - y) / 3.2, 0, 1)[:, None]; P1 += NB * (.42 if NOM == 'persona' else .16) * baja * np.array([1, .25, 1])
Z1 = alisa(V, idx(zapF), 22, .6) + NB * .15; Z1[:, 1] = np.maximum(Z1[:, 1], piso + .0)
pieza('camisa', camF, C1); pieza('pantalon', panF, P1); H1 = alisa(V, idx(pelF), 3) + NB * .13; pieza('pelo', pelF, H1); pieza('ojo', ojos, V); dien = [f for f, q in zip(F, gr) if q in ('helper-upper-teeth', 'helper-lower-teeth')]
def zapato(s):
    a, t = pj[ix['pie' + s]], pj[ix['punta' + s]]; d = np.array([t[0] - a[0], 0, t[2] - a[2]]); d /= np.linalg.norm(d); lat = np.array([d[2], 0, -d[0]]); X, Q, w, tipo = [], [], [], []; nz, nt = 26, 22
    for i in range(nz + 1):
        u = i / nz; z = -.62 + 2.55 * (1 - np.cos(u * np.pi)) / 2; ex = np.sin(np.clip(u, .0, 1) * np.pi) ** .38 if 0 < i < nz else .02
        an = (.36 + .13 * np.exp(-((u - .70) / .22) ** 2) - .03 * np.exp(-((u - .42) / .16) ** 2)) * ex; al = np.interp(u, [0, .06, .2, .38, .5, .7, .9, 1], [.35, .92, 1.12, 1.06, .80, .52, .42, .16]); su = .05 * max(0, u - .75) * 4 * .35
        for j in range(nt):
            g = 2 * np.pi * j / nt; c, q = np.cos(g), np.sin(g); x = np.sign(c) * abs(c) ** .75 * an * (1 - .32 * max(q, 0) ** 2 * (al > .6)); h = (.5 + .5 * np.sign(q) * abs(q) ** (.6 if q > 0 else .22)) * al + su * (1 if q < 0 else .4); sl = .13 if h < .16 + su else 0
            X.append(np.array([a[0], piso, a[2]]) + d * z + lat * x * (1 + .10 * (sl > 0)) + np.array([0, h, 0])); r = np.zeros(len(H)); f = min(1, max(0, (z - 1.05) / .3)); r[ix['punta' + s]] = f; r[ix['pie' + s]] = 1 - f; w.append(r); tipo.append(7 if h < .17 + su else 3)
    for i in range(nz):
        for j in range(nt): p = i * nt; k = (j + 1) % nt; Q.append([p + j, p + k, p + nt + k, p + nt + j])
    return np.array(X), Q, np.array(w), tipo
EX = [zapato(s) for s in 'ID']
esc = 1.76 / (ctop - piso); vs, ns, ks, bi, bw, I = [], [], [], [], [], []
for k, f, X, n, _ in OUT:
    m = {}
    if k == 5: n = normales(X, f)
    for q in f:
        for i in q:
            if i not in m:
                m[i] = len(vs); vs.append(X[i]); ns.append(n[i]); ks.append(k); o = np.argsort(-P[i])[:4]; w = P[i, o]; w = np.round(w / w.sum() * 255).astype(int); w[0] += 255 - w.sum(); bi.append(o); bw.append(w)
        I += [m[q[0]], m[q[1]], m[q[2]]]
        if len(q) == 4: I += [m[q[0]], m[q[2]], m[q[3]]]
for X, Q, w, tipo in EX:
    n = normales(X, Q); c = X.mean(0); sg = 1 if np.mean([(n[i] @ (X[i] - c)) for i in range(len(X))]) > 0 else -1; o0 = len(vs)
    for i in range(len(X)): vs.append(X[i]); ns.append(n[i] * sg); ks.append(tipo[i]); o = np.argsort(-w[i])[:4]; bi.append(o); q = np.round(w[i][o] * 255).astype(int); q[0] += 255 - q.sum(); bw.append(q)
    for q in Q: a, b, c_, d = [k + o0 for k in (q if sg > 0 else q[::-1])]; I += [a, b, c_, a, c_, d]
O = np.array([0, piso, 0]); vs = (np.array(vs) - O) * esc; pj = (pj - O) * esc; assert len(vs) < 65536
b = b''.join([(vs * 10000).round().astype('<i2').tobytes(), (np.array(ns) * 127).round().astype('i1').tobytes(), np.array(ks, 'u1').tobytes(), np.array(bi, 'u1').tobytes(), np.array(bw, 'u1').tobytes()]); b += b'\0' * (len(b) % 2) + np.array(I, '<u2').tobytes()
R = RAIZ / 'juego/src/datos'; (R / f'{NOM}.bin').write_bytes(b)
json.dump(dict(nv=len(vs), ni=len(I), huesos=[[h[0], ix[h[1]] if h[1] else -1, [round(float(x), 4) for x in q]] for h, q in zip(H, pj)], oreja=[round(float((ore[0] - piso) * esc), 4), round(float(ore[1] * esc), 4)], cz=round(float(cz * esc), 4), ojo=[round(float(x), 4) for x in (V[[i for f in ojos for i in f]].mean(0) - O) * esc], ojos=[[round(float(x), 4) for x in (V[idx([f for f, q in zip(F, gr) if q == g])].mean(0) - O) * esc] for g in ('helper-l-eye', 'helper-r-eye')]), open(R / f'{NOM}.json', 'w'))
cr = np.concatenate([V[idx(piel)], H1[idx(pelF)]])
for h in (.0, .02, .04, .06, .08, .10, .12):
    q = cr[np.abs((ctop - cr[:, 1]) * esc - h) < .008]
    if len(q): print('corte', h, 'x', round(np.abs(q[:, 0]).max() * esc, 4), 'z', round(q[:, 2].min() * esc, 4), round(q[:, 2].max() * esc, 4))
bo = V[idx(dien)]; print('dientes', len(dien), (bo.min(0) - O) * esc, (bo.max(0) - O) * esc)
print('vertices', len(vs), 'triangulos', len(I) // 3, {n: len(f) for n, f in (('piel', piel), ('camisa', camF), ('pantalon', panF), ('zapato', zapF), ('pelo', pelF))}, 'MB', len(b) / 1e6); print({h[0]: q.round(2).tolist() for h, q in zip(H, pj)})
