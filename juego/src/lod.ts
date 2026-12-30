import * as T from 'three';
import { Malla, hex } from './malla';
import { CELDAS, CAT, edif, letrasDe, mE, type Celda, type Trozo } from './mundo';
import { edificioDetalle, localFino } from './detalle';
/** Tres niveles por celda de 50 m: 0 completo, 1 medio, 2 dentro de la malla de la zona. Construye poco a poco, lo cercano primero. */
export class Niveles {
  g = new T.Group(); dist = [110, 280]; vivas: Celda[] = []; tarea: { c: Celda; q: number; m: Malla; it: Generator<void> } = null; pend = 0; n = 0;
  alta(k: string) { this.vivas.push(...CELDAS[k]); }
  baja(k: string) { for (const c of CELDAS[k]) this.quita(c); if (this.tarea?.c.ch === k) this.tarea = null; this.vivas = this.vivas.filter(c => c.ch !== k); }
  quita(c: Celda) { if (c.m) { this.g.remove(c.m); c.m.geometry.dispose(); c.m = null; } c.niv = c.quiere = 2; }
  *arma(c: Celda, m: Malla, q: number) { for (const i of c.ids) { const e = edif(i); yield* edificioDetalle(m, e, letrasDe(e), q); } if (!q) for (const l of c.let) localFino(m, l, hex((CAT[l[2]] ?? CAT.otro)[2])); }
  /** Devuelve cuantas celdas faltan por ajustar. */
  paso(cam: T.Vector3, vivos: Map<string, Trozo>, ms: number) {
    const t0 = performance.now(), x = cam.x, y = -cam.z, [L0, L1] = this.dist;
    if (this.n++ % 6 === 0 || ms > 20) { this.pend = 0; for (const c of this.vivas) { const b = c.b, d = Math.hypot(Math.max(b[0] - x, 0, x - b[2]), Math.max(b[1] - y, 0, y - b[3]), Math.max(0, cam.y - 12)), k = c.gr ? 1.8 : 1, h = (n: number) => c.niv <= n ? 1.12 : 1; c.d = d; c.quiere = d < L0 * h(0) ? 0 : d < L1 * k * h(1) ? 1 : 2; if (c.quiere !== c.niv) this.pend++; } for (const [, t] of vivos) if (t.cab) t.cab.visible = Math.hypot(t.x - x, t.y - y, cam.y) < 420; }
    if (!this.pend) return 0;
    while (performance.now() - t0 < ms) {
      if (!this.tarea) { let b: Celda = null; for (const c of this.vivas) if (c.quiere !== c.niv) { if (c.quiere === 2) { this.quita(c); vivos.get(c.ch).compacta(); this.pend--; } else if (!b || c.d < b.d) b = c; } if (!b) break; const m = new Malla(); this.tarea = { c: b, q: b.quiere, m, it: this.arma(b, m, b.quiere) }; }
      const t = this.tarea; if (!t.it.next().done) continue; this.tarea = null; const c = t.c, an = c.niv; if (c.m) { this.g.remove(c.m); c.m.geometry.dispose(); c.m = null; }
      if (!t.m.vacia) { c.m = new T.Mesh(t.m.geo(), mE); c.m.castShadow = c.m.receiveShadow = true; c.m.matrixAutoUpdate = false; this.g.add(c.m); } c.niv = t.q; this.pend--; if (an === 2) vivos.get(c.ch).compacta();
    }
    return this.pend;
  }
}
