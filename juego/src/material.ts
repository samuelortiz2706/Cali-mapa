import * as T from 'three';
import info from './tex/info.json';
const urls = import.meta.glob('./tex/*.jpg', { eager: true, query: '?inline', import: 'default' }) as Record<string, string>;
/** Uniformes compartidos por todos los materiales. */
export const U = { uT: { value: 0 }, uNoche: { value: 0 }, uLluvia: { value: 0 }, uMojado: { value: 0 }, tC: { value: null as T.DataArrayTexture }, tN: { value: null as T.DataArrayTexture }, uMed: { value: info.map(i => new T.Vector3(...i.med as [number, number, number])) }, uEsc: { value: info.map((i, k) => 1 / (k === 7 ? 1.7 : i.m)) }, uViento: { value: 1 }, tF: { value: null as T.Texture }, tG: { value: null as T.Texture } };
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
const INTERIOR = /* glsl */`
// interiores de local por tipo: 1 estanteria 2 ropa 3 comida 4 belleza 5 gimnasio 6 salud 7 oficina 8 taller 9 vestibulo
float cj(vec2 p,vec2 b){vec2 d=abs(p)-b;return max(d.x,d.y);}
vec3 alea(float i,float s){return vec3(h21(vec2(i,s)),h21(vec2(i,s+3.)),h21(vec2(i,s+7.)));}
vec3 fondo(int t,vec2 p,float w,float s,out vec3 lz){lz=vec3(0);vec3 c=mix(vec3(.66,.63,.57),vec3(.56,.60,.62),h21(vec2(s,5.)));float x=p.x,y=p.y;
 if(t==1){vec2 g=vec2(x*2.2,y*2.6),i=floor(g),f=fract(g);vec3 r=vec3(h21(i*3.+s),h21(i*3.+5.),h21(i*3.+9.));c=f.y<.12?vec3(.35,.3,.25):mix(c*.75,mix(vec3(.5,.44,.36),.15+.75*r*vec3(1.,.8,.7),.6),step(.12,f.x)*step(f.y,.4+.55*h21(i+floor(f.x*4.))));}
 else if(t==2){float f=step(.5,y)*step(y,1.3)+step(1.55,y)*step(y,2.2);vec3 r=alea(floor(x*10.),s);r=mix(vec3(dot(r,vec3(.33))),r,.45)*.75;c=mix(c*1.1,r*(.6+.4*fract(x*10.)),f*step(.1,fract(x*.5)));if(cj(vec2(fract(x*.5)-.55,y-1.42),vec2(.42,.015))<0.)c=vec3(.08);}
 else if(t==3){vec3 m=mix(vec3(.42,.26,.15),vec3(.5,.16,.12),h21(vec2(s,6.)));if(y<1.05)c=m*(.85+.15*step(.06,fract(x*3.)));else if(y<1.1)c=vec3(.7);else if(y>1.75&&y<2.35){vec2 g=vec2(x/1.3,(y-1.75)/.6),f=fract(g);if(cj(f-.5,vec2(.45,.46))<0.){c=vec3(.05);float l=step(.3,fract(f.y*7.))*step(h21(vec2(floor(f.y*7.),floor(g.x)+s))*.4+.45,1.-f.x)*step(.08,f.x);lz=mix(vec3(.05,.04,.03),vec3(.8,.72,.5),l)*.6;}}else c=mix(m*1.6,c,.5)*(.8+.2*step(.05,min(fract(x*5.),fract(y*7.))));}
 else if(t==4){vec2 f=vec2((fract(x/1.5)-.5)*1.5,y-1.45);float d=cj(f,vec2(.42,.55));c=mix(c,vec3(.74,.60,.62),.5);if(d<0.)c=vec3(.42,.48,.5)*(.7+.3*y*.5);else if(d<.05)lz=vec3(1.,.9,.75);if(y>.72&&y<.82)c=vec3(.75);if(y<.72&&abs(f.x)<.5)c=vec3(.25,.2,.2);}
 else if(t==5){c=vec3(.13,.14,.15);if(y>.55&&y<2.2)c=vec3(.25,.30,.33)*(.7+.3*step(.02,fract(x*.6)));if(y<1.1&&fract(y*2.6)<.35&&fract(x*4.)<.8)c=vec3(.03);if(abs(y-2.4)<.03)lz=vec3(1.,.75,.15);}
 else if(t==6){c=vec3(.78,.81,.81);if(abs(y-1.15)<.09)c=mix(vec3(.08,.45,.45),vec3(.1,.35,.6),h21(vec2(s,4.)));if(y<1.05&&abs(x-w*.5)<1.3)c=vec3(.6)*(.8+.2*step(.05,abs(y-.95)));vec2 f=vec2(x-w*.5,y-1.75);if(cj(f,vec2(.28,.09))<0.||cj(f,vec2(.09,.28))<0.)lz=vec3(.1,.6,.45);}
 else if(t==7){if(x>w*.5)c*=vec3(.55,.62,.72);if(cj(vec2(x-w*.3,y-1.6),vec2(.5,.32))<0.)c=alea(floor(s),2.)*.4+.2;if(y<1.&&fract(x*.4)<.7)c=vec3(.33,.25,.18);}
 else if(t==8){c=mix(vec3(.5),vec3(.55,.2,.12),step(y,1.));if(y>1.2&&y<2.1){vec2 g=vec2(x*3.,y*3.),i=floor(g);if(cj(fract(g)-.5,vec2(.08+.3*h21(i+s),.08+.3*h21(i+9.)))<0.)c=vec3(.1)+.35*alea(i.x,i.y).x;}}
 else{if(y<1.)c*=.8;if(abs(x-w*.5)<.9&&y<2.15)c=vec3(.28,.2,.14);}
 return c;}
vec4 figura(int t,vec2 p,float w,float s,out vec3 lz){lz=vec3(0);float x=p.x,y=p.y;if(x<.1||x>w-.1)return vec4(0);float P=t==2?1.5:t==3?1.9:t==4?1.5:t==5?1.7:t==6?.62:t==7?2.4:t==8?5.2:9.;float i=floor(x/P),f=(fract(x/P)-.5)*P;float az=h21(vec2(i,s+1.));vec3 r=alea(i,s+11.);
 if(t==1){if(y<.95&&abs(f)<4.&&fract(x*.45)<.75)return vec4(mix(vec3(.75),alea(floor(x*6.),floor(y*4.)+s)*.7,step(.2,fract(y*4.))*step(.1,fract(x*6.))),1.);}
 else if(t==2){if(az>.25){vec3 ro=mix(vec3(r.x),r,.55)*.7+.05;if(length(vec2(f,y-1.66)*vec2(1.25,1.))<.115)return vec4(.72,.68,.62,1.);float an=y>1.15?.17+.05*smoothstep(1.2,1.42,y):.15+.10*(1.15-y);if(y>.75&&y<1.47&&abs(f)<an)return vec4(ro,1.);if(y>.1&&y<=.75&&abs(abs(f)-.08)<.055)return vec4(r.z>.5?ro*.4:vec3(.66,.62,.56),1.);if(y<.1&&abs(f)<.3)return vec4(.8);}}
 else if(t==3){if(abs(y-.76)<.025&&abs(f)<.42)return vec4(.40,.25,.14,1.);if(y<.76&&abs(f)<.03)return vec4(.06,.06,.06,1.);float g=abs(abs(f)-.66);if(g<.19&&abs(y-.46)<.03||abs(abs(f)-.83)<.02&&y<.92||abs(abs(f)-.49)<.02&&y<.46)return vec4(mix(vec3(.12),vec3(.5,.2,.12),step(.5,h21(vec2(s,2.)))),1.);if(length(vec2(f,y-2.05))<.13){return vec4(1.,.72,.38,1.);}if(abs(f)<.008&&y>2.1)return vec4(.05,.05,.05,1.);}
 else if(t==4){float b=abs(f);if(y>.52&&y<.66&&b<.29||y>.6&&y<1.18&&b<.23||y>1.2&&y<1.38&&b<.13||y>.7&&y<.8&&b<.32)return vec4(mix(vec3(.04),vec3(.35,.08,.08),step(.6,h21(vec2(s,2.)))),1.);if(y<.52&&b<.045||y<.05&&b<.26)return vec4(.6,.6,.62,1.);}
 else if(t==5){float b=abs(f);if(az<.5){if(abs(f-.35+(y-.2)*.25)<.04&&y<1.35||y<.24&&y>.08&&b<.62)return vec4(.04,.04,.05,1.);if(cj(vec2(f-.05,y-1.38),vec2(.16,.1))<0.){return vec4(.35,.8,1.,1.);}}else{if(abs(b-.55)<.035&&y<2.1||abs(y-2.08)<.04&&b<.58)return vec4(.75,.6,.08,1.);if(abs(y-1.3)<.02&&b<.75)return vec4(.6,.6,.6,1.);if(length(vec2(b-.68,(y-1.3)*.35))<.07)return vec4(.03,.03,.03,1.);}}
 else if(t==6){float b=abs(f);if(az>.12&&(y>.40&&y<.47&&b<.25||y>.5&&y<.88&&b<.23))return vec4(mix(vec3(.1,.35,.5),vec3(.15,.45,.42),step(.5,h21(vec2(s,9.)))),1.);if(y<.4&&abs(b-.22)<.018)return vec4(.6);}
 else if(t==7){float b=abs(f);if(abs(y-.75)<.025&&b<.75)return vec4(.5,.36,.22,1.);if(y<.75&&abs(b-.7)<.03)return vec4(.12,.12,.12,1.);if(cj(vec2(f-.15,y-1.),vec2(.25,.16))<0.)return vec4(.04,.04,.05,1.);if(abs(f-.15)<.03&&y>.75&&y<.86)return vec4(.1,.1,.1,1.);if(cj(vec2(f+.4,y-.75),vec2(.22,.36))<0.)return vec4(.08,.09,.11,1.);}
 else if(t==8){vec3 c=mix(vec3(dot(r,vec3(.33))),r,.3)*.6+.08;float b=abs(f);if(length(vec2(b-1.25,y-.31))<.31)return vec4(length(vec2(b-1.25,y-.31))<.18?vec3(.4):vec3(.03),1.);if(y>.28&&y<.88-.06*b*b*.3&&b<2.)return vec4(c,1.);if(y>=.8&&y<1.42&&b<1.35-(y-.8)*.95)return vec4(y>.9&&y<1.34&&b<1.2-(y-.8)*.95&&abs(f)>.04?vec3(.05,.07,.08):c,1.);}
 return vec4(0);}
`;
/** Cascadas de sombra: se asigna desde main para encadenar los shaders. */
export const sombra = { prepara: null as null | ((m: T.Material) => void) };
export function encadena(m: T.Material, f: (s: any) => void, clave: string) {
  sombra.prepara?.(m); const previo = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { previo?.call(m, s, r); f(s); }; m.customProgramCacheKey = () => clave; return m;
}
/** Los interiores se pintan una sola vez en dos texturas (pared del fondo y figuras a media distancia): 9 franjas de 8 x 2,6 m. Asi el shader del mundo queda liviano. */
export function pintaInteriores(r: T.WebGLRenderer) {
  const m = new T.ShaderMaterial({ depthTest: false, depthWrite: false, blending: T.NoBlending, uniforms: { uF: { value: 0 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 v;uniform float uF;${RUIDO}${INTERIOR}void main(){float t=floor(v.y*9.);vec2 p=vec2(v.x*8.,fract(v.y*9.)*2.7-.05);vec3 lz;if(uF>.5){vec4 c=figura(int(t)+1,p,8.,t*7.+3.,lz);gl_FragColor=c.a>0.?c:vec4(.2,.2,.2,0.);}else{vec3 c=min(fondo(int(t)+1,p,8.,t*7.+3.,lz),.85);gl_FragColor=vec4(dot(lz,lz)>.02?lz/max(lz.r,max(lz.g,lz.b)):c,1.);}}` });
  const e = new T.Scene(), q = new T.Mesh(new T.PlaneGeometry(2, 2), m), c = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), an = r.getRenderTarget(); e.add(q); q.frustumCulled = false;
  for (const [i, u] of [U.tF, U.tG].entries()) { const t = new T.WebGLRenderTarget(1024, 3456, { depthBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, wrapS: T.RepeatWrapping, colorSpace: T.SRGBColorSpace, anisotropy: 4 }); m.uniforms.uF.value = i; r.setRenderTarget(t); r.render(e, c); u.value = t.texture; }
  r.setRenderTarget(an);
}
const VERT = /* glsl */`attribute vec3 dat;attribute vec2 ven;flat varying vec3 vDat;flat varying vec2 vVen;varying vec2 vM;varying vec3 vWp;varying vec3 vWn;\n`;
const PRE = /* glsl */`
uniform sampler2DArray tC;uniform sampler2DArray tN;uniform vec3 uMed[13];uniform float uEsc[13];uniform float uT,uNoche,uLluvia,uMojado;
flat varying vec3 vDat;flat varying vec2 vVen;varying vec2 vM;varying vec3 vWp;varying vec3 vWn;
${RUIDO}
mat3 marco(vec3 N,vec3 p,vec2 uv){vec3 a=dFdx(p),b=dFdy(p);vec2 c=dFdx(uv),d=dFdy(uv);vec3 e=cross(b,N),f=cross(N,a);vec3 t=e*c.x+f*d.x,s=e*c.y+f*d.y;float m=inversesqrt(max(max(dot(t,t),dot(s,s)),1e-20));return mat3(t*m,s*m,N);}
uniform sampler2D tF,tG;float sE;vec4 franja(sampler2D t,int k,vec2 p){vec2 q=vec2((p.x+floor(sE*7.)*1.3)/8.,(float(k)-1.+clamp((p.y+.05)/2.7,.004,.996))/9.);return texture(t,q);}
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
  float an=.25+.75*fbm(vec2(vM.x*2.3+sem*9.,floor(vM.y*2.2)*3.));diffuseColor.rgb=mix(vec3(.05,.06,.065)*(.6+an),vec3(.45),mar);gRug=mix(.05,.35,mar);gNt=vec3(0,0,1);gEmi=(1.-mar)*tin*an*(.12+1.6*uNoche)*step(0.,sem);
}else if(gK==4.){diffuseColor.rgb=tin;gRug=.4;gNt=vec3(0,0,1);gEmi=tin*uNoche*sem;
}else if(gK==5.){ // agua de rios y canales: baja turbia y con espuma leve
  vec2 p=vWp.xz;float t=uT*.55;vec2 e=vec2(.12,0);
  #define OLA(q) (.55*vn((q)*1.1+vec2(t,t*.4))+.3*vn((q)*2.7-vec2(t*.7,t*1.3))+.18*vn((q)*6.1+vec2(t*1.7,-t)))
  float o=OLA(p);gNt=normalize(vec3(o-OLA(p+e.xy),o-OLA(p+e.yx),.9+7.*lej));diffuseColor.rgb=mix(vec3(.075,.085,.045),vec3(.17,.15,.09),fbm(p*.2))+smoothstep(.72,.95,o)*.05;gRug=.06;gAgua=1.;
}else if(gK==6.){float g=smoothstep(.25,.55,fbm(vWp.xz*1.7)+.18);diffuseColor.rgb=mix(uMed[0]*.8,tin,.35+.6*g);gRug=.55;
}else if(gK==8.){ // vidrio con un cuarto detras (interior mapping): paralaje real sin geometria
  vec3 V=normalize(vWp-cameraPosition),Nw=normalize(vWn),Tw=normalize(cross(vec3(0,1,0),Nw));vec3 rd=vec3(dot(V,Tw),V.y,-dot(V,Nw));rd.z=max(rd.z,.02);rd+=vec3(1e-4);
  int tp=int(sem*.001+.0002);bool tie=tp>0;sem=mod(sem,1000.);sE=h21(vec2(sem,31.));float z1=h21(vec2(sem,3.)),z2=h21(vec2(sem,8.)),z3=h21(vec2(sem,14.));vec3 a0=vec3(-.7-z1,tie?-.05:-1.,0.),a1=vec3(vVen.x+.7+z2,vVen.y+.45,tie?4.2+2.*z3:2.6+2.*z3),o3=vec3(vM,0.);vec3 q3=(mix(a0,a1,step(vec3(0),rd))-o3)/rd;float tt=min(q3.x,min(q3.y,q3.z));vec3 h3=o3+rd*tt;
  vec3 pin=mix(vec3(.62,.58,.5),vec3(.42,.5,.52),z1)*mix(.75,1.1,z2),cu,lz=vec3(0);
  if(tie){float zm=tp==8?2.3:1.1+.7*z2;vec3 m3=o3+rd*(zm/rd.z);vec4 fg=zm/rd.z<tt&&m3.y>0.&&m3.y<2.6&&m3.x>0.&&m3.x<vVen.x?franja(tG,tp,m3.xy):vec4(0);
   if(fg.a>.5){cu=fg.rgb;h3=m3;lz=cu*smoothstep(.94,1.,max(cu.r,max(cu.g,cu.b)));}else{if(tt==q3.y){if(rd.y>0.){cu=vec3(.7);vec2 g4=fract(h3.xz*vec2(.55,.7));lz=vec3(step(abs(g4.x-.5),.32)*step(abs(g4.y-.5),tp==3?.03:.07));}else{cu=tp==6?vec3(.62):tp==5?vec3(.10):tp==8?vec3(.34):mix(vec3(.34,.24,.16),vec3(.52,.5,.47),step(.5,z1));vec2 g4=fract(h3.xz*1.6);cu*=.9+.1*step(.03,min(g4.x,g4.y));}}else{cu=franja(tF,tp,tt==q3.z?h3.xy:h3.zy).rgb;lz=cu*smoothstep(.94,1.,max(cu.r,max(cu.g,cu.b)));cu*=mix(vec3(.8),vec3(1.08,1.02,.96),z2);}}
  }else if(tt==q3.y)cu=rd.y>0.?vec3(.7):vec3(.24,.16,.1);else if(tt==q3.z){cu=pin;vec2 w2=h3.xy-vec2(vVen.x*z2,.55);if(abs(w2.x)<.55&&abs(w2.y)<.4)cu=mix(vec3(.16,.2,.26),vec3(.5,.28,.14),z3);if(h3.y<-.15&&abs(h3.x-vVen.x*z3)<1.)cu=vec3(.13,.1,.09)+.12*z1;}else cu=pin*.8;
  float lam=tie?.62:1./(1.+.35*dot(h3-vec3(vVen.x*.5,a1.y,1.6),h3-vec3(vVen.x*.5,a1.y,1.6)));float enc=tie?uNoche*(tp==9?.45:.95):step(.45,h21(vec2(sem,21.)))*uNoche;float dia=(1.-uNoche)*(.30/(1.+h3.z*(tie?.35:.8))+(tie?.14:.04));
  // cortina
  float ab=z3<.35?.0:(z3<.7?.28:.5);float dx=min(vM.x,vVen.x-vM.x)/vVen.x;float cor=tie?0.:step(dx,ab)*step(.25,z1);vec3 tela=mix(vec3(.72,.68,.6),vec3(.5,.42,.36),z2)*(.72+.28*sin(vM.x*38.+sin(vM.y*2.)*1.2));
  vec3 luzc=tie?mix(vec3(1.,.80,.56),vec3(.88,.95,1.),step(3.5,float(tp))):mix(vec3(1.,.68,.38),vec3(.82,.92,1.),step(.75,z2));gEmi=mix(cu*(lam*1.5*enc*luzc+dia)+lz*(tie?.45+.9*uNoche:0.),tela*(.35*enc*luzc+dia*1.3),cor);diffuseColor.rgb=mix(vec3(.012),tela*.10,cor);gRug=.045;gNt=vec3(0,0,1);gMet=0.;
  if(cp==1){float hj=max(1.,floor(vVen.x/1.15+.5));vec2 fw=fwidth(vM)+1e-4;float eb=min(min(vM.x,vVen.x-vM.x),min(vM.y,vVen.y-vM.y)),ju=abs(fract(vM.x/vVen.x*hj+.5)-.5)*vVen.x/hj;float ma=max(1.-smoothstep(.05,.05+fw.x,eb),1.-smoothstep(.025,.025+fw.x,ju));if(tie)ma=max(ma,1.-smoothstep(.025,.025+fw.y,abs(vM.y-1.8)));gEmi*=1.-ma;diffuseColor.rgb=mix(diffuseColor.rgb,tin*.8,ma);gRug=mix(gRug,.45,ma);}
}else if(gK==7.){diffuseColor.rgb=tin;gMet=.85;gRug=.35+.3*n1.b;gNt.xy*=.3;
}else diffuseColor.rgb=tin*mix(vec3(1),rel,.85);
// lluvia: lo expuesto se oscurece y brilla; en el piso se forman charcos
float arr=smoothstep(.55,.9,vWn.y);
if(uMojado>.001&&gAgua<.5){float ch=(gK==2.||gK==6.)&&vWp.y<.25&&cp!=3&&cp!=4?charco(vWp.xz)*arr:0.;float mo=uMojado*mix(.35,1.,arr);
  diffuseColor.rgb*=1.-.42*mo;gRug=mix(gRug,cp==3||cp==4?.7:.28,mo*.8);ch*=smoothstep(.3,1.,uMojado);gRug=mix(gRug,.03,ch);gNt=mix(gNt,vec3(gotas(vWp.xz,uT)*.22*uLluvia*(1.-lej),1.),ch);diffuseColor.rgb*=1.-.35*ch;gRef=max(ch,cp==3||cp==4?0.:.42*mo*arr*step(vWp.y,8.));}
if(gK==5.&&cp==1)diffuseColor.rgb=mix(vec3(.05,.34,.42),vec3(.12,.52,.58),vn(vWp.xz*.9+uT*.2));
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
