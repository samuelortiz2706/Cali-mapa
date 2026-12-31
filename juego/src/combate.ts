/** Combate sencillo: punos y una pistola. Nadie muere: el que cae se queda un rato en el piso. */
import * as T from 'three';
import { choca, rayo, suelo } from './fisica';
import type { Gente, Peaton } from './gente';
import type { Jugador } from './jugador';
import type { Policia } from './policia';
import type { Flota, Veh } from './vehiculos';
const ang = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), CAIDOS = ['cae', 'suelo', 'levanta'];
export const CARGADOR = 12;
export class Combate {
  arma = 0; balas = CARGADOR; vida = 100; recarga = 0; apunta = false; dolor = 0; g = new T.Group(); fuego = false;
  private cad = 0; private tGolpe = -1; private lado = -1; private tiro = 0; private sana = 0; private guardia = 0; private W = new T.Vector3(); private D = new T.Vector3(); private ch: { m: T.Mesh; t: number; d: number; e: number }[] = []; private li: { m: T.Mesh; t: number }[] = [];
  constructor(private j: Jugador, private ge: Gente, private pol: Policia, private f: Flota, private cam: T.PerspectiveCamera) {
    const luz = (c: number) => new T.MeshBasicMaterial({ color: new T.Color(c).multiplyScalar(3), transparent: true, blending: T.AdditiveBlending, depthWrite: false }), pol2 = new T.MeshBasicMaterial({ color: 0x9a938a, transparent: true, opacity: .55, depthWrite: false }), es = new T.IcosahedronGeometry(1, 1), ci = new T.CylinderGeometry(.006, .006, 1, 5).rotateX(Math.PI / 2).translate(0, 0, .5);
    for (let i = 0; i < 14; i++) { const m = new T.Mesh(es, i < 6 ? luz(0xffb347) : pol2); m.visible = false; this.g.add(m); this.ch.push({ m, t: 0, d: 1, e: 1 }); } for (let i = 0; i < 8; i++) { const m = new T.Mesh(ci, luz(0xffd9a0)); m.visible = false; this.g.add(m); this.li.push({ m, t: 0 }); } this.g.traverse(o => o.frustumCulled = false);
  }
  /** Chispa (fogonazo) o polvo en un punto del mundo de Three. */
  private efecto(p: T.Vector3, chispa: boolean, e: number, d: number) { const l = chispa ? this.ch.slice(0, 6) : this.ch.slice(6), c = l.sort((a, b) => a.t - b.t)[0]; c.t = c.d = d; c.e = e; c.m.position.copy(p); c.m.visible = true; }
  private traza(a: T.Vector3, b: T.Vector3) { const c = [...this.li].sort((p, q) => p.t - q.t)[0]; c.t = .06; c.m.position.copy(a); c.m.lookAt(b); c.m.scale.set(1, 1, a.distanceTo(b)); c.m.visible = true; }
  cambia(n: number) { if (this.j.veh || n === this.arma) return; this.arma = n; this.recarga = 0; this.cad = .25; }
  carga() { if (this.arma && !this.recarga && this.balas < CARGADOR) this.recarga = 1.3; }
  get puede() { return !this.j.veh && !this.pol.preso && this.j.mz >= 1; }
  /** Clic izquierdo. */
  ataca() { if (!this.puede || this.cad > 0 || this.recarga) return; if (this.arma) { if (!this.balas) return this.carga(); this.dispara(); } else { this.cad = .4; this.tGolpe = 0; this.lado *= -1; this.guardia = 3; } }
  private herir(p: Peaton, dan: number, vx: number, vy: number, fuerte: number) {
    const q = p as any; q.vi = (q.vi ?? 100) - dan; const po = p.poli; if (q.vi <= 0) { q.vi = 100; q.ko = 1; this.ge.tumba(p, vx * fuerte, vy * fuerte); } else if (!po) { if (p.est !== 'pelea') { if (this.arma === 0 && this.ge.az() < .4) { p.est = 'pelea'; p.t = 14; p.at = .7; } else { p.est = 'huye'; p.t = 8; p.tx = this.j.x; p.ty = this.j.y; } } p.x += vx * .12; p.y += vy * .12; }
    po ? this.pol.delito('Atacaste a un policía', 1, 3, true) : this.pol.delito(this.arma ? 'Le disparaste a alguien' : 'Golpeaste a alguien', this.arma ? 1 : .5, this.arma ? 2 : 1);
  }
  private dispara() {
    const j = this.j, o = this.W.copy(this.cam.position), d = this.cam.getWorldDirection(this.D); this.cad = .2; this.tiro = .9; this.balas--; j.pit = Math.min(1.1, j.pit + .012); j.r = j.yaw + Math.PI / 2; const s0 = Math.max(.2, (j.x - o.x) * d.x + (-j.y - o.z) * d.z + .35); o.addScaledVector(d, s0); const R = 95, ox = o.x, oy = -o.z, oz = o.y, dx = d.x, dy = -d.z, dz = d.y;
    let t = R * rayo(ox, oy, ox + dx * R, oy + dy * R, oz, oz + dz * R), que: Peaton | Veh | null = null, cab = false; if (dz < 0) for (let q = 0; q < 2; q++) { const z = suelo(ox + dx * t, oy + dy * t, oz + dz * t + .4); t = Math.min(t, Math.max(.3, (oz - z) / -dz)); } const h2 = dx * dx + dy * dy || 1e-6;
    for (const p of this.ge.l) { if (CAIDOS.includes(p.est)) continue; const q = ((p.x - ox) * dx + (p.y - oy) * dy) / h2; if (q < 0 || q > t) continue; const l = Math.hypot(ox + dx * q - p.x, oy + dy * q - p.y), z = oz + dz * q - p.z; if (l < .27 && z > 0 && z < 1.8) { t = Math.max(.1, q - .15); que = p; cab = z > 1.5 && l < .14; } }
    for (const v of this.f.l) { const q = ((v.x - ox) * dx + (v.y - oy) * dy) / h2; if (q < -7 || q - 7 > t || Math.hypot(ox + dx * q - v.x, oy + dy * q - v.y) > 6.5) continue; for (let s = Math.max(0, q - 7); s < Math.min(t, q + 7); s += .2) { const z = oz + dz * s; if (z > v.z + .15 && z < v.z + v.t.al && this.f.dist(v, ox + dx * s, oy + dy * s) <= .02) { t = s; que = v; break; } } }
    const fin = new T.Vector3(ox + dx * t, oz + dz * t, -(oy + dy * t)), b = this.boca(); this.efecto(b, true, .07, .05); this.traza(b, fin); this.efecto(fin, false, que && 'est' in que ? .05 : .10, .35); this.ge.asusta(j.x, j.y, 45);
    if (que && 'est' in que) { const l = Math.hypot(dx, dy) || 1; this.herir(que, cab ? 100 : 50, dx / l, dy / l, 3.2); } else if (que && (que as Veh).poli) this.pol.delito('Le disparaste a una patrulla', 1, 3, true); else this.pol.delito('Disparaste en la calle', que ? .6 : .35, 1); if (!this.balas) this.carga();
  }
  boca() { const p = this.j.p.pistola; p.updateWorldMatrix(true, false); return p.localToWorld(new T.Vector3(0, .035, .15)); }
  private golpea() { const j = this.j; let m = 1.25, w: Peaton = null; for (const p of this.ge.l) { if (CAIDOS.includes(p.est) || Math.abs(p.z - j.z) > 1) continue; const d = Math.hypot(p.x - j.x, p.y - j.y); if (d < m && Math.abs(ang(Math.atan2(p.y - j.y, p.x - j.x) - j.r)) < 1) { m = d; w = p; } } if (!w) return; const a = Math.atan2(w.y - j.y, w.x - j.x); this.efecto(new T.Vector3(w.x - Math.cos(a) * .15, w.z + 1.4, -(w.y - Math.sin(a) * .15)), false, .05, .16); this.ge.asusta(w.x, w.y, 0); this.herir(w, 34, Math.cos(a), Math.sin(a), 2.2); }
  /** Al jugador le pegan o le disparan. */
  recibe(d: number) { if (this.pol.preso) return; this.vida = Math.max(0, this.vida - d); this.sana = 6; this.dolor = 1; if (!this.vida) this.pol.hiere(); }
  paso(dt: number, der: boolean) {
    const j = this.j, p = j.p; this.cad -= dt; this.tiro -= dt; this.guardia -= dt; this.dolor = Math.max(0, this.dolor - dt * 1.6); if (this.pol.preso > 2.2) this.vida = 100; if ((this.sana -= dt) < 0) this.vida = Math.min(100, this.vida + dt * 9); if (this.recarga && (this.recarga -= dt) <= 0) { this.recarga = 0; this.balas = CARGADOR; }
    if (this.fuego && !this.arma && this.cad <= 0) this.ataca(); const ok = this.puede; this.apunta = ok && !!this.arma && !this.recarga && (der || this.tiro > 0); j.mira = this.apunta || (ok && !this.arma && this.guardia > 2.4); j.zoom += (+(this.apunta && der) - j.zoom) * Math.min(1, dt * 10);
    if (this.tGolpe >= 0) { const a = this.tGolpe; this.tGolpe += dt; if (a < .12 && this.tGolpe >= .12) this.golpea(); if (this.tGolpe > .3) this.tGolpe = -1; } const pe = p.pelea, k = Math.min(1, dt * 14); pe.apunta += (+this.apunta - pe.apunta) * k; pe.guardia += (+(ok && !this.arma && this.guardia > 0) - pe.guardia) * k; pe.golpe = this.tGolpe >= 0 ? Math.sin(Math.min(1, this.tGolpe / .3) * Math.PI) : 0; pe.lado = this.lado; pe.pit = j.pit; p.pistola.visible = ok && !!this.arma;
    // peatones que responden y policias que disparan desde 3 estrellas
    for (const q of this.ge.l) { const dx = j.x - q.x, dy = j.y - q.y, d = Math.hypot(dx, dy); if (q.est === 'pelea') { if (j.veh || d > 16 || q.t < 0 || this.pol.preso) { this.ge.retoma(q); q.inc = 0; continue; } this.ge.hacia(q, j.x, j.y, d < .95 ? 0 : 3.1, dt); if (d < 1.2) q.r += ang(Math.atan2(dy, dx) - q.r) * Math.min(1, dt * 9); q.at -= dt; q.ade = 1; q.inc = q.at > .85 ? .16 * Math.sin((1.1 - q.at) / .25 * Math.PI) : 0; if (d < 1.15 && q.at < 0) { q.at = 1.1; this.recibe(9); } }
      else if (q.est === 'poli' && this.pol.nivel >= 3 && !this.pol.preso && d < 32) { const u = q as any; u.tt = (u.tt ?? 1) - dt; if (u.tt < 0) { u.tt = .8 + this.ge.az() * .7; if (rayo(q.x, q.y, j.x, j.y, q.z + 1.4, j.z + 1.2) < 1) continue; const a = new T.Vector3(q.x + dx / d * .5, q.z + 1.38, -(q.y + dy / d * .5)), da = this.ge.az() < .62 - d * .012 - (j.veh ? .2 : 0) - Math.min(.2, j.velo * .035), b = new T.Vector3(j.x + (da ? 0 : (this.ge.az() - .5) * 2), j.z + 1.2, -(j.y + (da ? 0 : (this.ge.az() - .5) * 2))); this.efecto(a, true, .06, .05); this.traza(a, b); if (da) this.recibe(j.veh ? 5 : 10); } } }
    for (const c of this.ch) if (c.m.visible) { c.t -= dt; if (c.t <= 0) { c.m.visible = false; c.t = 0; } else c.m.scale.setScalar(c.e * (1 + (1 - c.t / c.d) * 1.5)); } for (const c of this.li) if (c.m.visible && (c.t -= dt) <= 0) { c.m.visible = false; c.t = 0; }
  }
}
void choca;
