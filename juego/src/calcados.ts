import * as T from 'three';
import { MeshoptDecoder } from 'meshoptimizer/decoder';
import UV from './datos/vehiculos.bin?inline';
import JV from './datos/vehiculos.json';
import { encadena, U } from './material';
import { sombraContacto, type P3 } from './geo';
import { hacerPlaca } from './placas';
/** Vehiculos hechos a partir de modelos CC BY 4.0 (autores en CREDITOS.md), preparados por tools/19_vehiculos.mjs. +x adelante, y=0 el piso, x=0 entre ejes. */
interface Info { ejes: [number, number]; ru: number; via: number; placas: [P3, P3]; techo: number; foco: P3; X0: number; X1: number; an: number; /** puesto de quien maneja: x, y y separacion */ int: P3; }
export const CALCO: Record<string, Info> = {
  SWIFT: { ejes: [1.227, -1.227], ru: .303, via: .765, placas: [[2.022, .455, 0], [-1.796, .47, 0]], techo: 1.47, foco: [1.95, .73, 0], X0: 2.02, X1: -1.82, an: .87, int: [.04, .04, .97] },
  PRADO: { ejes: [1.434, -1.434], ru: .3825, via: .85, placas: [[2.366, .705, 0], [-2.392, 1.005, 0]], techo: 1.79, foco: [2.25, .95, 0], X0: 2.36, X1: -2.45, an: .94, int: [.20, .30, 1.10] },
  LOGAN: { ejes: [1.308, -1.308], ru: .310, via: .765, placas: [[2.108, .46, 0], [-2.125, .455, 0]], techo: 1.53, foco: [1.95, .70, 0], X0: 2.12, X1: -2.13, an: .87, int: [-.02, .03, 1.0] },
  AVEO: { ejes: [1.255, -1.255], ru: .292, via: .765, placas: [[2.162, .44, 0], [-2.055, .775, 0]], techo: 1.50, foco: [1.95, .74, 0], X0: 2.16, X1: -2.15, an: .86, int: [-.06, .0, .98] },
  DUSTER: { ejes: [1.3375, -1.3375], ru: .341, via: .775, placas: [[2.158, .63, 0], [-2.108, .80, 0]], techo: 1.66, foco: [1.97, .83, 0], X0: 2.16, X1: -2.15, an: .91, int: [.10, .18, 1.04] },
  TUCSON: { ejes: [1.320, -1.320], ru: .354, via: .765, placas: [[2.292, .46, 0], [-2.194, .775, 0]], techo: 1.62, foco: [1.95, .88, 0], X0: 2.29, X1: -2.19, an: .925, int: [.06, .19, 1.20] },
  CX5: { ejes: [1.345, -1.345], ru: .364, via: .785, placas: [[2.298, .55, 0], [-2.195, .80, 0]], techo: 1.64, foco: [2.0, .83, 0], X0: 2.30, X1: -2.26, an: .92, int: [.08, .18, 1.08] },
  SPORTAGE: { ejes: [1.335, -1.335], ru: .340, via: .775, placas: [[2.236, .47, 0], [-2.165, .665, 0]], techo: 1.60, foco: [1.9, .86, 0], X0: 2.24, X1: -2.18, an: .92, int: [.08, .17, 1.05] },
};
let bin: Uint8Array; const cache = new Map<string, T.BufferGeometry>();
export const listos = async () => { await MeshoptDecoder.ready; bin ??= Uint8Array.from(atob((UV as string).split(',')[1]), c => c.charCodeAt(0)); };
/** Partes que trae un modelo: el CX-5 no tiene interior ni vidrio transparente. */
const tiene = (mod: string, parte: string) => JV.some(p => p.mod === mod && p.parte === parte);
/** Una parte de un modelo. sup = clase, rugosidad (opacidad en los vidrios), metal; col = color propio. */
export function pieza(mod: string, parte: string) {
  const k = mod + parte; let g = cache.get(k); if (g) return g; const q = JV.find(p => p.mod === mod && p.parte === parte)!, v = new Uint8Array(q.nv * 16), ib = new Uint8Array(q.ni * 4); MeshoptDecoder.decodeVertexBuffer(v, q.nv, 16, bin.subarray(q.v[0], q.v[0] + q.v[1])); MeshoptDecoder.decodeIndexBuffer(ib, q.ni, 4, bin.subarray(q.i[0], q.i[0] + q.i[1]));
  const D = new DataView(v.buffer), n = q.nv, p = new Float32Array(n * 3), nn = new Int8Array(n * 4), s = new Uint8Array(n * 4), c = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { const b = i * 16; for (let r = 0; r < 3; r++) { p[i * 3 + r] = D.getInt16(b + r * 2, true) / 1e4; nn[i * 4 + r] = D.getInt8(b + 8 + r); c[i * 4 + r] = v[b + 12 + r]; } s[i * 4] = v[b + 6]; s[i * 4 + 1] = v[b + 7]; s[i * 4 + 2] = v[b + 11]; }
  g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('normal', new T.BufferAttribute(nn, 4, true)); g.setAttribute('sup', new T.BufferAttribute(s, 4)); g.setAttribute('col', new T.BufferAttribute(c, 4, true)); g.setIndex(new T.BufferAttribute(new Uint32Array(ib.buffer), 1)); cache.set(k, g); return g;
}
const VS = 'attribute vec4 sup;attribute vec4 col;flat varying vec4 vSu;varying vec3 vCo;varying vec3 vO;\n', SU = '#include <begin_vertex>\nvSu=sup;vCo=col.rgb*col.rgb*(col.rgb*.2+.8);vO=position;';
/** Verde de la patrulla: techo y franja a lo largo de las puertas. */
const VERDE = 'if(vSu.x<1.5&&vSu.x>.5&&(vO.y>1.60||(vO.y>.86&&vO.y<1.02&&abs(vO.z)>.7)))pi=vec3(.004,.145,.045);';
export type Luz = { value: number };
/** Pintura, plasticos, cromados y luces en una sola malla. tono: el color de la pintura viene por instancia. */
export function matCalco(luz: Luz, freno: Luz, o: { tono?: boolean; verde?: boolean; doble?: boolean; pintura?: string } = {}) {
  const m = new T.MeshPhysicalMaterial({ color: o.pintura ?? '#ffffff', roughness: .3, metalness: 0, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 1.7, side: o.tono || o.doble ? T.DoubleSide : T.FrontSide });
  return encadena(m, s => { s.uniforms.uLuz = luz; s.uniforms.uFreno = freno; s.uniforms.uMojado = U.uMojado; s.vertexShader = VS + (o.tono ? 'attribute vec3 tono;varying vec3 vTo;\n' : '') + s.vertexShader.replace('#include <begin_vertex>', SU + (o.tono ? 'vTo=tono;' : ''));
    s.fragmentShader = 'flat varying vec4 vSu;varying vec3 vCo;varying vec3 vO;uniform float uLuz,uFreno,uMojado;' + (o.tono ? 'varying vec3 vTo;' : '') + '\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  vec3 pi=${o.tono ? 'vTo' : 'diffuseColor.rgb'};${o.verde ? VERDE : ''}bool esP=vSu.x>.5&&vSu.x<1.5;diffuseColor.rgb=esP?pi:vCo;float pol=esP?smoothstep(.62,.22,vO.y)*.09*(1.-uMojado):0.;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.22,.18,.13),pol);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=max(.04,vSu.y/255.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=esP?.42:vSu.z/255.;')
      .replace('#include <emissivemap_fragment>', 'if(vSu.x>2.5&&vSu.x<3.5)totalEmissiveRadiance+=vec3(1.,.95,.86)*(.10+7.*uLuz);else if(vSu.x>3.5&&vSu.x<4.5)totalEmissiveRadiance+=vec3(1.,.02,.012)*(.02+uLuz*1.1+uFreno*3.2);')
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat=esP?1.-pol*6.:(vSu.x>2.5?1.:0.);'); }, 'calco' + (o.tono ? 'T' : '') + (o.verde ? 'V' : '')) as T.MeshPhysicalMaterial;
}
let mv: T.Material; const matVidrio = () => mv ??= encadena(new T.MeshPhysicalMaterial({ roughness: .03, transparent: true, depthWrite: false, side: T.DoubleSide, envMapIntensity: 1.4 }), s => { s.vertexShader = VS + s.vertexShader.replace('#include <begin_vertex>', SU); s.fragmentShader = 'flat varying vec4 vSu;varying vec3 vCo;varying vec3 vO;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor=vec4(vCo,vSu.y/255.);'); }, 'calcoV');
export interface CarroCalco { g: T.Group; pin: T.MeshPhysicalMaterial; freno: Luz; luz: Luz; ruedas: T.Group[] }
/** Carro completo para verlo de cerca. */
export function hacerCalco(mod: string, o: { verde?: boolean } = {}, txt = 'AAA 000'): CarroCalco {
  const G = new T.Group(), q = CALCO[mod], luz = { value: 0 }, freno = { value: 0 }, pin = matCalco(luz, freno, o), pon = (p: string, m: T.Material, a: T.Object3D = G) => { const n = new T.Mesh(pieza(mod, p), m); n.receiveShadow = true; a.add(n); return n; };
  pon('cuerpo', pin); if (tiene(mod, 'interior')) pon('interior', pin).name = 'interior'; if (tiene(mod, 'vidrio')) pon('vidrio', matVidrio()).renderOrder = 5;
  const ruedas: T.Group[] = []; for (const e of q.ejes) for (const s of [1, -1]) { const g = new T.Group(), gi = new T.Group(); pon('rueda', pin, gi); g.add(gi); g.position.set(e, q.ru, s * q.via); if (s < 0) gi.rotation.y = Math.PI; g.name = 'rueda'; G.add(g); ruedas.push(g); }
  q.placas.forEach((p, i) => { const h = hacerPlaca(txt); h.position.set(...p); h.rotation.y = i ? -Math.PI / 2 : Math.PI / 2; G.add(h); });
  if (o.verde) rotulo(G, mod); G.add(sombraContacto((q.X0 - q.X1) / 2, q.an - .20)); return { g: G, pin, freno, luz, ruedas };
}
/** Letrero de la patrulla pegado a las puertas. */
function rotulo(G: T.Group, mod: string) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 170; const g = c.getContext('2d')!; g.fillStyle = '#ffffff'; g.font = '800 150px Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('POLICÍA', 512, 92, 1000); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8;
  const m = encadena(new T.MeshStandardMaterial({ map: t, transparent: true, depthWrite: false, roughness: .4, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), () => { }, 'lisoM'), ma = new T.Mesh(pieza(mod, 'cuerpo'), new T.MeshBasicMaterial()), ra = new T.Raycaster(), zEn = (x: number, y: number) => { ra.set(new T.Vector3(x, y, 2), new T.Vector3(0, 0, -1)); return ra.intersectObject(ma)[0]?.point.z ?? .9; };
  for (const s of [1, -1]) { const e = new T.PlaneGeometry(.95, .145, 24, 3), a = e.attributes.position; for (let i = 0; i < a.count; i++) { const x = -.02 + s * a.getX(i), y = .94 + a.getY(i); a.setXYZ(i, x, y, s * (zEn(x, y) + .007)); } e.computeVertexNormals(); const n = new T.Mesh(e, m); n.renderOrder = 3; n.receiveShadow = true; G.add(n); }
}
export const calcoLejos = (mod: string, n: number, verde = false) => ({ g: pieza(mod, 'lejos' + (n + 1)).clone(), m: matCalco({ value: 0 }, { value: 0 }, { tono: true, verde }) });
