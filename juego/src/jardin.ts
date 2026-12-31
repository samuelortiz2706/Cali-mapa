import { Malla, K, C, hex, type Col } from './malla';
import ante from './datos/antejardines.json';
/** Rasgos generales de cada barrio, anotados mirando las calles como referencia. No describen ninguna casa en particular. */
export type Cerca = 'reja' | 'seto' | 'balaustre' | 'muro' | 'abierto';
export interface Barrio { mur: Col[]; ladC: number; ladB: number; teja: number; reja: Col[]; bajo: Col[]; bajoLad: number; pilar: number; cer: [Cerca, number][]; zoc?: Col; zh?: number }
const h = (...l: string[]) => l.map(hex), NEG = '#23272a', BLA = '#e9e7df', CLA = h('#f1eee5', '#ece6d8', '#f4f2ec', '#e6ddca', '#eee9de', '#dfd3bb');
const base: Barrio = { mur: h('#e9e2d3', '#f1ede4', '#d9c7a6', '#e3cfae', '#cfd3cf', '#e6d9c9', '#c9b79a', '#dcc3a0', '#ece6da', '#c7a98a', '#d8dad6', '#e8d3b8'), ladC: .22, ladB: .6, teja: .72, reja: h(NEG, BLA, '#3d4a40'), bajo: CLA, bajoLad: .35, pilar: .5, cer: [['reja', .7], ['balaustre', .1], ['seto', .1], ['abierto', .1]] };
const de = (b: Partial<Barrio>): Barrio => ({ ...base, ...b });
const LIM = de({ mur: CLA, ladC: .1, teja: .85, reja: h(BLA, BLA, '#d8d8d0', NEG), bajo: CLA, bajoLad: .25, pilar: .55, cer: [['reja', .85], ['seto', .1], ['abierto', .05]] });
const SETO = de({ mur: CLA, ladC: .08, teja: .7, reja: h(BLA, NEG), cer: [['seto', .6], ['reja', .3], ['abierto', .1]] });
const VERDE = de({ mur: CLA, ladC: .3, ladB: .55, teja: .8, reja: h(NEG), bajoLad: .5, cer: [['seto', .55], ['muro', .25], ['reja', .2]] });
const TABLA: Record<string, Barrio> = {
  'La Hacienda': de({ mur: h('#efe7d6', '#f3f1ea', '#e7d6b8', '#ece6da', '#ead9c2'), ladC: .1, teja: .45, reja: h(NEG), bajoLad: .85, pilar: .95, cer: [['reja', .92], ['seto', .08]] }),
  'El Gran Limonar - Cataya': LIM, 'El Limonar': LIM, 'Bosques del Limonar': LIM,
  'Prados del Limonar': SETO, 'Quintas de don Simón': SETO,
  'Ciudad Capri': de({ mur: CLA, ladC: .08, teja: .92, reja: h('#7c2f2a', BLA, NEG), bajo: h('#8a3b33', '#a04a3c', '#ece6d8'), bajoLad: .15, pilar: .4, cer: [['reja', .9], ['abierto', .1]], zoc: hex('#8a3b33'), zh: .75 }),
  'El Ingenio': de({ mur: CLA, ladC: .12, teja: .7, reja: h('#33453b', NEG, BLA), bajo: h('#f0eee6', '#e9e4d8'), bajoLad: .1, pilar: .3, cer: [['reja', .7], ['seto', .3]] }),
  'Ciudad Campestre': de({ mur: h('#e8d5b4', '#efe3cc', '#dcc49c', '#f0ebdf'), ladC: .12, teja: .8, reja: h(NEG), bajo: h('#e3cfae', '#d8c19a'), bajoLad: .05, pilar: .95, cer: [['reja', .85], ['seto', .15]] }),
  'Ciudad Jardín': VERDE, 'Parcelaciones Pance': VERDE,
  'Urbanización San Joaquín': de({ mur: CLA, ladC: .35, ladB: .8 }), 'Los Portales - Nuevo Rey': de({ ladC: .3, bajoLad: .7, cer: [['reja', .55], ['abierto', .45]] }),
  'Cañaverales - Los Samanes': de({ mur: h('#f4f2ec', '#f1eee5', '#eadfc8', '#efe4d2'), ladC: .08, teja: .85, reja: h(BLA, NEG), bajo: h('#f0eee6'), bajoLad: .05, pilar: .5, cer: [['balaustre', .5], ['reja', .4], ['abierto', .1]] }),
};
export const barrio = (n: string) => TABLA[n] ?? base;
/** Forma del antejardin de una casa: solo donde tools/15_antejardines.py comprobo que hay espacio. */
export function jardin(e: { r: number[][]; fi: number; id: number }, b: Barrio, casa: boolean, azar: (n: number) => number) {
  const d = (ante as any)[e.id] / 10; if (!d || !casa) return null; const r = e.r[0], i = e.fi * 2, j = (i + 2) % r.length, ax = r[i] / 100, ay = r[i + 1] / 100, l = Math.hypot(r[j] / 100 - ax, r[j + 1] / 100 - ay), ux = (r[j] / 100 - ax) / l, uy = (r[j + 1] / 100 - ay) / l;
  let q = azar(e.id * 5.9 + 2.3), t: Cerca = 'abierto'; for (const [k, w] of b.cer) { t = k; if ((q -= w) < 0) break; } if (d < 2 && (t === 'seto' || t === 'muro')) t = 'reja';
  const n = Math.max(1, Math.floor(l / 3.1 + .35)), v = l / n, p = Math.min(l - .8, (Math.floor(n / 2) + .5) * v), gar = n > 1 && d > 3.5 && l > 5.6, P = (s: number, f: number): [number, number] => [ax + ux * s + uy * f, ay + uy * s - ux * f];
  // tramos cerrados [s0, f0, s1, f1]; el paso de la puerta queda abierto y el garaje lleva porton
  const s: number[][] = []; const D = d - .05, g0 = .3, g1 = Math.min(v - .1, p - 1.1), G = gar && g1 - g0 > 2; if (t !== 'abierto') { s.push([.15, 0, .15, D], [l - .15, D, l - .15, 0], [G ? g1 : .15, D, p - .6, D], [p + .6, D, l - .15, D]); }
  return { t, d, l, p, G, g0, g1, P, ux, uy, s: s.filter(a => Math.hypot(a[2] - a[0], a[3] - a[1]) > .2), alto: t === 'seto' ? 1.15 : t === 'muro' ? 2.1 : t === 'balaustre' ? 1.35 : 1.85 };
}
export type Jardin = NonNullable<ReturnType<typeof jardin>>;
const LADR = h('#a87358', '#9c6750', '#94604a'), HOJA = h('#3f5a2a', '#4a6631', '#38502a'), HOR = hex('#b9b5ac');
export function dibujaJardin(m: Malla, e: { id: number }, J: Jardin, b: Barrio, azar: (n: number) => number, niv: number) {
  const { P, t, l, d } = J, q = azar(e.id * 2.9), eli = <X>(a: X[], k: number) => a[Math.floor(azar(e.id * k) * a.length)], lad = q < b.bajoLad, cb = lad ? eli(LADR, 3.3) : eli(b.bajo, 3.3), re = eli(b.reja, 7.7), pil = azar(e.id * 4.7) < b.pilar, hoja = eli(HOJA, 1.9);
  const piso = (a: number, c: number, f0: number, f1: number, y: number) => { const v = ([[a, f1], [c, f1], [c, f0], [a, f0]] as [number, number][]).map(([s, f]) => { const p = P(s, f); return [p[0], y, -p[1]]; }); m.quad(v); };
  const caja = (s: number, f: number, y: number, a: number, h: number, g: number) => { const p = P(s, f); m.caja(p[0], y, -p[1], J.ux, -J.uy, a, h, g); };
  m.usa(K.SUELO, C.PAS, hex('#66733d')); piso(.1, l - .1, 0, d, .02); m.usa(K.SUELO, C.ADO, hex('#a89d8d')); piso(J.p - .6, J.p + .6, 0, d, .035); if (J.G) { m.usa(K.SUELO, C.CON, hex('#9c978d')); piso(J.g0, J.g1, 0, d, .035); }
  const linea = (s0: number, f0: number, s1: number, f1: number, por: boolean) => {
    const A = P(s0, f0), B = P(s1, f1), L = Math.hypot(B[0] - A[0], B[1] - A[1]), ux = (B[0] - A[0]) / L, uz = -(B[1] - A[1]) / L, cx = (A[0] + B[0]) / 2, cz = -(A[1] + B[1]) / 2, c = (y: number, a: number, g: number) => m.caja(cx, y, cz, ux, uz, L, a, g);
    if (!por && t === 'seto') { m.usa(K.LISO, C.BOS, hoja); c(0, 1.15, .5); return; }
    if (!por && t === 'muro') { m.usa(K.LISO, lad ? C.LAD : C.EST, cb); c(0, 2.1, .18); m.usa(K.LISO, C.HOR, HOR); if (niv < 2) c(2.1, .07, .26); return; }
    const y0 = por ? .06 : t === 'balaustre' ? .4 : .5, y1 = J.alto, met = t === 'balaustre' ? hex(BLA) : re; if (!por) { m.usa(K.LISO, lad ? C.LAD : C.EST, cb); c(0, y0, .16); }
    if (niv > 1) return; m.usa(K.METAL, 0, met); for (const y of [y0 + .08, y1 - .12]) c(y, .035, .03); if (t === 'balaustre') c(y1 - .12, .1, .16); const paso = (niv ? .6 : t === 'balaustre' ? .18 : .14), n = Math.max(2, Math.round(L / paso)), r = niv ? .02 : t === 'balaustre' ? .035 : .011; for (let i = 0; i <= n; i++) { const k = -L / 2 + L * i / n; m.tubo(cx + ux * k, y0, cz + uz * k, r, r, y1 - y0, 3, false); }
  };
  for (const [a, f, c, g] of J.s) linea(a, f, c, g, false); if (t === 'abierto') return; if (J.G) linea(J.g0, d - .05, J.g1, d - .05, true);
  if (t !== 'seto' && niv < 2) { linea(J.p + .6, d - .05, J.p + .6, Math.max(.4, d - 1.2), true); } // hoja de la puerta, abierta
  if (pil && t !== 'seto' && t !== 'muro') { const c = [.15, J.p - .62, J.p + .62, l - .15]; if (J.G) c.push(J.g1); for (const [a, , g] of J.s) if (g - a > 4) c.push((a + g) / 2); for (const s of c) { m.usa(K.LISO, lad ? C.LAD : C.EST, cb); caja(s, d - .05, 0, .3, J.alto + .08, .3); if (niv < 2) { m.usa(K.LISO, C.HOR, HOR); caja(s, d - .05, J.alto + .08, .38, .06, .38); } } }
  if (!niv && d > 1.9) for (let i = 0; i < 5; i++) { const s = .7 + (l - 1.4) * azar(e.id * 3 + i * 1.7), r = .25 + .22 * azar(e.id + i * 9.1), p = P(s, .55 + azar(e.id * 7 + i) * .3); if (Math.abs(s - J.p) < 1 || J.G && s < J.g1 + .5) continue; m.usa(K.LISO, C.BOS, HOJA[i % 3]); m.tubo(p[0], 0, -p[1], r * .7, r, r * 1.1, 7, false); m.tubo(p[0], r * 1.1, -p[1], r, r * .45, r * .7, 7); }
}
