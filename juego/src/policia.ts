import * as T from 'three';
import { choca, rayo, suelo } from './fisica';
import { D } from './mundo';
import { busca, cercanas, desplaza, enArista, POLICIA, tramoDe, type Arista } from './red';
import type { Flota, Mando, Veh } from './vehiculos';
import type { Trafico } from './trafico';
import type { Gente, Peaton } from './gente';
import type { Jugador } from './jugador';
const PI = Math.PI, ang = (a: number) => Math.atan2(Math.sin(a), Math.cos(a)), lim = T.MathUtils.clamp;
/** Una patrulla o moto que persigue con la misma fisica que el jugador. */
interface Unidad { v: Veh; m: Mando; px: number[]; py: number[]; pv: number[]; i: number; tr: number; ofi: Peaton[]; fuera: boolean; atasco: number; rev: number; veces: number; tb: number; lejos: number }
/** Nivel de busqueda de 1 a 5 estrellas. */
export class Policia {
  calor = 0; nivel = 0; l: Unidad[] = []; oculto = 0; ux = 0; uy = 0; visto = false; agarra = 0; preso = 0; crono = 0; sem = 7177; ira = 0; ultimo = ''; detenidos = 0; llego = false; espera = 0;
  constructor(public f: Flota, public tf: Trafico, public ge: Gente, public j: Jugador) { }
  az() { this.sem = (this.sem * 48271) % 2147483647; return this.sem / 2147483647; }
  limite() { return 10 + this.nivel * 6; }
  /** Registra un delito si alguien lo vio. min: estrellas minimas que deja. */
  delito(que: string, puntos: number, min = 0, siempre = false) {
    if (this.preso) return; const { x, y } = this.j; if (!siempre && !this.nivel && !this.ge.l.some(p => !['cae', 'suelo'].includes(p.est) && Math.hypot(p.x - x, p.y - y) < 55) && !this.tf.l.some(a => Math.hypot(a.v.x - x, a.v.y - y) < 45)) return;
    this.calor = Math.min(5.9, Math.max(this.calor + puntos, min)); const n = Math.min(5, Math.floor(this.calor)); if (n > this.nivel) { if (!this.nivel) { this.llego = false; this.espera = 0; } this.nivel = n; this.crono = Math.min(this.crono, 1.5); } this.ultimo = que; this.oculto = 0; this.ux = x; this.uy = y;
  }
  ve(x: number, y: number, z: number, alc: number) { const j = this.j; return Math.hypot(j.x - x, j.y - y) < alc && Math.abs(j.z - z) < 6 && rayo(x, y, j.x, j.y, z + 1.3, j.z + 1.1) === 1; }
  crea(cam: T.Camera) {
    const { x, y } = this.j; cam.getWorldDirection(W); const fx = W.x, fy = -W.z, c = cercanas(x, y, 230).filter(e => !e.bus && e.rango >= 1 && !e.h && e.L > 18); const dest = tramoDe(x, y); if (!dest) return; for (let i = 0; i < 24; i++) { const e = c[Math.floor(this.az() * c.length)]; if (!e) return; const s = e.r0 + 4 + this.az() * (e.L - e.r0 - e.r1 - 8), P = enArista(e, s, desplaza(e, 0)), d = Math.hypot(P[0] - x, P[1] - y), del = (P[0] - x) * fx + (P[1] - y) * fy > 0; if (d > 235 || d < (del ? 140 : 75)) continue; const k = this.nivel >= 2 && this.l.filter(u => u.v.t.k === 'POLIMOTO').length < this.l.length * .4 ? 'POLIMOTO' : 'PATRULLA'; if (this.f.toca(k, P[0], P[1], P[3])) continue; const r = busca(e, dest.e, 900); if (!r || r.reduce((a, b) => a + b.L, 0) > (i < 14 ? 330 : 650)) continue;
      const v = this.f.agrega(k, P[0], P[1], P[3]); v.efimero = true; this.alta(v); v.vx = Math.cos(P[3]) * 9; v.vy = Math.sin(P[3]) * 9; return; }
  }
  alta(v: Veh) { const u: Unidad = { v, m: { gas: 0, dir: 0, mano: false }, px: [], py: [], pv: [], i: 0, tr: 0, ofi: [], fuera: false, atasco: 0, rev: 0, veces: 0, tb: 0, lejos: 0 }; v.mando = u.m; v.sirena = true; v.poli = u; this.l.push(u); return u; }
  baja(u: Unidad, borra: boolean) { const i = this.l.indexOf(u); if (i >= 0) this.l.splice(i, 1); u.v.mando = null; u.v.poli = null; u.v.sirena = false; for (const o of u.ofi) this.ge.quita(o); if (borra) this.f.quita(u.v); else { u.v.mueve = true; if (u.v !== this.f.conduce) this.tf.adopta(u.v); } }
  /** Camino por la red vial hasta el ultimo sitio donde vieron al jugador, con velocidad segun las curvas. */
  traza(u: Unidad, x: number, y: number) {
    const v = u.v, a = tramoDe(v.x, v.y, v.r, v.z), b = tramoDe(x, y); u.px = []; u.py = []; u.pv = []; u.i = 0; if (!a || !b) return; const r = busca(a.e, b.e, 1200); if (!r) return; const pon = (e: Arista, s: number) => { const P = enArista(e, s, desplaza(e, 0)), n = u.px.length; if (n && Math.hypot(P[0] - u.px[n - 1], P[1] - u.py[n - 1]) < 2) return; u.px.push(P[0]); u.py.push(P[1]); }; let L = 0;
    r.forEach((e, k) => { if (L > 420) return; const s0 = k ? e.r0 : a.s + 4, s1 = k === r.length - 1 ? b.s : e.L - e.r1; L += Math.max(0, s1 - s0); for (let s = s0; s < s1; s += 6) pon(e, s); if (s1 > s0) pon(e, s1); }); const n = u.px.length; for (let i = 0; i < n; i++) { const p = Math.max(0, i - 1), q = Math.min(n - 1, i + 1), a0 = Math.atan2(u.py[i] - u.py[p], u.px[i] - u.px[p]), a1 = Math.atan2(u.py[q] - u.py[i], u.px[q] - u.px[i]), g = i && i < n - 1 ? Math.abs(ang(a1 - a0)) : 0, l = Math.hypot(u.px[q] - u.px[p], u.py[q] - u.py[p]) / 2; u.pv.push(Math.min(27, Math.sqrt(6.2 * l / Math.max(.02, g)))); } for (let i = n - 2; i >= 0; i--) u.pv[i] = Math.min(u.pv[i], Math.sqrt(u.pv[i + 1] ** 2 + 2 * 5 * Math.hypot(u.px[i + 1] - u.px[i], u.py[i + 1] - u.py[i])));
  }
  conduce(u: Unidad, dt: number) {
    const v = u.v, m = u.m, j = this.j, c = Math.cos(v.r), s = Math.sin(v.r), w = v.vx * c + v.vy * s, d = Math.hypot(this.ux - v.x, this.uy - v.y), jv = j.veh, uj = jv ? Math.hypot(jv.vx, jv.vy) : 0; let tx = this.ux, ty = this.uy, vd = 0; const dir = this.visto && d < 55 && rayo(v.x, v.y, tx, ty, v.z + .7, j.z + .7) === 1;
    if (dir) { if (jv) { tx += jv.vx * Math.min(1.2, d / 20); ty += jv.vy * Math.min(1.2, d / 20); } vd = Math.sqrt(2 * 4.5 * Math.max(0, d - (jv && uj > 3 ? 1 : v.t.moto ? 5 : 7.5))) + uj * .9; vd = Math.min(vd, uj + 11, v.t.vmax * .93); u.tr = 0; }
    else { if ((u.tr -= dt) < 0 || u.i >= u.px.length - 1) { let x = this.ux, y = this.uy; if (!this.visto && d < 45) { x += (this.az() - .5) * 260; y += (this.az() - .5) * 260; } this.traza(u, x, y); u.tr = this.visto ? 2.6 : 9; if (!u.px.length) u.tr = 1.5; } while (u.i < u.px.length - 1 && Math.hypot(u.px[u.i] - v.x, u.py[u.i] - v.y) > Math.hypot(u.px[u.i + 1] - v.x, u.py[u.i + 1] - v.y)) u.i++; let k = u.i, q = 0; const la = 5 + Math.abs(w) * .5; while (k < u.px.length - 1 && q < la) { q += Math.hypot(u.px[k + 1] - u.px[k], u.py[k + 1] - u.py[k]); k++; } if (u.px.length) { tx = u.px[k]; ty = u.py[k]; vd = Math.min(u.pv[Math.min(u.i + 1, u.pv.length - 1)], 14 + this.nivel * 2.7); if (k === u.px.length - 1 && !this.visto) vd = Math.min(vd, 7); } }
    // esquiva lo que tenga delante
    { const al = 6 + Math.max(0, w) * .95; for (const o of this.f.radio(v.x + c * al * .6, v.y + s * al * .6, al)) { if (o === v || o === jv) continue; const a = (o.x - v.x) * c + (o.y - v.y) * s, b = -(o.x - v.x) * s + (o.y - v.y) * c, an = v.t.an + o.t.an + .5; if (a < 1 || a > al + 3 || Math.abs(b) > an) continue; const oy = o.vx * c + o.vy * s; if (oy > w + 1) continue; const q = b > 0 ? -1 : 1, e = (an - Math.abs(b) + .4) * q; tx -= s * e * 1.6; ty += c * e * 1.6; if (a < 9 + w * .45) vd = Math.min(vd, Math.max(4, oy + 5)); break; } }
    const e = ang(Math.atan2(ty - v.y, tx - v.x) - v.r); if (Math.abs(e) > .5) vd = Math.min(vd, Math.abs(e) > 1.2 ? 4.5 : 8.5);
    if (u.rev > 0) { u.rev -= dt; m.gas = -1; m.dir = -Math.sign(e); m.mano = false; return; } if (Math.abs(e) > 2.1 && d > 12 && Math.abs(w) < 4) { u.rev = 1.1; } m.dir = lim(e * 2.3, -1, 1); m.gas = vd < .6 ? (w > .5 ? -1 : 0) : lim((vd - w) * .5, -1, 1); m.mano = vd < .6 && Math.abs(w) < .8;
    if (vd > 2 && Math.abs(w) < .8) { if ((u.atasco += dt) > 1.3) { u.atasco = 0; u.rev = 1.0 + this.az() * .7; u.veces++; } } else if (Math.abs(w) > 4) { u.atasco = 0; u.veces = Math.max(0, u.veces - dt); }
  }
  /** Los agentes se bajan cuando el jugador esta quieto o a pie y cerca. */
  agentes(u: Unidad, dt: number) {
    const v = u.v, j = this.j, d = Math.hypot(j.x - v.x, j.y - v.y), uj = j.veh ? Math.hypot(j.veh.vx, j.veh.vy) : 0, w = Math.hypot(v.vx, v.vy); u.tb -= dt;
    if (!u.fuera) { if (this.visto && d < 17 && w < 2 && uj < 1.5 && u.tb < 0) { u.fuera = true; u.tb = 3; Object.assign(u.m, { gas: 0, dir: 0, mano: true }); const a = v.quien; for (const s of v.t.moto ? [1] : [-1, 1]) { const p = this.ge.baja(v, s, v.t.moto ? 12 : 9); p.asp = s < 0 && a ? a.asp : p.asp; p.poli = true; p.est = 'poli'; u.ofi.push(p); } } return; }
    Object.assign(u.m, { gas: 0, dir: 0, mano: true }); const vuelve = !this.nivel || (j.veh && uj > 4 && d > 14) || d > 48; let lis = true; for (let i = u.ofi.length - 1; i >= 0; i--) { const p = u.ofi[i]; if (p.est !== 'poli') { lis = false; continue; } const dj = Math.hypot(j.x - p.x, j.y - p.y); if (vuelve) { if (this.f.dist(v, p.x, p.y) < .9 || (u.tb < -7)) { this.ge.quita(p); u.ofi.splice(i, 1); } else { this.ge.hacia(p, v.x, v.y, 4.6, dt); lis = false; } } else { const db = j.veh ? this.f.dist(j.veh, p.x, p.y) : dj - .45; this.ge.hacia(p, j.x, j.y, db < .45 ? 0 : dj < 2.5 ? 2.8 : 5.0, dt); if (dj < 1.6) p.r += ang(Math.atan2(j.y - p.y, j.x - p.x) - p.r) * Math.min(1, dt * 8); if (db < 1 && Math.abs(p.z - j.z) < 1.2 && (j.veh ? uj < 1.3 : true)) this.ira = 2; } } if (!vuelve) u.tb = 0; if (lis && !u.ofi.length) { u.fuera = false; u.tb = 2; }
  }
  detiene() { this.preso = .01; this.detenidos++; }
  /** Se quedo sin vida: despierta en la clinica real mas cercana. */
  herido = false; hiere() { if (this.preso) return; this.herido = true; this.preso = .01; }
  libera() {
    const j = this.j, v = j.veh; for (const u of [...this.l]) this.baja(u, true); this.calor = this.nivel = this.agarra = 0; this.visto = false; const c = [...(this.herido ? CLINICAS : POLICIA)].sort((a, b) => Math.hypot(a[1] - j.x, a[2] - j.y) - Math.hypot(b[1] - j.x, b[2] - j.y))[0]; if (v) { v.vx = v.vy = v.w = 0; this.j.sale(); }
    const e = tramoDe(c[1], c[2])?.e; let ok = false; if (e) for (let i = 0; i < 40 && !ok; i++) { const s = Math.min(e.L, i * 2), P = enArista(e, s, e.a / 2 + 1.2); if (!choca(P[0], P[1], .3, .1, 1.7).length && !this.f.cerca(P[0], P[1]).some(q => this.f.dist(q, P[0], P[1]) < .5)) { j.pon(P[0], P[1], P[3]); ok = true; } } if (!ok) j.aCalle(c[1], c[2]); j.z = suelo(j.x, j.y, .5); j.dice(this.herido ? `Te atendieron en: ${c[0]}` : `Quedaste libre junto a: ${c[0]}`);
  }
  paso(dt: number, cam: T.Camera) {
    if (this.preso) { const a = this.preso; this.preso += dt; if (a < 2.2 && this.preso >= 2.2) this.libera(); if (this.preso > 3.4) { this.preso = 0; this.herido = false; } }
    const j = this.j; if (!this.nivel && !this.l.length) return; this.crono -= dt; this.ira = Math.max(0, this.ira - 1);
    if (this.nivel) { const alc = 70 + this.nivel * 12; this.visto = !this.preso && (this.l.some(u => this.ve(u.v.x, u.v.y, u.v.z, alc) || u.ofi.some(p => p.est === 'poli' && this.ve(p.x, p.y, p.z, 50))) || this.tf.l.some(a => a.v.t.k === 'PATRULLA' && this.ve(a.v.x, a.v.y, a.v.z, 60))); this.espera += dt; if (this.visto || this.l.some(u => Math.hypot(u.v.x - this.ux, u.v.y - this.uy) < 45)) this.llego = true; if (this.visto) { this.oculto = 0; this.ux = j.x; this.uy = j.y; } else if (!this.preso && (this.llego || this.espera > 45) && (this.oculto += dt) > this.limite()) { this.calor = this.nivel = 0; }
      const n = [0, 1, 2, 3, 4, 6][this.nivel]; if (this.crono < 0) { this.crono = 1.4; if (this.l.length < n) this.crea(cam); }
      this.agarra = this.ira || (this.l.some(u => this.f.dist(u.v, j.x, j.y) < 0)) ? this.agarra + dt : Math.max(0, this.agarra - dt * 1.5); if (this.agarra > 1.5 && !this.preso) this.detiene(); } else { this.visto = false; this.agarra = 0; }
    for (const u of [...this.l]) { const v = u.v, d = Math.hypot(v.x - j.x, v.y - j.y); if (v === this.f.conduce) { for (const o of u.ofi) { o.poli = false; o.est = 'quieto'; o.t = 6; } u.ofi = []; this.baja(u, false); v.mueve = false; continue; } if (!this.nivel && !u.fuera && !u.ofi.length) { this.baja(u, false); continue; } u.lejos = d > 270 ? u.lejos + dt : 0; if (u.lejos > 3 || (u.veces > 4 && d > 50) || (u.veces > 9 && d > 25)) { this.baja(u, true); continue; } this.agentes(u, dt); if (!u.fuera) this.conduce(u, dt); }
  }
}
const W = new T.Vector3(); void PI;
const CLINICAS = D.neg.filter((n: any) => n[1] === 'clinica' && !/vet|mascota|est[eé]tic|spa|dental|odont|imagen|laborat/i.test(n[0])).map((n: any) => [n[0], n[2], n[3]]) as [string, number, number][];
