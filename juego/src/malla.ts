import * as T from 'three';
export type Col = [number, number, number];
export const hex = (h: string): Col => { const c = new T.Color(h); return [c.r, c.g, c.b]; };  // sRGB -> lineal
/** Clases de superficie que entiende el material del mundo. */
export const K = { LISO: 0, MURO: 1, SUELO: 2, VIDRIO: 3, LUZ: 4, AGUA: 5, PINTURA: 6, METAL: 7, CUARTO: 8 };
/** Capas de textura (tex/info.json). */
export const C = { ASF: 0, CON: 1, AND: 2, PAS: 3, BOS: 4, TIE: 5, ADO: 6, LAD: 7, EST: 8, TEJ: 9, ZIN: 10, HOR: 11, COR: 12 };
/** Normales y colores a 4 componentes: Direct3D no tiene formatos de 3 bytes y convertirlos en el controlador causa tirones. */
export const n4 = (n: number[]) => { const k = n.length / 3, a = new Int8Array(k * 4); for (let i = 0; i < k; i++) { a[i * 4] = Math.round(n[i * 3] * 127); a[i * 4 + 1] = Math.round(n[i * 3 + 1] * 127); a[i * 4 + 2] = Math.round(n[i * 3 + 2] * 127); } return new T.BufferAttribute(a, 4, true); };
/** Acumulador de geometria: todo un chunk acaba en una sola llamada de dibujo. */
export class Malla {
  p: number[] = []; n: number[] = []; u: number[] = []; c: number[] = []; d: number[] = []; w: number[] = []; i: number[] = [];
  k = 0; capa = 0; semilla = 0; col: Col = [1, 1, 1]; ven: [number, number] = [1, 1];
  usa(k: number, capa: number, col: Col, semilla = 0, ven: [number, number] = [1, 1]) { this.k = k; this.capa = capa; this.col = col; this.semilla = semilla; this.ven = ven; return this; }
  v(x: number, y: number, z: number, nx: number, ny: number, nz: number, u: number, v: number) {
    this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(...this.col); this.d.push(this.k, this.capa, this.semilla); this.w.push(this.ven[0], this.ven[1]); return this.p.length / 3 - 1;
  }
  cara(a: number, b: number, c: number, d: number) { this.i.push(a, b, c, a, c, d); }
  /** Cuadrilatero en sentido antihorario visto desde fuera; uv en metros. */
  quad(P: number[][], u0 = 0, v0 = 0) {
    const [a, b, c, d = c] = P, e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], f = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
    let nx = e[1] * f[2] - e[2] * f[1], ny = e[2] * f[0] - e[0] * f[2], nz = e[0] * f[1] - e[1] * f[0]; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    const L = Math.hypot(...e as [number, number, number]) || 1, ex = e.map(q => q / L), g = [ny * ex[2] - nz * ex[1], nz * ex[0] - nx * ex[2], nx * ex[1] - ny * ex[0]];
    const q = P.map(s => { const r = [s[0] - a[0], s[1] - a[1], s[2] - a[2]]; return this.v(s[0], s[1], s[2], nx, ny, nz, u0 + r[0] * ex[0] + r[1] * ex[1] + r[2] * ex[2], v0 + r[0] * g[0] + r[1] * g[1] + r[2] * g[2]); });
    if (q.length === 3) this.i.push(q[0], q[1], q[2]); else this.cara(q[0], q[1], q[2], q[3]);
  }
  /** Caja orientada: centro de la base, eje x (ux,uz), medidas ancho/alto/fondo. */
  caja(x: number, y: number, z: number, ux: number, uz: number, a: number, h: number, f: number, abajo = false) {
    const vx = -uz, vz = ux, P = (s: number, t: number, r: number) => [x + ux * a / 2 * s + vx * f / 2 * t, y + h * r, z + uz * a / 2 * s + vz * f / 2 * t];
    this.quad([P(-1, 1, 0), P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1)]); this.quad([P(1, -1, 0), P(-1, -1, 0), P(-1, -1, 1), P(1, -1, 1)]);
    this.quad([P(1, 1, 0), P(1, -1, 0), P(1, -1, 1), P(1, 1, 1)]); this.quad([P(-1, -1, 0), P(-1, 1, 0), P(-1, 1, 1), P(-1, -1, 1)]);
    this.quad([P(-1, 1, 1), P(1, 1, 1), P(1, -1, 1), P(-1, -1, 1)]); if (abajo) this.quad([P(-1, -1, 0), P(1, -1, 0), P(1, 1, 0), P(-1, 1, 0)]);
  }
  /** Cilindro o cono vertical. */
  tubo(x: number, y: number, z: number, r0: number, r1: number, h: number, s = 8, tapa = true) {
    const b = this.p.length / 3; for (let q = 0; q <= s; q++) { const a = q / s * Math.PI * 2, cx = Math.cos(a), cz = Math.sin(a); this.v(x + cx * r0, y, z + cz * r0, cx, 0, cz, a * r0, 0); this.v(x + cx * r1, y + h, z + cz * r1, cx, 0, cz, a * r0, h); }
    for (let q = 0; q < s; q++) { const o = b + q * 2; this.i.push(o, o + 1, o + 3, o, o + 3, o + 2); }
    if (tapa && r1 > .01) { const m = this.v(x, y + h, z, 0, 1, 0, 0, 0), o = this.p.length / 3; for (let q = 0; q <= s; q++) { const a = q / s * Math.PI * 2; this.v(x + Math.cos(a) * r1, y + h, z + Math.sin(a) * r1, 0, 1, 0, Math.cos(a) * r1, Math.sin(a) * r1); } for (let q = 0; q < s; q++) this.i.push(m, o + q + 1, o + q); }
  }
  /** Poligono plano con huecos: anillos en cm, x este / y norte. */
  plano(r: number[][], y: number, uvM = 1) {
    const a = r.map(q => { const o: T.Vector2[] = []; for (let i = 0; i < q.length; i += 2) o.push(new T.Vector2(q[i] / 100, q[i + 1] / 100)); return o; });
    const f = T.ShapeUtils.triangulateShape(a[0], a.slice(1)), b = this.p.length / 3; for (const q of a) for (const s of q) this.v(s.x, y, -s.y, 0, 1, 0, s.x * uvM, s.y * uvM);
    for (const t of f) this.i.push(b + t[0], b + t[1], b + t[2]);
  }
  /** Muro vertical a lo largo de un anillo (en cm); exterior antihorario = normal hacia fuera. */
  borde(r: number[], y0: number, y1: number) {
    for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length, ax = r[i] / 100, ay = -r[i + 1] / 100, bx = r[j] / 100, by = -r[j + 1] / 100; if (Math.hypot(bx - ax, by - ay) < .02) continue; this.quad([[ax, y0, ay], [bx, y0, by], [bx, y1, by], [ax, y1, ay]]); }
  }
  geo() {
    const g = new T.BufferGeometry(), f = (n: string, a: number[], s: number) => g.setAttribute(n, new T.BufferAttribute(new Float32Array(a), s));
    f('position', this.p, 3); f('uv', this.u, 2); f('color', this.c, 3); f('dat', this.d, 3); f('ven', this.w, 2);
    g.setAttribute('normal', n4(this.n));
    g.setIndex(this.p.length / 3 > 65535 ? new T.BufferAttribute(new Uint32Array(this.i), 1) : new T.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return g;
  }
  get vacia() { return !this.i.length; }
}
