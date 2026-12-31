/** Ciclos de caminar y de correr. Angulos en grados medidos a ojo sobre videos de referencia (ver CREDITOS.md) y escritos a mano:
 *  0 = colgando recto hacia abajo, + = hacia adelante; en el pie, 0 = plano y - = punta abajo. El ciclo empieza cuando el talon de esa pierna toca el piso. */
export interface Ciclo { t: number[]; muslo: number[]; pierna: number[]; pie: number[]; brazo: number[]; ante: number[]; /** metros que avanza el cuerpo en un ciclo completo */ avance: number }
const parejo = Array.from({ length: 16 }, (_, i) => i / 16), medio = [0, .27, .54, .68, .79, .9];
export const CAMINA: Ciclo = { t: parejo, avance: 1.42,
  muslo: [26, 28, 24, 18, 4, -11, -17, -21, -25, -15, 0, 8, 17, 25, 27, 26],
  pierna: [14, 0, -11, -13, -14, -16, -18, -24, -29, -48, -60, -60, -44, -16, -1, 17],
  pie: [17, 0, 0, 0, 0, -3, -11, -23, -33, -58, -66, -64, -45, -16, 0, 14],
  brazo: [-36, -33, -21, -11, 0, 12, 24, 32, 36, 26, 15, 8, -3, -20, -30, -38],
  ante: [-31, -26, -12, 1, 15, 38, 56, 66, 69, 62, 45, 28, 4, -12, -17, -28] };
export const CORRE: Ciclo = { t: [...medio.map(v => v / 2), ...medio.map(v => v / 2 + .5)], avance: 3.44,
  muslo: [28, 29, -40, -51, -45, -39, -18, 13, 44, 69, 58, 50],
  pierna: [29, -32, -33, -62, -101, -113, -124, -108, -73, -38, 18, 20],
  pie: [10, 0, -32, -108, -138, -148, -145, -139, -112, -59, 9, 9],
  brazo: [-88, -88, -72, -35, 14, 32, 26, 28, -8, -45, -78, -90],
  ante: [-35, -45, -28, 22, 92, 122, 138, 140, 92, 28, 8, -14] };
/** Curva periodica que pasa por las poses sin pasarse de largo (Fritsch-Carlson). */
function curva(t: number[], v: number[]) {
  const n = t.length, h = t.map((q, i) => (i + 1 < n ? t[i + 1] : 1 + t[0]) - q), d = v.map((q, i) => (v[(i + 1) % n] - q) / h[i]), m = v.map((_, i) => { const a = (i + n - 1) % n, p = d[a], q = d[i]; if (p * q <= 0) return 0; const w1 = 2 * h[i] + h[a], w2 = h[i] + 2 * h[a]; return (w1 + w2) / (w1 / p + w2 / q); });
  return (u: number) => { u -= Math.floor(u); let i = n - 1; while (i > 0 && t[i] > u) i--; const k = (i + 1) % n, s = (u - t[i]) / h[i], s2 = s * s, s3 = s2 * s; return ((2 * s3 - 3 * s2 + 1) * v[i] + (s3 - 2 * s2 + s) * h[i] * m[i] + (3 * s2 - 2 * s3) * v[k] + (s3 - s2) * h[i] * m[k]) * Math.PI / 180; };
}
const de = (c: Ciclo) => ({ muslo: curva(c.t, c.muslo), pierna: curva(c.t, c.pierna), pie: curva(c.t, c.pie), brazo: curva(c.t, c.brazo), ante: curva(c.t, c.ante) });
export const camina = de(CAMINA), corre = de(CORRE);
/** Altura de la cadera al correr, en largos de pierna y por media vuelta: baja al apoyar y sube en el vuelo. */
const al = curva([0, .27, .54, .68, .79, .9], [.967, .945, .955, .972, .988, .985]);
export const alto = (u: number) => al(u * 2) * 180 / Math.PI;
