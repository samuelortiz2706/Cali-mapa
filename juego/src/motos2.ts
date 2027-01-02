import * as T from 'three';
import { U } from './material';
import { M4, cuerpo, espejo, liso, sombraContacto, textura, triangulos, tubo, type P3 } from './geo';
import { add, direccion, MA, type Moto } from './moto';
import { matCalco, pieza } from './calcados';
import { hacerPlaca, placaNueva } from './placas';
/** Crypton FI y Pulsar 135, sobre modelos CC BY 4.0. */
const luz = (e = .5) => liso('#eef3f8', .08, .1, { emissive: 0xf2f7ff, emissiveIntensity: e });
function fin(G: T.Group, H: T.Group, gira: (a: number) => void, rd: T.Group, rt: T.Group, r: [number, number], txt: string, pl: [P3, number], fx: P3, faro: T.MeshStandardMaterial, stop: T.MeshStandardMaterial, tab: T.MeshStandardMaterial, pose: Moto['pose']): Moto {
  const p = hacerPlaca(txt, true); p.position.set(...pl[0]); p.rotation.set(0, -Math.PI / 2, 0); p.rotateX(pl[1]); G.add(p); G.add(sombraContacto(.72, .10, .30)); rd.name = 'rd'; rt.name = 'rt';
  return { g: G, ruedas: [rd, rt], dir: H, foco: fx, tri: triangulos(G), placa: txt, gira, rueda(d) { rd.rotation.z -= d / r[0]; rt.rotation.z -= d / r[1]; }, paso(_x, _y, _r, _h, _v, l = 0, fr = 0) { const n = U.uNoche.value; faro.emissiveIntensity = .3 + l * 4; stop.emissiveIntensity = .15 + l * 1.4 + fr * 4; tab.emissiveIntensity = .5 + n * .5; }, pose };
}
const tablero = (H: T.Object3D, M: T.Matrix4, w: number, h: number, dib: (g: CanvasRenderingContext2D) => void) => { const t = textura(256, 160, (g, a, b) => { g.fillStyle = '#080b10'; g.fillRect(0, 0, a, b); dib(g); }), q = new T.Mesh(new T.PlaneGeometry(w, h), liso('#ffffff', .12, 0, { map: t, emissiveMap: t, emissive: 0xffffff, emissiveIntensity: .5 })); q.applyMatrix4(M.clone().multiply(M4(0, 0, 0, -Math.PI / 2, 0, -Math.PI / 2))); H.add(q); return q.material as T.MeshStandardMaterial; };

/** Yamaha Crypton FI: semiautomatica de aro 17. Malla de una 125 de la misma clase (Super Cub de harish58, CC BY 4.0) con sillin largo, colores y luces de Crypton. */
export function hacerCrypton(color = '#c0141b', txt = placaNueva(true)): Moto {
  const G = new T.Group(), m = MA(), { b: H, gira } = direccion(G, [.30, .90, 0], .42), luzM = { value: 0 }, freno = { value: 0 }, mat = matCalco(luzM, freno, { doble: true, pintura: color }), pon = (p: string, a: T.Object3D) => { const q = new T.Mesh(pieza('CUB', p), mat); q.castShadow = q.receiveShadow = true; a.add(q); return q; };
  pon('dir', H); pon('fijo', G); const rd = new T.Group(), rt = new T.Group(); pon('rd', rd); pon('rt', rt); rd.position.set(.615, .275, 0); rt.position.set(-.615, .278, 0); H.add(rd); G.add(rt);
  add(G, [[cuerpo([[-.015, .615, .680, .050, .5, 2.6], [-.06, .600, .712, .086, .55, 2.8], [-.18, .610, .738, .112, .6, 3.2], [-.36, .615, .742, .122, .6, 3.2], [-.46, .618, .768, .118, .6, 3.2], [-.62, .630, .790, .104, .6, 3], [-.74, .660, .785, .068, .6, 2.6]], 26, 24)]], m.asi); add(G, espejo([[tubo([[-.72, .742, .066], [-.56, .720, .108], [-.36, .698, .124], [-.15, .690, .113]], .002, 16, 5)]]), m.pla, false);
  add(G, [[tubo([[-.42, .665, .114], [-.60, .705, .124], [-.78, .770, .100], [-.84, .785, 0], [-.78, .770, -.100], [-.60, .705, -.124], [-.42, .665, -.114]], .0115, 28, 8)]], m.neg);
  const tab = tablero(H, M4(.235, .975, 0, 0, 0, .35), .13, .06, g => { g.strokeStyle = '#dfe6ec'; g.lineWidth = 5; g.beginPath(); g.arc(128, 128, 92, Math.PI * 1.03, Math.PI * 1.97); g.stroke(); for (let i = 0; i <= 12; i++) { const a = Math.PI * (1.03 + .94 * i / 12); g.beginPath(); g.moveTo(128 + Math.cos(a) * 90, 128 + Math.sin(a) * 90); g.lineTo(128 + Math.cos(a) * 74, 128 + Math.sin(a) * 74); g.stroke(); } g.strokeStyle = '#ff4326'; g.beginPath(); g.moveTo(128, 128); g.lineTo(62, 106); g.stroke(); });
  const o = fin(G, H, gira, rd, rt, [.275, .278], txt, [[-.985, .455, 0], -.28], [.47, .86, 0], luz(), m.roj, tab, { cadera: [-.27, .79, 0], puno: [.205, .935, .27], pie: [.10, .19, .19], tronco: .06 }), paso = o.paso; o.paso = (x, y, r, h, v, l = 0, f = 0) => { paso(x, y, r, h, v, l, f); luzM.value = l; freno.value = f; }; return o;
}
/** Bajaj Pulsar 135 LS: malla de EmanuelRestrepoVelez (CC BY 4.0) con las calcomanias en la propia malla. */
export function hacerPulsar(color = '#8a1115', txt = placaNueva(true)): Moto {
  const G = new T.Group(), { b: H, gira } = direccion(G, [.36, .90, 0], .44), luzM = { value: 0 }, freno = { value: 0 }, mat = matCalco(luzM, freno, { doble: true, pintura: color }), pon = (p: string, a: T.Object3D) => { const q = new T.Mesh(pieza('PULSAR', p), mat); q.castShadow = q.receiveShadow = true; a.add(q); return q; };
  pon('dir', H); pon('fijo', G); const rd = new T.Group(), rt = new T.Group(); pon('rd', rd); pon('rt', rt); rd.position.set(.672, .308, 0); rt.position.set(-.640, .308, 0); H.add(rd); G.add(rt);
  const nada = new T.MeshStandardMaterial(), o = fin(G, H, gira, rd, rt, [.308, .308], txt, [[-.945, .70, 0], -.20], [.72, .86, 0], nada, nada, nada, { cadera: [-.25, .82, 0], puno: [.315, 1.02, .31], pie: [.0, .30, .19], tronco: .10 }), paso = o.paso; o.paso = (x, y, r, h, v, l = 0, f = 0) => { paso(x, y, r, h, v, l, f); luzM.value = l; freno.value = f; }; return o;
}
