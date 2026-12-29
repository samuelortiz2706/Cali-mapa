import * as T from 'three';
import { hacerCarro, PICANTO, PRADO, SWIFT } from './carro';
import { hacerPersona } from './persona';
import { hacerNKD } from './moto';
import { hacerCrypton, hacerNMAX } from './motos2';
import { U } from './material';
/** Vehiculos y personaje en la cuadra de muestra. Rumbo de la Calle 16 en este tramo: 0,075 rad. */
export function hacerMuestra(esc: T.Scene, hora: () => number) {
  const RU = Math.PI / 2 - .075, pon = (g: T.Group, x: number, y: number, r = RU) => { g.position.set(x, 0, -y); g.rotation.y = r; esc.add(g); };
  const carros = [hacerCarro(SWIFT), hacerCarro(PICANTO), hacerCarro(PRADO)], p = hacerPersona(), nkd = hacerNKD(), nmax = hacerNMAX(), cryp = hacerCrypton(), motos = [nkd, nmax, cryp]; esc.add(p.g); pon(carros[0].g, 357.6, 3414.5); pon(carros[1].g, 358.1, 3420.6); pon(carros[2].g, 357.05, 3407.6); pon(nkd.g, 362.7, 3409); pon(nmax.g, 362.55, 3411.4); pon(cryp.g, 362.4, 3413.7);
  for (const c of carros) c.ruedas[0].rotation.y = c.ruedas[1].rotation.y = .2; nkd.gira(.22);
  const A = new T.Vector3(366.3, .15, -3405), B = new T.Vector3(367.9, .15, -3424); let s = 0, d = 1;
  const monta = (si: boolean, q: typeof nkd = nkd) => { if (si) { q.g.add(p.g); p.g.position.set(0, 0, 0); p.g.rotation.set(0, Math.PI / 2, 0); p.monta(q.pose); q.gira(0); E.quieto = true; } else { esc.add(p.g); p.monta(null); E.quieto = false; } };
  const E = { carros, motos, p, nkd, monta, camina: 1.35, quieto: false, enSitio: false, luces: true };
  return Object.assign(E, { paso(dt: number) {
    const n = E.luces ? U.uNoche.value : 0; carros[0].foco.intensity = n * 160; carros[1].foco.intensity = carros[2].foco.intensity = 0; motos.forEach((m, i) => { m.foco.intensity = i ? 0 : n * 90; m.paso(m.g.position.x, -m.g.position.z, Math.PI / 2 - m.g.rotation.y, hora(), 0); });
    const L = A.distanceTo(B); if (!E.quieto) { s += dt * E.camina * d; if (s > L) { s = L; d = -1; } if (s < 0) { s = 0; d = 1; } p.g.position.lerpVectors(A, B, s / L); const v = B.clone().sub(A).multiplyScalar(d), o = Math.atan2(v.x, v.z); let e = o - p.g.rotation.y; e = Math.atan2(Math.sin(e), Math.cos(e)); p.g.rotation.y += e * Math.min(1, dt * 6); } p.anima(dt, E.quieto && !E.enSitio ? 0 : E.camina);
  } });
}
