import * as T from 'three';
import datos from './datos/mundo.json';
import { Malla, K, C, hex, type Col } from './malla';
import { matMundo, encadena, U } from './material';
export const D: any = datos;
export const CAT: Record<string, [string, string, string]> = { // fondo, texto, toldo
  restaurante: ['#8c1f28', '#fff4dc', '#a8323a'], comida_rapida: ['#e2541b', '#fff', '#f0b323'], cafe: ['#4a2f1d', '#f3dfbf', '#6b4226'], panaderia: ['#f2c14e', '#4a2500', '#b5651d'], bar: ['#2b1836', '#ffd7f5', '#45214f'], discoteca: ['#170c26', '#ff7bd5', '#2b1450'], supermercado: ['#1f7a3d', '#fff', '#2f9a50'], tienda: ['#f5f1e6', '#1f5f38', '#3d8f58'], licores: ['#5a1530', '#ffe6b0', '#741d3f'], ropa: ['#f4f2ef', '#1c1c1c', '#30343a'], belleza: ['#d98aa8', '#3b1024', '#c96f93'], drogueria: ['#ffffff', '#007a55', '#0a8f66'], clinica: ['#f4f8fb', '#0b5a8a', '#3b86b5'], consultorio: ['#eaf2f4', '#1f5966', '#5d99a6'], odontologia: ['#e6f6f6', '#0c6b6b', '#4aa3a2'], optica: ['#22454f', '#fff', '#3c7a89'], mascotas: ['#f3a63b', '#3d2200', '#d9852b'], banco: ['#123f77', '#fff', '#1d4e89'], cajero: ['#123f77', '#fff', '#1d4e89'], gimnasio: ['#17191c', '#ffc22e', '#2a2d31'], deporte: ['#2d6a2e', '#fff', '#3f8440'], taller: ['#30353a', '#ffcf3f', '#4a4f55'], vehiculos: ['#e9ebee', '#1d2730', '#5a636c'], gasolinera: ['#c2261b', '#fff', '#c2261b'], lavadero: ['#1f7fb0', '#fff', '#3aa0c9'], hotel: ['#1f2f4d', '#f1d9a0', '#2f4674'], colegio: ['#f0b429', '#2b2100', '#d99a14'], universidad: ['#5b3a12', '#fff3d6', '#7a4b12'], educacion: ['#3e5c8a', '#fff', '#55749f'], iglesia: ['#efe9dc', '#4a3f35', '#8a7a66'], centro_comercial: ['#7a1666', '#fff', '#9b2a86'], hogar: ['#7a4a2c', '#fff1e0', '#9a6b4f'], tecnologia: ['#143a5e', '#d9efff', '#2f649a'], papeleria: ['#efe6f5', '#4b3566', '#827397'], servicios: ['#e8ecef', '#2c3e4e', '#64748b'], gobierno: ['#1b3b5f', '#fff', '#334155'], cultura: ['#4b1f7a', '#ffe9b8', '#6d3ba3'], parque: ['#2f5d2c', '#f3f7e6', '#3f8f3a'], conjunto_residencial: ['#6b4f3a', '#fbf2e2', '#84644b'], otro: ['#3d4347', '#fff', '#5a6166'] };
