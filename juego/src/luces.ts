import * as T from 'three';
import { U } from './material';
import { textura } from './geo';
import type { Veh } from './vehiculos';
/** Luces del trafico: destellos de faros y stops, charcos de luz en el piso, avisos de taxi y balizas de policia.
 *  Todo es emisivo: ninguna agrega luces reales, para no recompilar los materiales. */
const MAX = 420, V = new T.Vector3(), M = new T.Matrix4(), M2 = new T.Matrix4();
export class Luces {
  g = new T.Group(); p: T.Points; pos = new Float32Array(MAX * 3); dir = new Float32Array(MAX * 3); col = new Float32Array(MAX * 4); n = 0; piso: T.InstancedMesh; taxi: T.InstancedMesh; bal: T.InstancedMesh;
  constructor() {
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(this.pos, 3)); g.setAttribute('dir', new T.BufferAttribute(this.dir, 3)); g.setAttribute('col', new T.BufferAttribute(this.col, 4)); const alto = { value: 1080 };
    const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, premultipliedAlpha: true, uniforms: { uAlto: alto }, vertexShader: 'attribute vec3 dir;attribute vec4 col;varying vec3 vC;uniform float uAlto;void main(){vec4 w=modelViewMatrix*vec4(position,1.);vec3 d=normalize((viewMatrix*vec4(dir,0.)).xyz);float f=max(0.,dot(d,normalize(-w.xyz)));vC=col.rgb*pow(f,1.6);w.xyz*=1.-.25/length(w.xyz);gl_Position=projectionMatrix*w;gl_PointSize=min(150.,max(2.2,col.a*uAlto*projectionMatrix[1][1]*.5/-w.z))*step(.01,f);}', fragmentShader: 'varying vec3 vC;void main(){vec2 q=gl_PointCoord*2.-1.;float r=length(q);if(r>1.)discard;float a=exp(-r*r*18.)+.10*pow(1.-r,3.);gl_FragColor=vec4(vC*a,0.);}' });
    this.p = new T.Points(g, m); this.p.frustumCulled = false; this.p.renderOrder = 6; this.p.onBeforeRender = r => { alto.value = r.getDrawingBufferSize(new T.Vector2()).y; };
    const pl = new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), md = new T.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, blending: T.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -8, uniforms: { uNoche: U.uNoche }, vertexShader: 'varying vec2 v;void main(){v=uv*2.-1.;gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;uniform float uNoche;void main(){float x=v.x*.5+.5;float w=abs(v.y)/(.25+.75*x);if(w>1.)discard;float h=smoothstep(0.,.18,x)*pow(1.-x,1.5)*pow(1.-w*w,1.5);gl_FragColor=vec4(vec3(1.,.93,.80)*h*.55*uNoche,0.);}' });
    this.piso = new T.InstancedMesh(pl, md, 80); this.piso.frustumCulled = false; this.piso.renderOrder = 3;
    const tx = textura(256, 80, (c, w, h) => { c.fillStyle = '#fff6d0'; c.fillRect(0, 0, w, h); c.fillStyle = '#141414'; c.font = '800 62px Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('TAXI', w / 2, h / 2 + 4); });
    const mt = new T.MeshBasicMaterial({ map: tx }); mt.onBeforeCompile = s => { s.uniforms.uNo = U.uNoche; s.fragmentShader = 'uniform float uNo;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb*=.55+1.5*uNo;'); }; mt.customProgramCacheKey = () => 'taxi'; const bt = new T.BoxGeometry(.13, .15, .46); this.taxi = new T.InstancedMesh(bt, mt, 40); this.taxi.frustumCulled = false;
    // baliza: mitad roja y mitad azul que se turnan
    const mb = new T.ShaderMaterial({ uniforms: { uT: U.uT }, vertexShader: 'varying vec3 o;varying float si;varying vec3 n;void main(){o=position;si=instanceColor.r;n=normalize(mat3(viewMatrix)*mat3(instanceMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*instanceMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 o;varying float si;varying vec3 n;uniform float uT;void main(){float l=step(0.,o.z),f=fract(uT*1.9),b=step(.5,fract(uT*9.5)),q=l>.5?step(f,.5):step(.5,f);vec3 c=l>.5?vec3(.05,.16,1.):vec3(1.,.04,.03);if(abs(o.z)<.09)c=vec3(.5);float lu=.10+.18*max(0.,n.y);gl_FragColor=vec4(abs(o.z)<.09?c*lu:c*(lu+si*q*b*7.),1.);}' });
    this.bal = new T.InstancedMesh(new T.BoxGeometry(.26, .12, 1.16), mb, 14); this.bal.frustumCulled = false; this.bal.setColorAt(0, new T.Color(1, 1, 1)); this.g.add(this.p, this.piso, this.taxi, this.bal);
  }
  /** Un destello en ejes del vehiculo: posicion, sentido (+1 adelante) y color por intensidad. */
  foco(v: Veh, x: number, y: number, z: number, s: number, r: number, g: number, b: number, t: number) { if (this.n >= MAX) return; V.set(x, y, z).applyMatrix4(v.m); const i = this.n++; this.pos.set([V.x, V.y, V.z], i * 3); this.dir.set([Math.cos(v.r) * s, .02, -Math.sin(v.r) * s], i * 3); this.col.set([r, g, b, t], i * 4); }
  paso(l: Veh[], px: number, py: number) {
    const no = U.uNoche.value; this.n = 0; let np = 0, nt = 0, nb = 0; for (const v of l) {
      const t = v.t, d = Math.hypot(v.x - px, v.y - py); if (d > 420) continue; const mk = t.mk;
      if (t.k === 'TAXI' && nt < 40) { M.makeTranslation(-.02, t.techo + .065, 0).premultiply(v.m); this.taxi.setMatrixAt(nt++, M); } if (t.k === 'PATRULLA' && nb < 14) { M.makeTranslation(.12, t.techo + .05, 0).premultiply(v.m); this.bal.setMatrixAt(nb, M); this.bal.instanceColor.setX(nb++, +!!v.sirena); }
      if (v.sirena) { const f = (U.uT.value * 1.9) % 1, b = (U.uT.value * 9.5) % 1 > .5, a = f < .5; if (b) for (const s of [1, -1]) { a ? this.foco(v, .2, (t.techo ?? 1) + .1, .4, s, .3, .8, 6, 2.4) : this.foco(v, .2, (t.techo ?? 1) + .1, -.4, s, 6, .25, .2, 2.4); } }
      if (!v.vivo) continue; const h = t.foco?.[1] ?? .8, zf = t.moto ? 0 : t.an * .72, X0 = t.X0 + .02, X1 = t.X1 - .02, zs = t.moto ? [0] : [zf, -zf], hr = mk === 'BUS' ? 1.18 : t.moto ? .78 : h + .16, lej = d > 16;
      if (no > .05) { if (lej || !v.c) for (const z of zs) this.foco(v, X0, h, z, 1, 3.2 * no, 2.9 * no, 2.4 * no, t.moto ? .75 : .95); if (np < 80 && d < 260) { const L = t.moto ? 11 : 15; M.makeScale(L, 1, t.moto ? 3.6 : 5.4); M2.makeTranslation(t.X0 + L / 2 - .4, .045, 0).multiply(M).premultiply(v.m); this.piso.setMatrixAt(np++, M2); } }
      const fr = v.frena; if (fr || no > .05) for (const z of zs) { const k = fr * (1.1 + 1.6 * no) + no * .55; this.foco(v, X1, hr, z, -1, k, k * .03, k * .02, (t.moto ? .5 : .6) * (fr ? 1 : .7)); }
      if (v.giro && (U.uT.value * 1.5 + v.id * .37) % 1 < .5 && !t.moto) for (const [x, s] of [[X0, 1], [X1, -1]]) this.foco(v, x, h, -v.giro * t.an * .86, s, 2.4, 1.0, .05, .55);
    }
    const g = this.p.geometry; g.setDrawRange(0, this.n); for (const k of ['position', 'dir', 'col']) { const a = g.attributes[k] as T.BufferAttribute; a.clearUpdateRanges(); a.addUpdateRange(0, this.n * a.itemSize); a.needsUpdate = true; } this.p.visible = this.n > 0; for (const [m, n] of [[this.piso, np], [this.taxi, nt], [this.bal, nb]] as [T.InstancedMesh, number][]) { m.count = n; m.visible = n > 0; m.instanceMatrix.needsUpdate = true; } this.bal.instanceColor.needsUpdate = true;
  }
}
