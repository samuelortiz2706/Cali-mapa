import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { encadena } from './material';
export type P3 = [number, number, number];
export type Pieza = [T.BufferGeometry, T.Matrix4?];
export const M4 = (x: number, y: number, z: number, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz)), new T.Vector3(sx, sy, sz));
/** Superelipsoide: caja de bordes blandos. */
export function blanda(a: number, b: number, c: number, e = .32, n = 7) {
  const g = new T.SphereGeometry(1, n * 2, n), p = g.attributes.position, f = (v: number) => Math.sign(v) * Math.abs(v) ** e, v = new T.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const k = Math.hypot(v.x, v.z) || 1; p.setXYZ(i, f(v.x / k) * f(k) * a / 2, f(v.y) * b / 2, f(v.z / k) * f(k) * c / 2); }
  g.computeVertexNormals(); return g;
}
export function junta(l: Pieza[]) {
  return mergeGeometries(l.map(([g, m]) => { const q = g.index ? g.toNonIndexed() : g.clone(); if (m) { q.applyMatrix4(m); if (m.determinant() < 0) { const p = q.attributes; for (const k of ['position', 'normal', 'uv']) { const a = p[k] as T.BufferAttribute; if (!a) continue; const s = a.itemSize, r = a.array as Float32Array; for (let i = 0; i < a.count; i += 3) for (let j = 0; j < s; j++) { const t = r[(i + 1) * s + j]; r[(i + 1) * s + j] = r[(i + 2) * s + j]; r[(i + 2) * s + j] = t; } } } } for (const k of Object.keys(q.attributes)) if (!['position', 'normal', 'uv'].includes(k)) q.deleteAttribute(k); return q; }));
}
export const tubo = (p: P3[], r: number, seg = 16, lad = 8): T.BufferGeometry => new T.TubeGeometry(p.length === 2 ? new T.LineCurve3(new T.Vector3(...p[0]), new T.Vector3(...p[1])) as T.Curve<T.Vector3> : new T.CatmullRomCurve3(p.map(q => new T.Vector3(...q)), false, 'centripetal'), p.length === 2 ? 1 : seg, r, lad);
/** Cilindro entre dos puntos, con tapas. */
export function barra(a: P3, b: P3, r: number, r2 = r, lad = 12): Pieza { const A = new T.Vector3(...a), B = new T.Vector3(...b), d = B.clone().sub(A), l = d.length(); return [new T.CylinderGeometry(r2, r, l, lad), new T.Matrix4().compose(A.add(B).multiplyScalar(.5), new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()), new T.Vector3(1, 1, 1))]; }
const cr = (a: number, b: number, c: number, d: number, t: number) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
const curva = (r: number[][], u: number) => { const i = Math.min(r.length - 2, Math.floor(u)), t = u - i, q = (k: number) => r[Math.max(0, Math.min(r.length - 1, k))]; return r[0].map((_, k) => cr(q(i - 1)[k], q(i)[k], q(i + 1)[k], q(i + 2)[k], t)); };
/** Cuerpo por estaciones [x, y abajo, y arriba, medio ancho, altura 0..1 del ancho maximo, exponente (2 = elipse)]. Va cerrado en las puntas. */
export function cuerpo(est: number[][], nx = 24, ns = 24) {
  const e6 = est.map(q => [q[0], q[1], q[2], q[3], q[4] ?? .5, q[5] ?? 2.6]), p: number[] = [], I: number[] = [], pw = (v: number, e: number) => Math.sign(v) * Math.abs(v) ** (2 / e);
  for (let i = 0; i <= nx; i++) { const [x, a, b, w, m, e] = curva(e6, i / nx * (e6.length - 1)), y0 = a + (b - a) * m; for (let j = 0; j < ns; j++) { const g = j / ns * Math.PI * 2, s = pw(Math.sin(g), e); p.push(x, y0 + (s > 0 ? (b - y0) * s : (y0 - a) * s), Math.max(.001, w) * pw(Math.cos(g), e)); } }
  const sube = est[est.length - 1][0] > est[0][0], tr = (a: number, b: number, c: number) => sube ? I.push(a, c, b) : I.push(a, b, c);
  for (let i = 0; i < nx; i++) for (let j = 0; j < ns; j++) { const k = (j + 1) % ns, a = i * ns + j, b = i * ns + k; tr(a, b, a + ns); tr(b, b + ns, a + ns); }
  for (const i of [0, nx]) { const c = p.length / 3, q = [0, 0, 0]; for (let j = 0; j < ns; j++) for (let k = 0; k < 3; k++) q[k] += p[(i * ns + j) * 3 + k] / ns; p.push(...q); for (let j = 0; j < ns; j++) { const a = i * ns + j, b = i * ns + (j + 1) % ns; i ? tr(a, b, c) : tr(b, a, c); } }
  return indexada(p, I);
}
function indexada(p: number[], I: number[]) { const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(p.length / 3 * 2), 2)); g.setIndex(I); g.computeVertexNormals(); return g; }
/** Lamina suave con espesor que pasa por una rejilla de puntos de control. */
export function lamina(R: P3[][], nu = 14, nv = 12, esp = .006) {
  const p: number[] = [], I: number[] = [], W = nv + 1; for (let i = 0; i <= nu; i++) { const u = i / nu * (R.length - 1); for (let j = 0; j <= nv; j++) { const v = j / nv * (R[0].length - 1); p.push(...curva(R.map(f => curva(f, v)), u)); } }
  for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * W + j; I.push(a, a + W, a + 1, a + 1, a + W, a + W + 1); }
  const g = indexada(p, I), n = g.attributes.normal, c = p.length / 3, P2 = [...p], I2 = [...I]; for (let i = 0; i < c; i++) P2.push(p[i * 3] - n.getX(i) * esp, p[i * 3 + 1] - n.getY(i) * esp, p[i * 3 + 2] - n.getZ(i) * esp); for (let i = 0; i < I.length; i += 3) I2.push(I[i] + c, I[i + 2] + c, I[i + 1] + c);
  const bo: number[] = []; for (let j = 0; j < nv; j++) bo.push(j); for (let i = 0; i < nu; i++) bo.push(i * W + nv); for (let j = nv; j > 0; j--) bo.push(nu * W + j); for (let i = nu; i > 0; i--) bo.push(i * W); bo.forEach((a, k) => { const b = bo[(k + 1) % bo.length]; I2.push(a, b, a + c, b, b + c, a + c); });
  return indexada(P2, I2);
}
/** Placa plana recortada en el perfil (x,y), centrada en z, con bordes redondeados. suave = curva por los puntos. */
export function perfilado(pts: [number, number][], ancho: number, bisel = .006, suave = true, seg = 2) {
  const s = new T.Shape(); if (suave) s.setFromPoints(new T.CatmullRomCurve3(pts.map(q => new T.Vector3(q[0], q[1], 0)), true, 'centripetal').getPoints(pts.length * 3).slice(0, -1).map(q => new T.Vector2(q.x, q.y))); else s.setFromPoints(pts.map(q => new T.Vector2(...q)));
  const d = Math.max(.0005, ancho - bisel * 2), g = new T.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: bisel, bevelOffset: -bisel, bevelThickness: bisel, bevelSegments: seg, steps: 1 }); g.translate(0, 0, -d / 2); return g;
}
export const espejo = (l: Pieza[]): Pieza[] => [...l, ...l.map(([g, m]) => [g, new T.Matrix4().makeScale(1, 1, -1).multiply(m ?? new T.Matrix4())] as Pieza)];
export const torno = (p: [number, number][], n = 28) => new T.LatheGeometry(p.map(q => new T.Vector2(...q)), n).rotateX(Math.PI / 2);
export const liso = (color: string, r = .6, m = 0, o: T.MeshStandardMaterialParameters = {}) => encadena(new T.MeshStandardMaterial({ color, roughness: r, metalness: m, ...o }), () => { }, 'liso' + (o.map ? 'M' : '') + (o.emissiveMap ? 'E' : '')) as T.MeshStandardMaterial;
export const pintura = (color: string, r = .38, brillo = 1, m = .3) => encadena(new T.MeshPhysicalMaterial({ color, metalness: m, roughness: r, clearcoat: brillo, clearcoatRoughness: .04 }), () => { }, 'pint') as T.MeshPhysicalMaterial;
/** Pintura con calcomania proyectada de lado: el lienzo cubre la caja [x0,y0,x1,y1] y se lee bien por ambos costados. */
export function calco(mat: T.MeshPhysicalMaterial, dib: (g: CanvasRenderingContext2D, w: number, X: (x: number) => number, Y: (y: number) => number, k: number) => void, caja: number[], corte = .3) {
  const w = 1024, h = Math.round(w * (caja[3] - caja[1]) / (caja[2] - caja[0])), k = w / (caja[2] - caja[0]), Y = (y: number) => (caja[3] - y) * k, t = [textura(w, h, g => dib(g, w, x => (x - caja[0]) * k, Y, k)), textura(w, h, g => dib(g, w, x => (caja[2] - x) * k, Y, k))]; const m = mat.clone();
  return encadena(m, s => { s.uniforms.tC = { value: t[0] }; s.uniforms.tC2 = { value: t[1] }; s.vertexShader = 'varying vec3 vO;varying vec3 vNo;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;vNo=normal;'); s.fragmentShader = 'varying vec3 vO;varying vec3 vNo;uniform sampler2D tC,tC2;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  {vec2 u=(vO.xy-vec2(${caja[0].toFixed(4)},${caja[1].toFixed(4)}))/vec2(${(caja[2] - caja[0]).toFixed(4)},${(caja[3] - caja[1]).toFixed(4)});vec4 a=texture2D(tC,u),b=texture2D(tC2,vec2(1.-u.x,u.y));if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.&&abs(vNo.z)>${corte.toFixed(2)}){vec4 c=vO.z>0.?a:b;diffuseColor.rgb=mix(diffuseColor.rgb,c.rgb,c.a);}}`); }, 'calco' + corte + caja.join()) as T.MeshPhysicalMaterial;
}
export function textura(w: number, h: number, f: (g: CanvasRenderingContext2D, w: number, h: number) => void) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d')!, w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; }
export const triangulos = (G: T.Object3D) => { let n = 0; G.traverse(o => { const g = (o as T.Mesh).geometry; if (g) n += (g.index?.count ?? g.attributes.position.count) / 3; }); return n; };
export function sombraContacto(a: number, b: number, ra = .52) { const m = new T.Mesh(new T.PlaneGeometry((a + ra) * 2, (b + ra) * 2).rotateX(-Math.PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, vertexShader: 'varying vec2 v;void main(){v=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;void main(){vec2 q=abs(v)-vec2(${a.toFixed(3)},${b.toFixed(3)});float d=length(max(q,0.))+min(max(q.x,q.y),0.);gl_FragColor=vec4(0.,0.,0.,.82*smoothstep(${ra.toFixed(3)},${(-ra / 2).toFixed(3)},d));}` })); m.position.y = .012; m.renderOrder = 2; m.name = 'sombra'; return m; }
