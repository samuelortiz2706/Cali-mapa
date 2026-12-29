import * as T from 'three';
import { hacerCarro } from './carro';
import { hacerPersona } from './persona';
import { U } from './material';
/** Un carro y un personaje en la cuadra de muestra; el personaje camina ida y vuelta por el anden. */
export function hacerMuestra(esc: T.Scene) {
  const c = hacerCarro(), p = hacerPersona(); esc.add(c.g, p.g);
  c.g.position.set(357.6, 0, -3414.5); c.g.rotation.y = Math.PI / 2 - .075; c.ruedas[0].rotation.y = c.ruedas[1].rotation.y = .28; const A = new T.Vector3(366.3, .15, -3405), B = new T.Vector3(367.9, .15, -3424); let s = 0, d = 1; const E = { c, p, camina: 1.35, quieto: false, enSitio: false, luces: true };
  return Object.assign(E, { paso(dt: number) { c.foco.intensity = E.luces ? U.uNoche.value * 160 : 0; const L = A.distanceTo(B); if (!E.quieto) { s += dt * E.camina * d; if (s > L) { s = L; d = -1; } if (s < 0) { s = 0; d = 1; } p.g.position.lerpVectors(A, B, s / L); const v = B.clone().sub(A).multiplyScalar(d), o = Math.atan2(v.x, v.z); let e = o - p.g.rotation.y; e = Math.atan2(Math.sin(e), Math.cos(e)); p.g.rotation.y += e * Math.min(1, dt * 6); } p.anima(dt, E.quieto && !E.enSitio ? 0 : E.camina); } });
}