const V = { pasto: hex('#6a7442'), bosque: hex('#56603a'), base: hex('#77793f'), patio: hex('#a39c8f'), asfalto: hex('#55565a'), concreto: hex('#8f8c86'), tierra: hex('#8a7355'), anden: hex('#aaa396'), bordillo: hex('#b8b4aa'), sendero: hex('#a89d8d'), arena: hex('#c0a878'), cancha: hex('#647544'), piscina: hex('#3f9fc0'), pista: hex('#9a4a35'), plaza: hex('#a5846b'), parqueo: hex('#6a6a6c'), blanco: hex('#e6e4dc'), amarillo: hex('#e2a81e'), separador: hex('#6b7446') };
const MUROS = ['#e9e2d3', '#f1ede4', '#d9c7a6', '#e3cfae', '#cfd3cf', '#e6d9c9', '#c9b79a', '#dcc3a0', '#ece6da', '#c7a98a', '#d8dad6', '#e8d3b8'].map(hex), LADR = ['#a87358', '#9c6750', '#b08066', '#94604a'].map(hex), TEJAS = ['#96604a', '#87563f', '#a06c50', '#775040'].map(hex);
export const azar = (n: number) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export interface Edif { r: number[][]; h: number; u: string; fi: number; mn: number; ds: number; id: number }
export const edif = (i: number): Edif => { const e = D.ed[i]; return { r: e[0], h: e[1] / 10, u: e[2], fi: e[3], mn: e[4] / 10, ds: e[5], id: i }; };
/** Rectangulo minimo: [cx, cy, ux, uy, mitadLargo, mitadAncho, llenado] en metros del mapa. */
export function rectangulo(r: number[]) {
  let m: any = null, A = 0; for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length; A += r[i] * r[j + 1] - r[j] * r[i + 1]; } A = Math.abs(A) / 2e4;
  for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length, dx = r[j] - r[i], dy = r[j + 1] - r[i + 1], l = Math.hypot(dx, dy); if (l < 50) continue; const ux = dx / l, uy = dy / l; let a = 1e12, b = -1e12, c = 1e12, d = -1e12; for (let k = 0; k < r.length; k += 2) { const s = r[k] * ux + r[k + 1] * uy, t = -r[k] * uy + r[k + 1] * ux; a = Math.min(a, s); b = Math.max(b, s); c = Math.min(c, t); d = Math.max(d, t); } const ar = (b - a) * (d - c); if (!m || ar < m.ar) m = { ar, ux, uy, a, b, c, d }; }
  if (!m) return null; let s = (m.a + m.b) / 200, t = (m.c + m.d) / 200, L = (m.b - m.a) / 200, W = (m.d - m.c) / 200, { ux, uy } = m; const cx = s * ux - t * uy, cy = s * uy + t * ux; if (W > L) { [L, W] = [W, L]; [ux, uy] = [-uy, ux]; } return { cx, cy, ux, uy, L, W, A, lleno: A / (4 * L * W) };
}
/** Estilo estable de cada edificio, segun uso, altura y tamano. */
export function estilo(e: Edif) {
  const s = azar(e.id + .5), q = azar(e.id * 3.7 + 1.1), R = rectangulo(e.r[0]), A = R?.A ?? 50, bajo = e.h < 11, casa = e.u === 'casa' || ((e.u === 'sin_dato' || e.u === 'residencial') && bajo);
  const lad = e.u === 'torre' || (e.u === 'residencial' && !bajo) ? q < .6 : casa ? q < .22 : e.u === 'universidad' ? q < .7 : q < .15;
  const col = lad ? LADR[Math.floor(s * 4)] : MUROS[Math.floor(s * 12)], teja = casa && !!R && R.lleno > .8 && A > 35 && A < 700 && R.W < 9 && azar(e.id * 9.1) < .72;
  return { lad, col, teja, R, A, casa, piso: e.h / Math.max(1, Math.round(e.h / 3)), pisos: Math.max(1, Math.round(e.h / 3)), ancho: casa ? 3.1 : e.u === 'bodega' ? 6 : 3.5, sem: Math.floor(q * 60) + (casa ? .2 : .7), coT: TEJAS[Math.floor(q * 4)] };
}
export function techoTeja(m: Malla, R: any, al: number, col: Col, vuelo = .55) {
  const sube = Math.min(2.4, R.W * .42), L = R.L + vuelo, W = R.W + vuelo, ca = Math.max(0, L - W), P = (s: number, t: number, y: number) => [R.cx + R.ux * s - R.uy * t, y, -(R.cy + R.uy * s + R.ux * t)], b = al - vuelo * sube / W;
  m.usa(K.LISO, C.TEJ, col); m.quad([P(-L, -W, b), P(L, -W, b), P(ca, 0, al + sube), P(-ca, 0, al + sube)]); m.quad([P(L, W, b), P(-L, W, b), P(-ca, 0, al + sube), P(ca, 0, al + sube)]); m.quad([P(L, -W, b), P(L, W, b), P(ca, 0, al + sube)]); m.quad([P(-L, W, b), P(-L, -W, b), P(-ca, 0, al + sube)]);
  m.usa(K.LISO, C.EST, hex('#7a5a42')); m.quad([P(-L, W, b), P(L, W, b), P(L, -W, b), P(-L, -W, b)]); // alero por debajo
  for (const [s0, t0, s1, t1] of [[-L, -W, L, -W], [L, -W, L, W], [L, W, -L, W], [-L, W, -L, -W]]) m.quad([P(s0, t0, b - .14), P(s1, t1, b - .14), P(s1, t1, b + .02), P(s0, t0, b + .02)]);
}
export function edificioSimple(m: Malla, e: Edif) {
  const s = estilo(e), capa = s.lad ? C.LAD : C.EST;
  if (e.u === 'cubierta' || e.u === 'mio') { // techo sobre columnas
    m.usa(K.LISO, C.ZIN, hex(e.u === 'mio' ? '#9fb4c4' : '#c9cdd0')); const h = Math.max(3.2, Math.min(e.h, 6)); m.plano(e.r, h + .35); m.borde(e.r[0], h, h + .35); m.usa(K.METAL, 0, hex('#7d8588')); const r = e.r[0], n = r.length / 2; for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 10))) { const x = r[i * 2] / 100, y = -r[i * 2 + 1] / 100, a = s.R; const dx = a.cx - x, dy = -a.cy - y, l = Math.hypot(dx, dy) || 1; m.tubo(x + dx / l * .8, 0, y + dy / l * .8, .13, .13, h, 8, false); } return;
  }
  if (e.u === 'tanque') { m.usa(K.METAL, 0, hex('#d5d8d8')); m.borde(e.r[0], 0, e.h); m.plano(e.r, e.h); return; }
  const grande = s.A > 2500 && ['comercio', 'centro_comercial', 'bodega', 'deporte'].includes(e.u);
  const muro = (r: number[], y0: number, y1: number) => { for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length, ax = r[i] / 100, ay = -r[i + 1] / 100, bx = r[j] / 100, by = -r[j + 1] / 100, l = Math.hypot(bx - ax, by - ay); if (l < .03) continue; const n = Math.round(l / s.ancho), cie = l < 1.6 || grande; m.usa(cie ? K.LISO : K.MURO, capa, s.col, s.sem, [l / Math.max(1, n), s.piso]); m.quad([[ax, y0, ay], [bx, y0, by], [bx, y1, by], [ax, y1, ay]], 0, y0); } };
  for (const r of e.r) muro(r, e.mn, e.h);
  if (s.teja) techoTeja(m, s.R, e.h, s.coT);
  else { m.usa(K.LISO, s.casa && s.sem % 2 > 1 ? C.ZIN : C.HOR, hex(s.casa ? '#8c8a84' : '#9a968d')); m.plano(e.r, e.h); m.usa(K.LISO, capa, s.col); const pt = s.pisos > 2 ? .9 : .45; for (const r of e.r) { m.borde(r, e.h, e.h + pt); const inv: number[] = []; for (let i = r.length - 2; i >= 0; i -= 2) inv.push(r[i], r[i + 1]); m.borde(inv, e.h, e.h + pt); } if (s.pisos > 4 && s.R.lleno > .5) { m.usa(K.LISO, C.EST, s.col); m.caja(s.R.cx, e.h, -s.R.cy, s.R.ux, -s.R.uy, 5, 2.8, 4); } }
}
function cinta(m: Malla, p: number[], an: number, y: number, raya = 0, hueco = 0) { // p en cm
  let acu = 0; for (let i = 0; i + 3 < p.length; i += 2) { const ax = p[i] / 100, ay = -p[i + 1] / 100, bx = p[i + 2] / 100, by = -p[i + 3] / 100, l = Math.hypot(bx - ax, by - ay); if (l < .01) continue; const ux = (bx - ax) / l, uy = (by - ay) / l, nx = uy * an / 2, ny = -ux * an / 2, Q = (a: number, b: number) => m.quad([[ax + ux * a - nx, y, ay + uy * a - ny], [ax + ux * b - nx, y, ay + uy * b - ny], [ax + ux * b + nx, y, ay + uy * b + ny], [ax + ux * a + nx, y, ay + uy * a + ny]]); if (!raya) { Q(0, l); continue; } const c = raya + hueco; let s = -(acu % c); while (s < l) { const a = Math.max(0, s), b = Math.min(l, s + raya); if (b > a) Q(a, b); s += c; } acu += l; }
}
function rotulo(g: CanvasRenderingContext2D, t: string, x: number, y: number, w: number, h: number, c: [string, string, string]) {
  g.fillStyle = c[0]; g.fillRect(x, y, w, h); g.fillStyle = c[2]; g.fillRect(x, y + h - 5, w, 5); g.fillStyle = c[1]; let f = h * .56; const F = (q: number) => g.font = `600 ${q}px "Segoe UI","Arial",sans-serif`; F(f); g.textAlign = 'center'; g.textBaseline = 'middle';
  if (g.measureText(t).width > w - 16) { const pal = t.split(' '); let k = 1, m = 1e9; for (let i = 1; i < pal.length; i++) { const d = Math.max(g.measureText(pal.slice(0, i).join(' ')).width, g.measureText(pal.slice(i).join(' ')).width); if (d < m) { m = d; k = i; } } if (pal.length > 1) { f = Math.min(h * .39, h * .56 * (w - 16) / m); F(f); g.fillText(pal.slice(0, k).join(' '), x + w / 2, y + h * .3); g.fillText(pal.slice(k).join(' '), x + w / 2, y + h * .7); return; } F(f * (w - 16) / g.measureText(t).width); } g.fillText(t, x + w / 2, y + h * .5);
}
export interface Trozo { g: T.Group; x: number; y: number; libera(): void }
const LT = D.t, lets: Record<string, any[]> = {}, dirs: Record<string, any[]> = {};
for (const l of D.let) (lets[`${Math.floor(l[3] / LT)},${Math.floor(l[4] / LT)}`] ??= []).push(l); for (const l of D.dir) (dirs[`${Math.floor(l[1] / LT)},${Math.floor(l[2] / LT)}`] ??= []).push(l);
import { edificioDetalle, enMuestra, calleDetalle, MUESTRA } from './detalle';
let mS: T.Material, mE: T.Material, mP: T.Material, plano: T.PlaneGeometry;
export function materiales() { mS = matMundo(); mS.depthWrite = false; mS.depthTest = false; mE = matMundo(); mP = new T.MeshBasicMaterial({ colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 8 }); plano = new T.PlaneGeometry(LT, LT).rotateX(-Math.PI / 2) as any; return { mS, mE }; }
export function trozo(k: string): Trozo {
  const c = D.ch[k], [ci, cj] = k.split(',').map(Number), G = new T.Group(), x0 = ci * LT, y0 = cj * LT, basura: any[] = [];
  const s = new Malla(), z = [x0 * 100, y0 * 100, (x0 + LT) * 100, y0 * 100, (x0 + LT) * 100, (y0 + LT) * 100, x0 * 100, (y0 + LT) * 100];
  s.usa(K.SUELO, C.PAS, V.base).plano([z], 0);
  const pon = (l: any[], capa: number, col: Col, k = K.SUELO) => { if (l) { s.usa(k, capa, col); for (const r of l) s.plano(r, 0); } };
  pon(c.s.patio, C.CON, V.patio);
  const CA: Record<string, [number, Col, number?]> = { bosque: [C.BOS, V.bosque], pasto: [C.PAS, V.pasto], arena: [C.TIE, V.arena], cancha: [C.PAS, V.cancha], piscina: [C.CON, V.piscina, K.AGUA], pista: [C.CON, V.pista], plaza: [C.ADO, V.plaza], parqueo: [C.ASF, V.parqueo], tierra: [C.TIE, V.tierra], separador: [C.PAS, V.separador] };
  for (const [t, l] of c.a) { const q = CA[t]; pon(l, q[0], q[1], t === 'piscina' ? K.LISO : K.SUELO); }
  pon(c.s.agua, C.TIE, V.tierra, K.AGUA); pon(c.s.tierra, C.TIE, V.tierra); pon(c.s.sendero, C.ADO, V.sendero); pon(c.s.concreto, C.CON, V.concreto); pon(c.s.asfalto, C.ASF, V.asfalto);
  for (const [t, a, , p] of c.v) {
    if (t === 'z') { const w = a / 100, x = p[0] / 100, y = -p[1] / 100, ux = p[2] / 1000, uy = -p[3] / 1000; s.usa(K.PINTURA, C.ASF, V.blanco); for (let q = -w / 2 + .5; q < w / 2 - .2; q += 1) { const cx = x - uy * q, cy = y + ux * q; s.quad([[cx - ux * 1.5 - uy * -.25, 0, cy - uy * 1.5 + ux * -.25], [cx - ux * 1.5 - uy * .25, 0, cy - uy * 1.5 + ux * .25], [cx + ux * 1.5 - uy * .25, 0, cy + uy * 1.5 + ux * .25], [cx + ux * 1.5 - uy * -.25, 0, cy + uy * 1.5 + ux * -.25]].reverse()); } }
    else { s.usa(K.PINTURA, C.ASF, t === 'a' || t === 'm' ? V.amarillo : V.blanco); t === 'a' ? (cinta(s, p, .11, 0)) : cinta(s, p, a / 100, 0, t === 'b' ? 0 : 3, t === 'b' ? 0 : t === 'm' ? 5 : 4.5); }
  }
  const gs = s.geo(), ms = new T.Mesh(gs, mS); ms.renderOrder = -10; ms.receiveShadow = true; G.add(ms); basura.push(gs);
  const mp = new T.Mesh(plano, mP); mp.position.set(x0 + LT / 2, 0, -(y0 + LT / 2)); mp.renderOrder = -9; G.add(mp);
  const e = new Malla();
  for (const r of c.s.anden ?? []) { e.usa(K.SUELO, C.AND, V.anden).plano(r, .15); e.usa(K.LISO, C.CON, V.bordillo); for (const q of r) e.borde(q, -.05, .15); }
  for (const r of c.s.separador ?? []) { e.usa(K.SUELO, C.PAS, V.separador).plano(r, .19); e.usa(K.LISO, C.CON, V.bordillo); for (const q of r) e.borde(q, -.05, .19); }
  const L = lets[k] ?? [], Q = dirs[k] ?? [];
  for (const i of c.e) { const q = edif(i); enMuestra(q) ? edificioDetalle(e, q, L.filter(l => l[0] === 'f' && q.r[0].some((_: any, j: number) => j % 2 === 0 && Math.hypot(q.r[0][j] / 100 - l[3], q.r[0][j + 1] / 100 - l[4]) < 9))) : edificioSimple(e, q); }
  if (Math.floor(MUESTRA.x / LT) === ci && Math.floor(MUESTRA.y / LT) === cj) { const l = calleDetalle(e); G.add(l); basura.push(l.geometry); }
  // letreros y fachadas de los negocios
  if (L.length || Q.length) {
    const fil = Math.ceil(L.length / 2), alto = Math.max(64, fil * 64) + Q.length * 1024, cv = document.createElement('canvas'); cv.width = 1024; cv.height = alto; const g = cv.getContext('2d'), P: number[] = [], N: number[] = [], UV: number[] = [], I: number[] = [];
    const cartel = (x: number, y: number, h: number, nx: number, ny: number, w: number, al: number, u0: number, v0: number, u1: number, v1: number, dos = false) => { for (const sg of dos ? [1, -1] : [1]) { const a = nx * sg, b = -ny * sg, tx = b, tz = -a, o = P.length / 3; for (const [q, r] of [[-1, 0], [1, 0], [1, 1], [-1, 1]]) { P.push(x + tx * w / 2 * q + a * .09, h + al * r, -y + tz * w / 2 * q + b * .09); N.push(a, 0, b); UV.push(q < 0 ? u0 : u1, r ? v0 : v1); } I.push(o, o + 1, o + 2, o, o + 2, o + 3); } };
    L.forEach((l, i) => {
      const [t, n, cat, x, y, nx, ny, w0, f] = l, co = CAT[cat] ?? CAT.otro, w = t === 'f' ? w0 / 100 : cat === 'centro_comercial' ? 5.2 : 2.6, al = t === 'f' ? Math.min(.85, Math.max(.45, w * .3)) : w * .36, pw = Math.min(512, 64 * w / al), px = (i % 2) * 512, py = (i >> 1) * 64; rotulo(g, n, px, py, pw, 64, co); const uv = [(px + 1) / 1024, 1 - (py + 1) / alto, (px + pw - 1) / 1024, 1 - (py + 63) / alto] as [number, number, number, number];
      const zx = nx, zz = -ny, tx = zz, tz = -zx;
      if (t === 'f') {
        const h = f * 3 + 2.55, X = x + zx * .06, Z = -y + zz * .06; e.usa(K.METAL, 0, hex('#33383b')).caja(x + zx * .02, h - .03, -y + zz * .02, tx, tz, w + .08, al + .06, .1, true); cartel(x, y, h, nx, ny, w, al, ...uv);
        const v = w * .94, a = (q: number, r: number) => [X + tx * v / 2 * q, f * 3 + (f ? .7 : .15) + (f ? 1.7 : 2.25) * r, Z + tz * v / 2 * q]; const cv2 = hex(co[2]); e.usa(K.CUARTO, 0, [1, 1, 1], 1000 + i * 7 + ci * 13, [v, f ? 1.7 : 2.25]).quad([a(-1, 0), a(1, 0), a(1, 1), a(-1, 1)]); e.usa(K.METAL, 0, hex('#2b2f31')); for (let q = 0, n = Math.max(2, Math.round(v / 1.3)); q <= n; q++) { const o = -v / 2 + v * q / n; e.caja(X + tx * o, f * 3 + (f ? .7 : .15), Z + tz * o, tx, tz, .05, f ? 1.7 : 2.25, .06); }
        if (!f && w > 2.2 && !['banco', 'cajero', 'taller', 'servicios', 'gimnasio'].includes(cat)) { const b = (q: number, d: number, h: number) => [x + tx * w / 2 * q + zx * d, h, -y + tz * w / 2 * q + zz * d]; e.usa(K.LISO, C.EST, cv2); e.quad([b(-1, 1.15, 2.12), b(1, 1.15, 2.12), b(1, .1, 2.52), b(-1, .1, 2.52)]); e.quad([b(-1, .1, 2.5), b(1, .1, 2.5), b(1, 1.15, 2.1), b(-1, 1.15, 2.1)]); e.quad([b(-1, 1.15, 1.92), b(1, 1.15, 1.92), b(1, 1.15, 2.12), b(-1, 1.15, 2.12)]); e.quad([b(1, 1.14, 1.92), b(-1, 1.14, 1.92), b(-1, 1.14, 2.12), b(1, 1.14, 2.12)]); }
        if (cat === 'drogueria') { e.usa(K.LUZ, 0, hex('#19d17a'), 3); const cx = x + tx * (w / 2 - .3) + zx * .55, cz = -y + tz * (w / 2 - .3) + zz * .55; e.caja(cx, h + al + .35, cz, zx, zz, .75, .25, .16, true); e.caja(cx, h + al + .1, cz, zx, zz, .25, .75, .16, true); }
        if (!f && ['restaurante', 'cafe', 'comida_rapida', 'bar', 'panaderia'].includes(cat) && w > 3) for (const q of [-.28, .28]) { const mx = x + tx * w * q + zx * 1.9, mz = -y + tz * w * q + zz * 1.9; e.usa(K.LISO, C.EST, hex('#7a4b2a')); e.tubo(mx, .84, mz, .36, .36, .04, 14); e.usa(K.METAL, 0, hex('#2b2b2b')); e.tubo(mx, 0, mz, .035, .035, .85, 6, false); e.usa(K.LISO, C.EST, cv2); for (const a of [-1, 1]) { const sx = mx + tx * .62 * a, sz = mz + tz * .62 * a; e.caja(sx, .55, sz, tx, tz, .4, .05, .4, true); e.caja(sx + tx * .19 * a, .6, sz + tz * .19 * a, tx, tz, .04, .45, .4); for (const [j, r] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) e.caja(sx + tx * .17 * j - tz * .17 * r, 0, sz + tz * .17 * j + tx * .17 * r, tx, tz, .035, .56, .035); } }
      } else {
        const h = cat === 'centro_comercial' ? 4 : 2.1; e.usa(K.LISO, C.HOR, hex('#8a857b')).caja(x, 0, -y, tx, tz, w * .5, .35, .5); e.usa(K.METAL, 0, hex('#3a4043')); for (const q of [-.4, .4]) e.caja(x + tx * w * q, .1, -y + tz * w * q, tx, tz, .1, h, .1); e.caja(x, h - .05, -y, tx, tz, w + .12, al + .1, .15, true); cartel(x, y, h, nx, ny, w, al, ...uv, true);
        if (cat === 'gasolinera') { const cx = x - nx * 11, cz = -y + ny * 11; e.usa(K.LISO, C.ZIN, hex('#e8e8e4')); e.caja(cx, 4.9, cz, tx, tz, 15, .7, 9, true); e.usa(K.LUZ, 0, hex('#c2261b'), .6); e.caja(cx + zx * 4.55, 5, cz + zz * 4.55, tx, tz, 15, .5, .06); e.usa(K.LUZ, 0, hex('#fff6df'), 4); for (const q of [-4, 0, 4]) e.caja(cx + tx * q, 4.86, cz + tz * q, tx, tz, 1.2, .05, .5, true); for (const q of [-4, 4]) { e.usa(K.METAL, 0, hex('#d9d9d9')); e.tubo(cx + tx * q, 0, cz + tz * q, .22, .22, 4.9, 12, false); e.usa(K.LISO, C.CON, V.bordillo); e.caja(cx + tx * q, 0, cz + tz * q, zx, zz, 4.6, .16, 1.1); for (const a of [-1.3, 1.3]) { e.usa(K.LISO, C.EST, hex('#c2261b')); e.caja(cx + tx * q + zx * a, .16, cz + tz * q + zz * a, zx, zz, .8, 1.75, .5); e.usa(K.LUZ, 0, hex('#bfe6ff'), 1.5); e.caja(cx + tx * q + zx * a, 1.2, cz + tz * q + zz * a, zx, zz, .5, .35, .54); } } }
      }
    });
    Q.forEach((d, i) => { // directorio del centro comercial
      const y = Math.max(64, fil * 64) + i * 1024; g.fillStyle = '#15191c'; g.fillRect(0, y, 1024, 1024); g.fillStyle = '#ffc14d'; g.font = '600 44px "Segoe UI",sans-serif'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; g.fillText(d[0], 30, y + 60, 960); const col = d[5].length > 90 ? 4 : d[5].length > 40 ? 3 : 2, f = Math.ceil(d[5].length / col), paso = Math.min(34, 930 / f); g.fillStyle = '#fff'; g.font = `${Math.min(24, paso * .82)}px "Segoe UI",sans-serif`; d[5].forEach((n: string, j: number) => g.fillText(n, 30 + Math.floor(j / f) * (980 / col), y + 95 + (j % f) * paso, 960 / col - 8));
      const [, x, yy, nx, ny] = d, a = ny, b = -nx, dx = x + a * 5.4, dy = yy + b * 5.4; e.usa(K.METAL, 0, hex('#33383b')).caja(dx, 0, -dy, -ny, -nx, 3.1, 3.5, .15); cartel(dx, dy, .4, nx, ny, 2.9, 2.9, 0, 1 - y / alto, 1, 1 - (y + 1024) / alto, true);
    });
    const t = new T.CanvasTexture(cv); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; const gl = new T.BufferGeometry(); gl.setAttribute('position', new T.Float32BufferAttribute(P, 3)); gl.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); gl.setAttribute('uv', new T.Float32BufferAttribute(UV, 2)); gl.setIndex(I);
    const ml = new T.MeshStandardMaterial({ map: t, emissiveMap: t, emissive: 0xffffff, roughness: .45 }); encadena(ml, q => { q.uniforms.uNoche = U.uNoche; q.fragmentShader = 'uniform float uNoche;\n' + q.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=uNoche*1.15;'); }, 'letrero'); const q = new T.Mesh(gl, ml); G.add(q); basura.push(gl, t, ml);
  }
  if (!e.vacia) { const ge = e.geo(), me = new T.Mesh(ge, mE); me.castShadow = me.receiveShadow = true; G.add(me); basura.push(ge); }
  return { g: G, x: x0 + LT / 2, y: y0 + LT / 2, libera() { G.removeFromParent(); for (const b of basura) b.dispose(); } };
}
/** Puentes que suben de nivel, con sus rampas, barandas y columnas; y barandas de los puentes sobre rios. */
export function puentes() {
  const m = new Malla(), baranda = (a: number[], b: number[]) => { const l = Math.hypot(b[0] - a[0], b[2] - a[2]); if (l < .2) return; m.usa(K.LISO, C.HOR, V.bordillo); m.quad([a, b, [b[0], b[1] + .35, b[2]], [a[0], a[1] + .35, a[2]]]); m.quad([b, a, [a[0], a[1] + .35, a[2]], [b[0], b[1] + .35, b[2]]]); m.usa(K.METAL, 0, hex('#e2b417')); const n = Math.ceil(l / 2.4), ux = (b[0] - a[0]) / l, uz = (b[2] - a[2]) / l; for (let i = 0; i < n; i++) { const t = (i + .5) / n; m.caja(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + .3, a[2] + (b[2] - a[2]) * t, ux, uz, .07, .75, .07); } for (const h of [.65, 1]) for (const [p, q] of [[a, b], [b, a]]) m.quad([[p[0], p[1] + h, p[2]], [q[0], q[1] + h, q[2]], [q[0], q[1] + h + .07, q[2]], [p[0], p[1] + h + .07, p[2]]]); };
  const bordes = (p: number[], a: number, h: number[]) => { const n = p.length / 2, I: number[][] = [], R: number[][] = []; for (let i = 0; i < n; i++) { let nx = 0, ny = 0; for (const [j, k] of [[i - 1, i], [i, i + 1]]) if (j >= 0 && k < n) { const dx = p[k * 2] - p[j * 2], dy = p[k * 2 + 1] - p[j * 2 + 1], l = Math.hypot(dx, dy) || 1; nx += -dy / l; ny += dx / l; } const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l; I.push([p[i * 2] + nx * a / 2, h[i], -(p[i * 2 + 1] + ny * a / 2)]); R.push([p[i * 2] - nx * a / 2, h[i], -(p[i * 2 + 1] - ny * a / 2)]); } return [I, R]; };
  D.ele.forEach((v: any, k: number) => {
    const pie = ['footway', 'cycleway', 'steps', 'path'].includes(v.t), h = v.h.map((q: number) => q + .03 + (k % 7) * .004), [I, R] = bordes(v.p, v.a, h);
    for (let i = 0; i + 1 < I.length; i++) {
      const a = R[i], b = R[i + 1], c = I[i + 1], d = I[i], al = Math.max(v.h[i], v.h[i + 1]); m.usa(K.SUELO, pie ? C.ADO : C.ASF, pie ? V.sendero : V.asfalto).quad([a, b, c, d]);
      if (al < .25) continue; const y = (q: number[], o: number) => [q[0], v.b || pie ? q[1] - o : -.1, q[2]]; m.usa(K.LISO, C.HOR, V.bordillo); m.quad([y(a, .7), y(b, .7), b, a]); m.quad([y(c, .7), y(d, .7), d, c]); if (v.b || pie) { m.quad([y(d, .7), y(c, .7), y(b, .7), y(a, .7)]); }
      if (v.b || pie || al > 1.2) { baranda(a, b); baranda(c, d); }
    }
    if (v.b || pie) for (let i = 0; i < v.h.length; i++) if (v.h[i] > 2.2) { m.usa(K.LISO, C.HOR, hex('#a5a198')).tubo(v.p[i * 2], 0, -v.p[i * 2 + 1], pie ? .3 : .55, pie ? .3 : .55, v.h[i] - .6, 14, false); }
  });
  for (const [p, a] of D.pue) { const [I, R] = bordes(p, a + .5, Array(p.length / 2).fill(0)); for (let i = 0; i + 1 < I.length; i++) { baranda(R[i], R[i + 1]); baranda(I[i + 1], I[i]); } }
  for (const [t, p] of D.mur) for (let i = 0; i + 3 < p.length; i += 2) { const l = Math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]); if (l < .1) continue; m.usa(t === 'muro' ? K.LISO : K.METAL, t === 'muro' ? C.LAD : 0, hex(t === 'muro' ? '#b98a68' : '#4a5350')); m.caja((p[i] + p[i + 2]) / 2, 0, -(p[i + 1] + p[i + 3]) / 2, (p[i + 2] - p[i]) / l, -(p[i + 3] - p[i + 1]) / l, l, 2.1, t === 'muro' ? .2 : .05); }
  const q = new T.Mesh(m.geo(), mE); q.castShadow = q.receiveShadow = true; return q;
}
