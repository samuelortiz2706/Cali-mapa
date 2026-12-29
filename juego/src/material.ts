import * as T from 'three';
import info from './tex/info.json';
const urls = import.meta.glob('./tex/*.jpg', { eager: true, query: '?inline', import: 'default' }) as Record<string, string>;
/** Uniformes compartidos por todos los materiales. */
export const U = { uT: { value: 0 }, uNoche: { value: 0 }, uLluvia: { value: 0 }, uMojado: { value: 0 }, tC: { value: null as T.DataArrayTexture }, tN: { value: null as T.DataArrayTexture }, uMed: { value: info.map(i => new T.Vector3(...i.med as [number, number, number])) }, uEsc: { value: info.map((i, k) => 1 / (k === 7 ? 1.7 : i.m)) }, uViento: { value: 1 } };
export async function cargarTexturas(aniso: number, aviso: (f: number) => void) {
  const N = info.length, S = 1024, a = new Uint8Array(N * S * S * 4), b = new Uint8Array(N * S * S * 4), cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d', { willReadFrequently: true }); let h = 0;
  const lee = async (u: string, d: Uint8Array, i: number) => { const m = new Image(); m.src = u; await m.decode(); g.drawImage(m, 0, 0, S, S); d.set(g.getImageData(0, 0, S, S).data, i * S * S * 4); aviso(++h / N / 2); };
  for (let i = 0; i < N; i++) { await lee(urls[`./tex/${i}_c.jpg`], a, i); await lee(urls[`./tex/${i}_n.jpg`], b, i); }
  const t = (d: Uint8Array, s: boolean) => { const x = new T.DataArrayTexture(d as any, S, S, N); x.wrapS = x.wrapT = T.RepeatWrapping; x.minFilter = T.LinearMipmapLinearFilter; x.magFilter = T.LinearFilter; x.generateMipmaps = true; x.anisotropy = aniso; if (s) x.colorSpace = T.SRGBColorSpace; x.needsUpdate = true; x.onUpdate = () => { (x as any).image.data = null; x.onUpdate = null; }; return x; };
  U.tC.value = t(a, true); U.tN.value = t(b, false);
}
export const RUIDO = /* glsl */`
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+17.1;a*=.5;}return s;}
/** 0 = seco, 1 = charco; tambien lo usa el paso de reflejos */
float charco(vec2 p){return smoothstep(.50,.62,fbm(p*.16)+.18*vn(p*1.3)-.09);}
vec2 gotas(vec2 p,float t){vec2 r=vec2(0);for(int k=0;k<2;k++){vec2 q=p*(2.6+float(k)*1.7)+float(k)*7.3,i=floor(q),f=fract(q)-.5;float s=h21(i+float(k)),e=fract(t*1.4+s);vec2 o=(vec2(h21(i+3.1),h21(i+8.7))-.5)*.5;f-=o;float d=length(f),w=sin((d-e*.45)*48.)*smoothstep(.09,0.,abs(d-e*.45))*(1.-e);r+=f/(d+.001)*w;}return r;}
`;
/** Cascadas de sombra: se asigna desde main para encadenar los shaders. */
export const sombra = { prepara: null as null | ((m: T.Material) => void) };
export function encadena(m: T.Material, f: (s: any) => void, clave: string) {
  sombra.prepara?.(m); const previo = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { previo?.call(m, s, r); f(s); }; m.customProgramCacheKey = () => clave; return m;
}
const VERT = /* glsl */`attribute vec3 dat;attribute vec2 ven;flat varying vec3 vDat;flat varying vec2 vVen;varying vec2 vM;varying vec3 vWp;varying vec3 vWn;\n`;
const PRE = /* glsl */`
uniform sampler2DArray tC;uniform sampler2DArray tN;uniform vec3 uMed[13];uniform float uEsc[13];uniform float uT,uNoche,uLluvia,uMojado;
flat varying vec3 vDat;flat varying vec2 vVen;varying vec2 vM;varying vec3 vWp;varying vec3 vWn;
${RUIDO}
mat3 marco(vec3 N,vec3 p,vec2 uv){vec3 a=dFdx(p),b=dFdy(p);vec2 c=dFdx(uv),d=dFdy(uv);vec3 e=cross(b,N),f=cross(N,a);vec3 t=e*c.x+f*d.x,s=e*c.y+f*d.y;float m=inversesqrt(max(max(dot(t,t),dot(s,s)),1e-20));return mat3(t*m,s*m,N);}
float gK,gRug,gMet,gAgua,gRef;vec3 gEmi;vec3 gNt;
`;
const COLOR = /* glsl */`
gK=floor(vDat.x+.5);int cp=int(vDat.y+.5);float sem=vDat.z;gEmi=vec3(0);gNt=vec3(0,0,1);gMet=0.;gAgua=0.;gRef=0.;
vec2 uvT=vM*uEsc[cp];vec4 c1=texture(tC,vec3(uvT,float(cp))),n1=texture(tN,vec3(uvT,float(cp)));
float lej=smoothstep(12.,90.,length(vViewPosition));
// dos escalas mezcladas para romper la repeticion
vec3 c2=texture(tC,vec3(uvT*.23+vec2(.37,.71),float(cp))).rgb;
vec3 rel=mix(c1.rgb,c2,.35+.3*lej)/uMed[cp];
gRug=n1.b;gNt.xy=(n1.xy*2.-1.)*(1.-.6*lej);vec3 tin=diffuseColor.rgb;
if(gK==2.){ // suelos
  float mac=fbm(vWp.xz*.045);rel*=.78+.44*mac;
  if(cp==0){float gr=smoothstep(.62,.66,fbm(vWp.xz*.35+9.))*.18;rel*=1.-gr;float pa=step(.86,h21(floor(vWp.xz/vec2(7.3,5.1))))*.16;rel*=1.-pa;}
  diffuseColor.rgb=tin*rel;
}else if(gK==1.){ // muro con ventanas dibujadas (edificios lejanos)
  diffuseColor.rgb=tin*mix(vec3(1),rel,.75);
  vec2 q=vM/vVen,id=floor(q),f=fract(q),w=fwidth(q)+1e-4;float az=h21(id+sem);
  vec2 lo=vec2(.2,.28),hi=vec2(.8,.8);if(sem>.5){lo=vec2(.12,.3);hi=vec2(.88,.78);}
  vec2 m0=smoothstep(lo-w,lo+w,f)*(1.-smoothstep(hi-w,hi+w,f));float ven=m0.x*m0.y*step(.06,az)*(1.-smoothstep(.35,.9,max(w.x,w.y)));
  vec2 mk=smoothstep(lo-.035-w,lo-.035+w,f)*(1.-smoothstep(hi+.035-w,hi+.035+w,f));float mar=mk.x*mk.y*step(.06,az)*(1.-smoothstep(.2,.5,max(w.x,w.y)))-ven;
  float par=smoothstep(.012+w.x,.012,abs(f.x-.5))*ven;
  float lo2=smoothstep(.03+w.y,.03,f.y)*(1.-smoothstep(.2,.5,w.y));diffuseColor.rgb*=1.-.22*lo2;
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62),mar*.7);
  vec3 vid=mix(vec3(.035,.05,.06),vec3(.16,.15,.13),step(.6,h21(id+17.+sem))*smoothstep(.3,.8,f.y));
  diffuseColor.rgb=mix(diffuseColor.rgb,vid,ven*(1.-par*.8));gRug=mix(gRug,.07,ven);gNt.xy*=1.-ven;
  float enc=step(.52,h21(id+43.+sem*7.))*uNoche;gEmi=ven*(1.-par)*enc*mix(vec3(1.,.62,.3),vec3(.75,.88,1.),step(.78,az))*(.5+.8*h21(id+4.))*(1.1-.5*f.y);
}else if(gK==3.){ // vitrina
  vec2 q=vM/vVen,f=fract(q),w=fwidth(q)+1e-4;float mar=1.-smoothstep(.03,.03+w.x,min(f.x,1.-f.x));mar=max(mar,1.-smoothstep(.02,.02+w.y,min(f.y,1.-f.y)));
  float an=.25+.75*fbm(vec2(vM.x*2.3+sem*9.,floor(vM.y*2.2)*3.));diffuseColor.rgb=mix(vec3(.05,.06,.065)*(.6+an),vec3(.45),mar);gRug=mix(.05,.35,mar);gNt=vec3(0,0,1);gEmi=(1.-mar)*tin*an*(.12+1.6*uNoche);
}else if(gK==4.){diffuseColor.rgb=tin;gRug=.4;gNt=vec3(0,0,1);gEmi=tin*uNoche*sem;
}else if(gK==5.){ // agua de rios y canales: baja turbia y con espuma leve
  vec2 p=vWp.xz;float t=uT*.55;vec2 e=vec2(.12,0);
  #define OLA(q) (fbm((q)*1.1+vec2(t,t*.4))+.5*fbm((q)*3.1-vec2(t*.7,t*1.3)))
  float o=OLA(p);gNt=normalize(vec3(o-OLA(p+e.xy),o-OLA(p+e.yx),.9+7.*lej));diffuseColor.rgb=mix(vec3(.075,.085,.045),vec3(.17,.15,.09),fbm(p*.2))+smoothstep(1.12,1.5,o)*.05;gRug=.06;gAgua=1.;
}else if(gK==6.){float g=smoothstep(.25,.55,fbm(vWp.xz*1.7)+.18);diffuseColor.rgb=mix(uMed[0]*.8,tin,.35+.6*g);gRug=.55;
}else if(gK==7.){diffuseColor.rgb=tin;gMet=.85;gRug=.35+.3*n1.b;gNt.xy*=.3;
}else diffuseColor.rgb=tin*mix(vec3(1),rel,.85);
// lluvia: lo expuesto se oscurece y brilla; en el piso se forman charcos
float arr=smoothstep(.55,.9,vWn.y);
if(uMojado>.001&&gAgua<.5){float ch=(gK==2.||gK==6.)&&vWp.y<.25&&cp!=3&&cp!=4?charco(vWp.xz)*arr:0.;float mo=uMojado*mix(.35,1.,arr);
  diffuseColor.rgb*=1.-.42*mo;gRug=mix(gRug,cp==3||cp==4?.7:.28,mo*.8);ch*=smoothstep(.3,1.,uMojado);gRug=mix(gRug,.03,ch);gNt=mix(gNt,vec3(gotas(vWp.xz,uT)*.22*uLluvia*(1.-lej),1.),ch);diffuseColor.rgb*=1.-.35*ch;gRef=max(ch,cp==3||cp==4?0.:.42*mo*arr*step(vWp.y,8.));}
if(gAgua>.5)gRef=1.;
`;
export function matMundo(o: { doble?: boolean } = {}) {
  const m = new T.MeshStandardMaterial({ vertexColors: true, side: o.doble ? T.DoubleSide : T.FrontSide });
  return encadena(m, s => {
    Object.assign(s.uniforms, U);
    s.vertexShader = VERT + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvDat=dat;vVen=ven;vM=uv;vWp=(modelMatrix*vec4(position,1.)).xyz;vWn=normalize(mat3(modelMatrix)*normal);`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + PRE).replace('#include <color_fragment>', '#include <color_fragment>\n' + COLOR)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(gRug,.03,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=gMet;')
      .replace('#include <normal_fragment_maps>', 'normal=normalize(marco(normal,-vViewPosition,vM)*vec3(gNt.xy,max(gNt.z,.35)));')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance=gEmi;')
      .replace('#include <dithering_fragment>', 'gl_FragColor.a=1.-gRef;'); // alfa = cuanto refleja el piso
  }, 'mundo' + (o.doble ? 2 : 1)) as T.MeshStandardMaterial;
}
