import * as T from 'three';
import { RUIDO, U } from './material';
import cerros from './datos/cerros.json';
/** Cielo: la dispersion (Rayleigh + Mie, un rebote) se integra en una tabla pequena y el domo le suma sol, nubes y estrellas. */
const ATM = /* glsl */`
const float RT=6371e3,RA=6471e3;const vec3 bR=vec3(5.8e-6,13.5e-6,33.1e-6);const float bM=9e-6;
float esf(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;return h<0.?-1.:-b+sqrt(h);}
vec3 dispersa(vec3 d,vec3 s,float turb){vec3 o=vec3(0,RT+980.,0);d.y=max(d.y,.004);d=normalize(d);float L=esf(o,d,RA),st=L/20.,mu=dot(d,s),g=.78;
 float pR=.0597*(1.+mu*mu),pM=.1194*(1.-g*g)*(1.+mu*mu)/((2.+g*g)*pow(1.+g*g-2.*g*mu,1.5));vec3 R=vec3(0),M=vec3(0);float dR=0.,dM=0.;
 for(int i=0;i<20;i++){vec3 p=o+d*(st*(float(i)+.5));float h=length(p)-RT,a=exp(-h/8000.)*st,b=exp(-h/1200.)*st;dR+=a;dM+=b;float l=esf(p,s,RA)/6.,eR=0.,eM=0.;bool lib=true;
  for(int j=0;j<6;j++){vec3 q=p+s*(l*(float(j)+.5));float k=length(q)-RT;if(k<0.){lib=false;break;}eR+=exp(-k/8000.)*l;eM+=exp(-k/1200.)*l;}
  if(lib){vec3 t=exp(-(bR*(dR+eR)+bM*turb*1.1*(dM+eM)));R+=a*t;M+=b*t;}}
 return 20.*(R*bR*pR+M*bM*turb*pM);}
`;
export const LUZ = { uSol: { value: new T.Vector3(0, 1, 0) }, uLuna: { value: new T.Vector3(0, 1, 0) }, uNub: { value: .45 }, tAtm: { value: null as T.Texture }, uGris: { value: 0 } };
export const CIELO_GLSL = /* glsl */`
uniform vec3 uSol,uLuna;uniform sampler2D tAtm;uniform float uGris;
vec2 cUv(vec3 d){return vec2(atan(d.z,d.x)/6.2831853+.5,sqrt(clamp(d.y,0.,1.)));}
vec3 atm(vec3 d){vec3 c=texture(tAtm,cUv(d)).rgb;c=mix(c,vec3(dot(c,vec3(.25,.6,.15)))*vec3(.93,1.,1.10),.42*smoothstep(.05,.45,uSol.y));float l=dot(c,vec3(.25,.6,.15));float dia=smoothstep(-.12,.15,uSol.y);c=mix(c,vec3(.86,.93,1.)*(l*.55+.10*dia),uGris*.9);
 return c+mix(vec3(.0045,.007,.014),vec3(.010,.010,.012),uGris)+vec3(.035,.02,.008)*pow(1.-clamp(d.y,0.,1.),6.)*(1.-dia);}
`;
export class Cielo {
  esc = new T.Scene(); domo: T.Mesh; rt = new T.WebGLRenderTarget(256, 128, { type: T.HalfFloatType, wrapS: T.RepeatWrapping, minFilter: T.LinearFilter }); q: T.Mesh; cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); pm: T.PMREMGenerator; env: T.WebGLRenderTarget; mat: T.ShaderMaterial;
  constructor(public r: T.WebGLRenderer) {
    this.pm = new T.PMREMGenerator(r); LUZ.tAtm.value = this.rt.texture;
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { uSol: LUZ.uSol }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 v;uniform vec3 uSol;${ATM}void main(){float a=(v.x-.5)*6.2831853,y=v.y*v.y,h=sqrt(max(0.,1.-y*y));gl_FragColor=vec4(dispersa(vec3(cos(a)*h,y,sin(a)*h),uSol,.75),1.);}` }));
    this.mat = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: { ...LUZ, uT: U.uT, uEnv: { value: 0 } }, vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
      fragmentShader: /* glsl */`varying vec3 d;uniform float uT,uNub,uEnv;${RUIDO}${CIELO_GLSL}
      void main(){vec3 v=normalize(d);vec3 c=atm(v);float dia=smoothstep(-.12,.12,uSol.y);
       if(v.y>-.02){float mu=dot(v,uSol);vec3 cs=atm(normalize(uSol+vec3(0,.02,0)));
        if(uEnv<.5){c+=smoothstep(.99994,.99998,mu)*vec3(60.,52.,40.)*smoothstep(-.02,.02,uSol.y)*(1.-uGris);c+=smoothstep(.99990,.99994,dot(v,uLuna))*vec3(1.4,1.45,1.5)*(1.-dia)*(1.-uGris);
         vec2 e=vec2(atan(v.z,v.x),asin(clamp(v.y,-1.,1.)))*160.;float s=h21(floor(e));vec2 f=fract(e)-.5;c+=step(.985,s)*smoothstep(.16,0.,length(f))*(1.-dia)*(1.-uGris)*.5*smoothstep(0.,.3,v.y);}
        if(v.y>.01){vec2 p=v.xz/(v.y+.09)*1.15+uT*vec2(.0035,.0012);float cob=mix(uNub,1.25,uGris);float n=fbm(p*1.3)+.35*fbm(p*4.1+3.)-.16;float a=smoothstep(1.-cob*.62,1.24-cob*.45,n+.28);float som=fbm(p*1.3+uSol.xz*.10)-fbm(p*1.3);
         vec3 lu=mix(cs*1.1+vec3(.9,.86,.8)*dia,vec3(.42,.46,.5)*(dia+.02),uGris);lu*=mix(1.,.45,clamp(n*1.3-.35,0.,1.)*mix(.55,.8,uGris));lu*=1.-clamp(som*2.4,-.2,.5);lu+=pow(max(mu,0.),12.)*vec3(1.2,1.,.7)*(1.-a)*dia*(1.-uGris);lu+=vec3(.012,.011,.013)*(1.-dia);
         c=mix(c,lu,a*smoothstep(.01,.16,v.y)*.94);}
       }gl_FragColor=vec4(max(c,0.),1.);}` });
    this.domo = new T.Mesh(new T.SphereGeometry(1, 48, 32), this.mat); this.domo.frustumCulled = false; this.domo.renderOrder = -20; this.esc.add(this.domo.clone());
  }
  /** hora solar de Cali (3,37 N) a finales de diciembre */
  hora(h: number) {
    const f = 3.366 * Math.PI / 180, dc = -23.2 * Math.PI / 180, H = (h - 12.13) * 15 * Math.PI / 180, y = Math.sin(f) * Math.sin(dc) + Math.cos(f) * Math.cos(dc) * Math.cos(H), e = -Math.cos(dc) * Math.sin(H), n = Math.cos(f) * Math.sin(dc) - Math.sin(f) * Math.cos(dc) * Math.cos(H);
    LUZ.uSol.value.set(e, y, -n).normalize(); LUZ.uLuna.value.set(-e * .7 + .3, Math.max(.35, -y), .35).normalize();
  }
  hornea(esc: T.Scene) {
    const a = this.r.getRenderTarget(); this.r.setRenderTarget(this.rt); this.r.render(this.q, this.cam); this.mat.uniforms.uEnv.value = 1; const v = this.env; this.env = this.pm.fromScene(this.esc, .02, .1, 10); this.mat.uniforms.uEnv.value = 0; esc.environment = this.env.texture; v?.dispose(); this.r.setRenderTarget(a);
  }
}
/** Cerros reales: rejilla de elevacion; el juego es plano, el relieve empieza fuera de la zona. */
export function hacerCerros() {
  const { r, p, n, h } = cerros as any, g = new T.BufferGeometry(), P = new Float32Array(n * n * 3), C = new Float32Array(n * n * 3), I: number[] = [];
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const k = i * n + j; P[k * 3] = -r + j * p; P[k * 3 + 1] = h[k] - 1.5; P[k * 3 + 2] = -r + i * p; const q = Math.sin(i * 12.9 + j * 78.2) * 43758.5, a = (q - Math.floor(q)) * .25 + .8, s = Math.min(1, Math.max(0, h[k] / 500)), pend = Math.abs(h[k] - (h[k + 1] ?? h[k])) / p; C[k * 3] = (.105 - .05 * s + pend * .06) * a; C[k * 3 + 1] = (.125 - .03 * s) * a; C[k * 3 + 2] = (.055 - .012 * s) * a; if (i < n - 1 && j < n - 1) I.push(k, k + n, k + 1, k + 1, k + n, k + n + 1); }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('color', new T.BufferAttribute(C, 3)); g.setIndex(I); g.computeVertexNormals();
  const m = new T.Mesh(g, new T.MeshLambertMaterial({ vertexColors: true })); m.renderOrder = -4; return m;
}
