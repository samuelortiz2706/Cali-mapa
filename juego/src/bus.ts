import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { encadena, U } from './material';
import { junta, liso, sombraContacto, textura, type Pieza } from './geo';
/** Bus azul de 12 m, diseno propio y sin logos. +x adelante, y=0 el piso, +z el costado derecho (puertas). */
export const BUS = { X0: 5.65, X1: -6.35, an: 1.27, al: 3.15, ejes: [2.95, -2.95] as [number, number], ru: .48 };
/** Azules del bus: el primero es de la troncal T31 (letrero con la ruta real), el segundo no lleva ruta. */
export const AZUL = ['#0f4fb4', '#1a66c9'];
const LARGO = BUS.X0 - BUS.X1, CX = (BUS.X0 + BUS.X1) / 2;
const letrero = () => textura(1024, 256, (g, w, h) => { g.fillStyle = '#050505'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffb21a'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '700 92px "Segoe UI",Arial'; g.fillText('T31  UNIVERSIDADES', w / 2, 66, w - 40); g.fillText('EN SERVICIO', w / 2, 194, w - 40); });
function conTipo(g: T.BufferGeometry, k: number) { const q = g.index ? g.toNonIndexed() : g; for (const n of Object.keys(q.attributes)) if (!['position', 'normal'].includes(n)) q.deleteAttribute(n); q.setAttribute('zo', new T.Float32BufferAttribute(new Float32Array(q.attributes.position.count).fill(k), 1)); return q; }
function une(l: T.BufferGeometry[]) { const n = l.reduce((a, g) => a + g.attributes.position.count, 0), r = new T.BufferGeometry(); for (const [k, s] of [['position', 3], ['normal', 3], ['zo', 1]] as [string, number][]) { const a = new Float32Array(n * s); let o = 0; for (const g of l) { a.set(g.attributes[k].array as Float32Array, o); o += g.attributes[k].array.length; } r.setAttribute(k, new T.BufferAttribute(a, s)); } return r; }
const caja = (seg: number) => { const g = new RoundedBoxGeometry(LARGO, BUS.al - .42, BUS.an * 2, seg, .17); g.translate(CX, .30 + (BUS.al - .42) / 2, 0); return conTipo(g, 0); };
function extras() { const l: T.BufferGeometry[] = []; const a = new RoundedBoxGeometry(2.6, .2, 1.7, 2, .06); a.translate(-1.2, BUS.al - .06, 0); l.push(conTipo(a, 3)); const b = new RoundedBoxGeometry(1.5, .16, 1.5, 2, .05); b.translate(-4.4, BUS.al - .07, 0); l.push(conTipo(b, 3)); for (const s of [1, -1]) { const e = new RoundedBoxGeometry(.16, .42, .22, 2, .05); e.translate(BUS.X0 + .18, 2.25, s * 1.42); l.push(conTipo(e, 1)); const c = new T.CylinderGeometry(.022, .022, .42, 6).rotateX(Math.PI / 2 - s * .5); c.translate(BUS.X0 + .06, 2.52, s * 1.27); l.push(conTipo(c, 1)); } return l; }
const llanta = (n: number) => { const p: [number, number][] = [[.29, -.13], [.44, -.14], [.48, -.10], [.48, .10], [.44, .14], [.29, .13]]; return new T.LatheGeometry(p.map(q => new T.Vector2(...q)), n).rotateX(Math.PI / 2); }, rin = (n: number) => new T.LatheGeometry([[0, .06], [.10, .07], [.12, .03], [.25, .02], [.29, .12]].map(q => new T.Vector2(...q)), n).rotateX(Math.PI / 2);
let mapa: T.Texture;
/** Pintura, ventanas, puertas y luces salen de la posicion: una sola malla y un solo dibujo. */
export function matBus(freno: { value: number }, luz: { value: number }) {
  mapa ??= letrero(); const m = new T.MeshPhysicalMaterial({ color: AZUL[1], roughness: .38, metalness: .15, clearcoat: .8, clearcoatRoughness: .06, side: T.DoubleSide });
  return encadena(m, s => { s.uniforms.uNo = U.uNoche; s.uniforms.uLz = luz; s.uniforms.uFr = freno; s.uniforms.uLe = { value: mapa }; s.vertexShader = 'attribute float zo;varying float vZo;varying vec3 vO,vNo;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvZo=zo;vO=position;vNo=normal;');
    s.fragmentShader = 'varying float vZo;varying vec3 vO,vNo;uniform float uNo,uLz,uFr;uniform sampler2D uLe;float gR,gM,gC;vec3 gE;float hh(vec2 p){return fract(sin(dot(p,vec2(12.99,78.23)))*43758.5);}float cj(vec2 p,vec2 b){vec2 d=abs(p)-b;return max(d.x,d.y);}\n' + s.fragmentShader.replace('#include <color_fragment>', /* glsl */`#include <color_fragment>
  gR=.38;gM=.15;gC=1.;gE=vec3(0);vec3 o=vO;float fw=length(vViewPosition)*.0007+.002;vec3 az=diffuseColor.rgb;float fila=step(.115,az.g);
  if(vZo>2.5){diffuseColor.rgb=vec3(.62,.65,.68);gR=.6;}
  else if(vZo>1.5){diffuseColor.rgb=vec3(.42);gR=.35;gM=.8;gC=0.;}
  else if(vZo>.5){diffuseColor.rgb=vec3(.012);gR=.85;gC=0.;}
  else{ bool la=abs(vNo.z)>.6,fr=vNo.x>.55,at=vNo.x<-.55;
    // franja clara baja y zocalo gris
    float on=.95+.22*sin((o.x+1.)*.55);diffuseColor.rgb=mix(az,vec3(.72,.86,.94),smoothstep(fw,-fw,abs(o.y-on)-.045)*float(la));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.07,.08,.09),smoothstep(fw,-fw,o.y-.52));
    float vid=0.,mar=0.;vec2 u=vec2(0);
    if(la){float x=o.x-(${BUS.X1.toFixed(2)})-.5;u=vec2(x/1.38,(o.y-1.42)/1.12);vec2 f=vec2((fract(u.x)-.5)*1.38,o.y-1.98);float d=cj(f,vec2(.635,.53))-.04;vid=smoothstep(fw,-fw,d)*step(0.,u.x)*step(u.x,8.);mar=smoothstep(fw,-fw,cj(vec2(o.x-(${(CX - .02).toFixed(2)}),o.y-1.98),vec2(5.55,.60)));
      if(o.z>0.){for(int k=0;k<3;k++){float c=k==0?4.75:k==1?.55:-4.35,w=k==0?.52:.62;vec2 q=vec2(o.x-c,o.y-1.50);float e=cj(q,vec2(w,1.10));if(e<.05){mar=1.;vid=smoothstep(fw,-fw,cj(vec2(abs(q.x)-w*.5,q.y),vec2(w*.5-.05,1.02)));u=vec2(q.x*.8+float(k)*3.,(q.y+1.02)/2.04);}if(abs(e-.05)<.012)mar=1.;}}}
    if(fr){vid=smoothstep(fw,-fw,cj(vec2(o.z,o.y-1.86),vec2(1.06,.62))-.05);mar=smoothstep(fw,-fw,cj(vec2(o.z,o.y-2.08),vec2(1.10,.92))-.06);u=vec2(o.z*.5,(o.y-1.3)/1.2);
      vec2 l=vec2((-o.z+.86)/1.72,(o.y-2.66)/.24);if(l.x>0.&&l.x<1.&&l.y>0.&&l.y<1.){vid=0.;gE+=texture2D(uLe,vec2(l.x,(1.-fila+l.y)*.5)).rgb*(1.1+uNo);}
      float fa=cj(vec2(abs(o.z)-.88,o.y-.78),vec2(.20,.085))-.03;float a=smoothstep(fw,-fw,fa);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.5,.53,.56),a);vec2 b=vec2(abs(abs(o.z)-.88)-.10,o.y-.78);gE+=a*vec3(1.,.95,.86)*(smoothstep(.085,.05,length(b))*9.*uLz+.15);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.02),smoothstep(fw,-fw,cj(vec2(o.z,o.y-.72),vec2(.52,.10))-.02));}
    if(at){vid=smoothstep(fw,-fw,cj(vec2(o.z,o.y-2.22),vec2(.92,.40))-.05);mar=vid;u=vec2(o.z*.5,(o.y-1.8)/.9);float st=cj(vec2(abs(o.z)-1.08,o.y-1.18),vec2(.07,.27))-.02,a=smoothstep(fw,-fw,st);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.30,.01,.01),a);gE+=a*vec3(1.,.02,.012)*(uLz*1.6+uFr*6.+.02);if(cj(vec2(o.z,o.y-.95),vec2(.72,.26))<0.)diffuseColor.rgb*=.35+.5*step(.5,fract(o.y*22.));}
    if(vNo.y>.7)diffuseColor.rgb=mix(az,vec3(.78,.82,.85),.75);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.008),mar);gR=mix(gR,.3,mar);
    // vidrio polarizado con siluetas de pasajeros
    if(vid>0.){float i=floor(u.x*2.),p=hh(vec2(i,fila+3.));vec2 q=vec2(fract(u.x*2.)-.5,u.y);float si=la&&p>.45?max(smoothstep(.17,.13,length((q-vec2(0.,.36))*vec2(1.,1.4))),step(abs(q.x),.30)*step(q.y,.16)):0.;vec3 luzI=vec3(.95,.90,.78)*(1.-.35*abs(u.y-.8));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.018,.022,.024)*(1.-.6*si),vid);gR=mix(gR,.05,vid);gE+=vid*uNo*luzI*(fr?.10:.42)*(1.-.85*si);}
    // cajas de rueda
    for(int k=0;k<2;k++)if(la&&length(o.xy-vec2(k==0?2.95:-2.95,.48))<.60){diffuseColor.rgb=vec3(.004);gC=0.;gR=.9;gE=vec3(0);}
    gC*=1.-mar*(1.-vid);if(o.y<.52)gC=0.;}`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=gR;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=gM;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance=gE;').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat*=gC;'); }, 'bus') as T.MeshPhysicalMaterial;
}
const W = BUS.an - .115;
/** Version completa: carroceria, llantas que giran y placa publica. */
export function hacerBus() { const freno = { value: 0 }, luz = { value: 0 }, m = matBus(freno, luz), g = new T.Group(), c = new T.Mesh(une([caja(5), ...extras()]), m); c.receiveShadow = true; g.add(c); const ru: T.Group[] = [], a = conTipo(llanta(28), 1), b = conTipo(rin(20), 2); for (const e of BUS.ejes) for (const s of [1, -1]) { const q = new T.Group(), gi = new T.Group(); gi.add(new T.Mesh(a, m), new T.Mesh(b, m)); if (s < 0) gi.rotation.y = Math.PI; q.add(gi); q.position.set(e, BUS.ru, s * W); g.add(q); ru.push(q); } g.add(sombraContacto(LARGO / 2, BUS.an - .1)); return { g, m, freno, luz, ru }; }
/** Version de lejos con las llantas fijas, para dibujar por instancias. */
export function busLejos(n: number) { const l = [caja(n ? 1 : 3), ...(n ? [] : extras())]; for (const e of BUS.ejes) for (const s of [1, -1]) for (const [q, k] of [[llanta(n ? 8 : 16), 1], [rin(n ? 6 : 12), 2]] as [T.BufferGeometry, number][]) { if (s < 0) q.rotateY(Math.PI); q.translate(e, BUS.ru, s * W); l.push(conTipo(q, k)); } return une(l); }
void junta; void liso; export type { Pieza };
