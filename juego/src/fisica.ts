import { D } from './mundo';
import { azar, edif, jardinDe } from './mundo';
import { ES_SMART, solidos } from './sitios';
import { PISOS, solidosCuadras } from './cuadras';
import ante from './datos/antejardines.json';
import X from './datos/extras.json';
/** Mundo solido en planta: segmentos (muros, barandas) y circulos (arboles, postes) en una rejilla, mas la altura del suelo. */
const LT = D.t, G = 10, S = 500, RES = S / LT, K = (i: number, j: number) => (i + 5000) * 10007 + j + 5000;
const seg: number[] = [], cir: number[] = [], gs = new Map<number, number[]>(), gc = new Map<number, number[]>(), ge = new Map<number, number[]>();
const mete = (m: Map<number, number[]>, id: number, x0: number, y0: number, x1: number, y1: number) => { for (let i = Math.floor(Math.min(x0, x1) / G); i <= Math.floor(Math.max(x0, x1) / G); i++) for (let j = Math.floor(Math.min(y0, y1) / G); j <= Math.floor(Math.max(y0, y1) / G); j++) { const k = K(i, j), l = m.get(k); l ? l.push(id) : m.set(k, [id]); } };
const muro = (ax: number, ay: number, bx: number, by: number, h0: number, h1: number) => { const l = Math.hypot(bx - ax, by - ay); if (l < .02) return; const n = Math.ceil(l / 12); for (let i = 0; i < n; i++) { const p = i / n, q = (i + 1) / n, a = ax + (bx - ax) * p, b = ay + (by - ay) * p, c = ax + (bx - ax) * q, d = ay + (by - ay) * q; mete(gs, seg.length / 6, a, b, c, d); seg.push(a, b, c, d, h0, h1); } };
const poste = (x: number, y: number, r: number, h = 9) => { mete(gc, cir.length / 4, x - r, y - r, x + r, y + r); cir.push(x, y, r, h); };
const pt = (x: number, y: number, ax: number, ay: number, bx: number, by: number) => { const dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy || 1))); return [Math.hypot(ax + dx * t - x, ay + dy * t - y), t]; };
/** Vias: para no dejar postes en la calzada y para devolver al jugador a la calle. */
const gv = new Map<number, number[]>(), VS: number[] = []; for (const v of D.via) { const p = v[3], ser = v[1] === 'service' ? 1 : 0; for (let i = 0; i + 3 < p.length; i += 2) { mete(gv, VS.length / 6, p[i], p[i + 1], p[i + 2], p[i + 3]); VS.push(p[i], p[i + 1], p[i + 2], p[i + 3], v[2], ser); } }
export function viaCerca(x: number, y: number, R = 60, sinServicio = false) { let b = { d: 1e9, x, y, ux: 1, uy: 0, a: 6 }; const q = Math.ceil(R / G), i0 = Math.floor(x / G), j0 = Math.floor(y / G); for (let i = i0 - q; i <= i0 + q; i++) for (let j = j0 - q; j <= j0 + q; j++) for (const k of gv.get(K(i, j)) ?? []) { const o = k * 6; if (sinServicio && VS[o + 5]) continue; const [d, t] = pt(x, y, VS[o], VS[o + 1], VS[o + 2], VS[o + 3]); if (d < b.d) { const l = Math.hypot(VS[o + 2] - VS[o], VS[o + 3] - VS[o + 1]) || 1; b = { d, x: VS[o] + (VS[o + 2] - VS[o]) * t, y: VS[o + 1] + (VS[o + 3] - VS[o + 1]) * t, ux: (VS[o + 2] - VS[o]) / l, uy: (VS[o + 3] - VS[o + 1]) / l, a: VS[o + 4] }; } } return b; }
const enVia = (x: number, y: number, m: number) => (gv.get(K(Math.floor(x / G), Math.floor(y / G))) ?? []).some(k => pt(x, y, VS[k * 6], VS[k * 6 + 1], VS[k * 6 + 2], VS[k * 6 + 3])[0] < VS[k * 6 + 4] / 2 - m);
/** Dentro de la calzada de una calle (sin contar entradas de servicio), con margen m hacia adentro. */
export const enCalzada = (x: number, y: number, m = 0) => (gv.get(K(Math.floor(x / G), Math.floor(y / G))) ?? []).some(k => !VS[k * 6 + 5] && pt(x, y, VS[k * 6], VS[k * 6 + 1], VS[k * 6 + 2], VS[k * 6 + 3])[0] < VS[k * 6 + 4] / 2 - m);
const EL: number[] = []; // tramos elevados: ax, ay, bx, by, ha, hb, ancho
const cerca = (m: Map<number, number[]>, x: number, y: number) => m.get(K(Math.floor(x / G), Math.floor(y / G))) ?? [];
export function construyeFisica() {
  for (const k in D.ch) for (const id of D.ch[k].e) { const e = D.ed[id], r = e[0][0], n = r.length, h = e[1] / 10; if (e[4] > 0) continue; if (e[2] === 'cubierta' || e[2] === 'mio') { let cx = 0, cy = 0; for (let i = 0; i < n; i += 2) { cx += r[i] / 100; cy += r[i + 1] / 100; } cx /= n / 2; cy /= n / 2; const m = n / 2; for (let i = 0; i < m; i += Math.max(1, Math.floor(m / 10))) { const x = r[i * 2] / 100, y = r[i * 2 + 1] / 100, l = Math.hypot(cx - x, cy - y) || 1; poste(x + (cx - x) / l * .8, y + (cy - y) / l * .8, .15); } continue; } for (const a of e[0]) for (let i = 0; i < a.length; i += 2) { const j = (i + 2) % a.length; if (id === ES_SMART && i > 2) break; muro(a[i] / 100, a[i + 1] / 100, a[j] / 100, a[j + 1] / 100, -2, h); } }
  D.arb.forEach(([x, y]: any, i: number) => { if (!enVia(x, y, .1)) poste(x, y, .24 + azar(i * 7.7) * .08); }); D.luz.forEach(([x, y]: any) => { if (!enVia(x, y, .1)) poste(x, y, .16); });
  for (const p of D.pun) if ((p.t === 'semaforo' || p.t === 'cruce_semaforo') && p.ux !== undefined && p.q) poste(p.q[0], p.q[1], .12);
  for (const [x, y, ux, uy, a, t, pie] of X.por as number[][]) { if (t === 1) { const w = a / 2 + .3; poste(x + uy * w, y - ux * w, .2); continue; } if (t === 2) continue; const w = (pie ? .75 : a / 2) + .18; for (const s of [-w, w]) poste(x - uy * s, y + ux * s, .2); }
  for (const [x, y] of X.tor as number[][]) for (const a of [-3, 3]) for (const b of [-3, 3]) poste(x + a, y + b, .3);
  { const { M, Q } = solidos(); for (const q of [...M, ...solidosCuadras()]) muro(q[0], q[1], q[2], q[3], q[4], q[5]); for (const q of Q) poste(q[0], q[1], q[2], q[3]); }
  for (const k in ante) { const J = jardinDe(edif(+k)); if (!J) continue; for (const [a, f, c, g] of [...J.s, ...(J.G && J.t !== 'abierto' ? [[J.g0, J.d - .05, J.g1, J.d - .05]] : [])]) { const p = J.P(a, f), q = J.P(c, g); muro(p[0], p[1], q[0], q[1], -1, J.alto); } }
  for (const [, p] of D.mur) for (let i = 0; i + 3 < p.length; i += 2) muro(p[i], p[i + 1], p[i + 2], p[i + 3], -1, 2.1);
  for (const v of D.ele) for (let i = 0; i + 1 < v.h.length; i++) { const a = v.a / 2, x0 = v.p[i * 2], y0 = v.p[i * 2 + 1], x1 = v.p[i * 2 + 2], y1 = v.p[i * 2 + 3]; mete(ge, EL.length / 7, Math.min(x0, x1) - a, Math.min(y0, y1) - a, Math.max(x0, x1) + a, Math.max(y0, y1) + a); EL.push(x0, y0, x1, y1, v.h[i], v.h[i + 1], v.a); }
  // barandas: solo donde el borde no da a otra calzada elevada
  const borde = (x0: number, y0: number, x1: number, y1: number, h0: number, h1: number, a: number, libre: (x: number, y: number, h: number) => boolean) => { const l = Math.hypot(x1 - x0, y1 - y0); if (l < .1) return; const nx = -(y1 - y0) / l * a, ny = (x1 - x0) / l * a, n = Math.ceil(l / 2); for (const s of [1, -1]) for (let i = 0; i < n; i++) { const p = i / n, q = (i + 1) / n, m = (p + q) / 2, h = h0 + (h1 - h0) * m; if (libre(x0 + (x1 - x0) * m + nx * s, y0 + (y1 - y0) * m + ny * s, h)) muro(x0 + (x1 - x0) * p + nx * s, y0 + (y1 - y0) * p + ny * s, x0 + (x1 - x0) * q + nx * s, y0 + (y1 - y0) * q + ny * s, h - .6, h + 1.1); } };
  for (let o = 0, n = EL.length; o < n; o += 7) { const [x0, y0, x1, y1, a, b, w] = EL.slice(o, o + 7); if (Math.max(a, b) < 1.2) continue; borde(x0, y0, x1, y1, a, b, w / 2, (x, y, h) => !cerca(ge, x, y).some(k => { const q = k * 7; if (q === o) return false; const [d, t] = pt(x, y, EL[q], EL[q + 1], EL[q + 2], EL[q + 3]); return d < EL[q + 6] / 2 - .05 && Math.abs(EL[q + 4] + (EL[q + 5] - EL[q + 4]) * t - h) < 3.4; }) && !(h < 2.4 && enVia(x, y, .6))); }
  for (const [p, a] of D.pue) for (let i = 0; i + 3 < p.length; i += 2) borde(p[i], p[i + 1], p[i + 2], p[i + 3], 0, 0, a / 2 + .25, (x, y) => !enVia(x, y, 0));
}
/** Saca un circulo de los solidos. z es la altura de los pies. Devuelve cada contacto [nx, ny, hondo]. */
export function choca(x: number, y: number, r: number, z: number, alto = 1.5) {
  const o: [number, number, number, string?][] = [], vs = new Set<number>(), vc = new Set<number>(); for (let i = Math.floor((x - r) / G); i <= Math.floor((x + r) / G); i++) for (let j = Math.floor((y - r) / G); j <= Math.floor((y + r) / G); j++) { const k = K(i, j); for (const s of gs.get(k) ?? []) vs.add(s); for (const s of gc.get(k) ?? []) vc.add(s); }
  for (const s of vs) { const q = s * 6; if (z + .3 > seg[q + 5] || z + alto < seg[q + 4]) continue; const ax = seg[q], ay = seg[q + 1], dx = seg[q + 2] - ax, dy = seg[q + 3] - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))), px = x - ax - dx * t, py = y - ay - dy * t, d = Math.hypot(px, py); if (d < r && d > 1e-6) o.push([px / d, py / d, r - d, 'muro ' + seg[q + 4].toFixed(1) + '..' + seg[q + 5].toFixed(1)]); }
  for (const s of vc) { const q = s * 4, px = x - cir[q], py = y - cir[q + 1], d = Math.hypot(px, py), R = r + cir[q + 2]; if (d < R && d > 1e-6 && z < cir[q + 3]) o.push([px / d, py / d, R - d, 'palo']); } return o;
}
/** Fraccion libre del rayo a-b (0..1) contra muros a la altura z: la usa la camara. */
export function rayo(ax: number, ay: number, bx: number, by: number, za: number, zb: number) {
  let m = 1; const l = Math.hypot(bx - ax, by - ay), n = Math.ceil(l / 4) + 1, v = new Set<number>(); for (let i = 0; i <= n; i++) for (const s of cerca(gs, ax + (bx - ax) * i / n, ay + (by - ay) * i / n)) v.add(s);
  for (const s of v) { const q = s * 6, cx = seg[q], cy = seg[q + 1], ex = seg[q + 2] - cx, ey = seg[q + 3] - cy, dx = bx - ax, dy = by - ay, de = dx * ey - dy * ex; if (Math.abs(de) < 1e-9) continue; const t = ((cx - ax) * ey - (cy - ay) * ex) / de, u = ((cx - ax) * dy - (cy - ay) * dx) / de; if (t > 0 && t < m && u >= 0 && u <= 1) { const z = za + (zb - za) * t; if (z < seg[q + 5] + .1 && z > seg[q + 4]) m = t; } } return m;
}
const ras = new Map<string, Uint8Array>(); let c2: CanvasRenderingContext2D;
/** 0 calzada o pasto, 1 anden, 2 separador, 3 agua */
function raster(ci: number, cj: number) {
  const k = ci + ',' + cj; let a = ras.get(k); if (a) return a; a = new Uint8Array(S * S); ras.set(k, a); if (ras.size > 30) ras.delete(ras.keys().next().value); const c = D.ch[k]; if (!c) return a;
  if (!c2) { const cv = document.createElement('canvas'); cv.width = cv.height = S; c2 = cv.getContext('2d', { willReadFrequently: true }); } const g = c2, x0 = ci * LT, y0 = cj * LT; g.fillStyle = '#000'; g.fillRect(0, 0, S, S); const pol = (l: any[], col: string) => { g.fillStyle = col; for (const r of l ?? []) { g.beginPath(); for (const q of r) for (let i = 0; i < q.length; i += 2) g[i ? 'lineTo' : 'moveTo']((q[i] / 100 - x0) * RES, (q[i + 1] / 100 - y0) * RES); g.fill('evenodd'); } };
  for (const [t, l] of c.a) if (t === 'piscina') pol(l, '#00f'); pol(c.s.agua, '#00f'); for (const n of ['tierra', 'sendero', 'concreto', 'asfalto']) pol(c.s[n], '#000'); pol(c.s.anden, '#f00'); pol(c.s.separador, '#0f0'); g.strokeStyle = '#000'; for (const [p, w] of D.pue) { g.lineWidth = (w + .5) * RES; g.beginPath(); for (let i = 0; i < p.length; i += 2) g[i ? 'lineTo' : 'moveTo']((p[i] - x0) * RES, (p[i + 1] - y0) * RES); g.stroke(); }
  const d = g.getImageData(0, 0, S, S).data; for (let i = 0; i < S * S; i++) a[i] = d[i * 4] > 127 ? 1 : d[i * 4 + 1] > 127 ? 2 : d[i * 4 + 2] > 200 ? 3 : 0; return a;
}
const HZ = [0, .15, .19, -.55], celda = (i: number, j: number) => { const ci = Math.floor(i / S), cj = Math.floor(j / S); return raster(ci, cj)[(j - cj * S) * S + i - ci * S]; };
/** Altura del suelo bajo un punto; z es la altura actual, para distinguir el puente de lo que pasa por debajo. */
export function suelo(x: number, y: number, z: number) {
  const u = x * RES - .5, v = y * RES - .5, i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, a = HZ[celda(i, j)], b = HZ[celda(i + 1, j)], c = HZ[celda(i, j + 1)], d = HZ[celda(i + 1, j + 1)]; let h = (a * (1 - f) + b * f) * (1 - g) + (c * (1 - f) + d * f) * g;
  for (const p of PISOS) { const dx = x - p.a, dy = y - p.b, s = dx * p.ux + dy * p.uy, f = dx * p.uy - dy * p.ux; if (s >= -.02 && s <= p.l && f >= p.f0 && f <= p.f1) h = Math.max(h, p.h0 + (p.h1 - p.h0) * Math.max(0, s) / p.l + .01); }
  // donde se cruzan dos rampas manda la que tiene su eje mas cerca, para no saltar de una a otra
  let mj = 9, he = 0, hay = false, bajo = -9; for (const k of cerca(ge, x, y)) { const o = k * 7, [q, t] = pt(x, y, EL[o], EL[o + 1], EL[o + 2], EL[o + 3]), a = EL[o + 6] / 2; if (q > a + .05) continue; const e = EL[o + 4] + (EL[o + 5] - EL[o + 4]) * t; if (e >= z + .75) continue; if (e > z - .9) { if (q / a < mj) { mj = q / a; he = e; hay = true; } } else bajo = Math.max(bajo, e); }
  if (hay) return he > .02 ? he + .03 : h; return bajo > .02 ? Math.max(h, bajo + .03) : h;
}
export const enAgua = (x: number, y: number) => celda(Math.floor(x * RES), Math.floor(y * RES)) === 3;
export const cuentas = () => ({ seg: seg.length / 6, cir: cir.length / 4, ele: EL.length / 7 });
