import * as T from 'three';
import { encadena, U } from './material';
import { D, azar } from './mundo';
import X from './datos/extras.json';
/** Cesped con volumen alrededor de la camara en todo el mapa: solo nace donde los datos marcan zona verde. */
const LT = D.t, S = 500, RES = S / LT, L = 12.5, N = 2300, SUAVE = ['pasto', 'bosque', 'cancha'];
export class Hierba {
  g = new T.Group(); radio = 48; mas = new Map<string, Uint8Array>(); cel = new Map<string, { w: T.InstancedMesh; x: number; y: number; n: number }>(); libres: T.InstancedMesh[] = []; ge: T.BufferGeometry; m: T.MeshStandardMaterial; c2: CanvasRenderingContext2D; uR = { value: 48 };
  constructor() {
    const cv = document.createElement('canvas'); cv.width = cv.height = S; this.c2 = cv.getContext('2d', { willReadFrequently: true });
    const P: number[] = [], NO: number[] = [], H: number[] = []; for (let i = 0; i < 9; i++) { const a = i * 2.4, q = .05 + .11 * azar(i + 3), bx = Math.cos(a) * q, bz = Math.sin(a) * q, h = .05 + .09 * azar(i * 2.7), l = .06 * azar(i * 5.1), w = .0055, c = Math.cos(a + 1.2) * w, z = Math.sin(a + 1.2) * w; P.push(bx - c, 0, bz - z, bx + c, 0, bz + z, bx + Math.cos(a) * l, h, bz + Math.sin(a) * l); NO.push(0, 1, 0, 0, 1, 0, 0, 1, 0); H.push(0, 0, h * 6); }
    const ge = this.ge = new T.BufferGeometry(); ge.setAttribute('position', new T.Float32BufferAttribute(P, 3)); ge.setAttribute('normal', new T.Float32BufferAttribute(NO, 3)); ge.setAttribute('hh', new T.Float32BufferAttribute(H, 1));
    const m = this.m = new T.MeshStandardMaterial({ color: 0xffffff, side: T.DoubleSide, roughness: .75 }); encadena(m, s => { s.uniforms.uT = U.uT; s.uniforms.uR = this.uR; s.vertexShader = 'uniform float uT,uR;attribute float hh;varying float vH;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvec3 bs=(instanceMatrix*vec4(0,0,0,1)).xyz;vH=hh;transformed.xz+=hh*.05*vec2(sin(uT*2.3+bs.x*.8+bs.z*.5),cos(uT*1.7+bs.x*.6));float leG=distance(bs,cameraPosition);transformed*=vec3(1.+smoothstep(12.,uR,leG)*.8)*(1.-smoothstep(uR*.72,uR*.98,leG));'); s.fragmentShader = 'varying float vH;\n' + s.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=.7+.7*vH;'); }, 'cesped');
  }
  /** 0 nada, 1 pasto, 2 separador, 3 bosque, 4 cancha */
  mascara(k: string) {
    let a = this.mas.get(k); if (a) return a; const c = D.ch[k]; a = new Uint8Array(S * S); this.mas.set(k, a); if (this.mas.size > 24) this.mas.delete(this.mas.keys().next().value); if (!c) return a;
    const g = this.c2, [ci, cj] = k.split(',').map(Number), x0 = ci * LT, y0 = cj * LT; g.fillStyle = '#ffffff'; g.fillRect(0, 0, S, S); g.lineJoin = 'round';
    const pol = (r: number[][], col: string, bor = true) => { g.fillStyle = g.strokeStyle = col; g.lineWidth = .3 * RES; g.beginPath(); for (const q of r) for (let i = 0; i < q.length; i += 2) g[i ? 'lineTo' : 'moveTo']((q[i] / 100 - x0) * RES, (q[i + 1] / 100 - y0) * RES); g.fill('evenodd'); if (bor) g.stroke(); }, l = (n: string, col = '#000', bor = true) => { for (const r of c.s[n] ?? []) pol(r, col, bor); };
    l('patio'); for (const [t, q] of c.a) for (const r of q) pol(r, t === 'separador' || t === 'pasto' ? '#ffffff' : t === 'bosque' ? '#ffff00' : t === 'cancha' ? '#ff00ff' : '#000', !SUAVE.includes(t)); for (const n of ['agua', 'tierra', 'sendero', 'concreto', 'asfalto', 'anden']) l(n); l('separador', '#ff0000', false);
    for (const [t, r] of X.can as any) if (!/soccer|^$/.test(t)) pol(r, '#000'); for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (const e of D.ch[`${ci + i},${cj + j}`]?.e ?? []) pol(D.ed[e][0], '#000');
    for (const v of D.ele) { g.lineWidth = (v.a + .5) * RES; g.strokeStyle = '#000'; g.beginPath(); for (let i = 0; i < v.p.length; i += 2) g[i ? 'lineTo' : 'moveTo']((v.p[i] - x0) * RES, (v.p[i + 1] - y0) * RES); g.stroke(); }
    const d = g.getImageData(0, 0, S, S).data; for (let i = 0; i < S * S; i++) { const r = d[i * 4], v = d[i * 4 + 1], b = d[i * 4 + 2]; a[i] = r < 250 ? 0 : v > 250 ? (b > 250 ? 1 : b < 5 ? 3 : 0) : v < 5 ? (b > 250 ? 4 : b < 5 ? 2 : 0) : 0; } return a;
  }
  llena(i: number, j: number) {
    const x0 = i * L, y0 = j * L, k = `${Math.floor(x0 / LT)},${Math.floor(y0 / LT)}`, a = this.mascara(k), ox = Math.floor(x0 / LT) * LT, oy = Math.floor(y0 / LT) * LT, w = this.libres.pop() ?? new T.InstancedMesh(this.ge, this.m, N); if (!w.instanceColor) { w.instanceColor = new T.InstancedBufferAttribute(new Float32Array(N * 3), 3); w.receiveShadow = true; w.boundingSphere = new T.Sphere(); }
    const M = w.instanceMatrix.array as Float32Array, C = w.instanceColor.array as Float32Array; let n = 0, s = ((i * 73856093) ^ (j * 19349663)) >>> 0; const r = () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
    for (let q = 0; q < N; q++) { const x = x0 + r() * L, y = y0 + r() * L, an = r() * 6.28, e0 = r(), h0 = r(), t = r(), z = a[Math.floor((y - oy) * RES) * S + Math.floor((x - ox) * RES)]; if (!z) continue; const e = .7 + e0 * .8, h = e * (.7 + h0 * .7) * (z === 3 ? 2 : z === 4 ? .45 : 1), c = Math.cos(an) * e, d = Math.sin(an) * e, o = n * 16; M[o] = c; M[o + 1] = 0; M[o + 2] = -d; M[o + 3] = 0; M[o + 4] = 0; M[o + 5] = h; M[o + 6] = 0; M[o + 7] = 0; M[o + 8] = d; M[o + 9] = 0; M[o + 10] = c; M[o + 11] = 0; M[o + 12] = x; M[o + 13] = z === 2 ? .19 : 0; M[o + 14] = -y; M[o + 15] = 1; C[n * 3] = .17 + t * .11; C[n * 3 + 1] = .21 + t * .07; C[n * 3 + 2] = .055 + t * .03; n++; }
    w.count = n; w.visible = n > 0; w.boundingSphere.set(new T.Vector3(x0 + L / 2, .1, -y0 - L / 2), L * .75); w.instanceMatrix.needsUpdate = w.instanceColor.needsUpdate = true; if (n) this.g.add(w); this.cel.set(i + ',' + j, { w, x: x0 + L / 2, y: y0 + L / 2, n });
  }
  paso(cam: T.Vector3, max = 2) {
    const R = this.radio; this.uR.value = R; if (!R || cam.y > R) { this.g.visible = false; return 0; } this.g.visible = true; const x = cam.x, y = -cam.z;
    for (const [k, c] of this.cel) { const d = Math.hypot(c.x - x, c.y - y); if (d > R + L * 1.8) { this.g.remove(c.w); this.libres.push(c.w); this.cel.delete(k); } else c.w.count = d < 22 ? c.n : Math.ceil(c.n * Math.max(.3, 1 - (d - 22) / R * .9)); }
    const f: [number, number, number][] = [], q = Math.ceil(R / L), i0 = Math.floor(x / L), j0 = Math.floor(y / L); for (let i = i0 - q; i <= i0 + q; i++) for (let j = j0 - q; j <= j0 + q; j++) { const d = Math.hypot((i + .5) * L - x, (j + .5) * L - y); if (d < R + L * .6 && !this.cel.has(i + ',' + j)) f.push([d, i, j]); } f.sort((a, b) => a[0] - b[0]); for (const [, i, j] of f.slice(0, max)) this.llena(i, j); return Math.max(0, f.length - max);
  }
}
