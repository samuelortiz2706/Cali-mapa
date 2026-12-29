import * as T from 'three';
import { RUIDO, U } from './material';
import { CIELO_GLSL, LUZ } from './cielo';
const VS = 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const POS = /* glsl */`uniform sampler2D tD;uniform mat4 iP,iV,uP,uV;uniform vec3 uCam;
vec3 vista(vec2 u){vec4 p=iP*vec4(vec3(u,texture(tD,u).r)*2.-1.,1.);return p.xyz/p.w;}`;
/** Cadena propia: escena -> oclusion -> reflejos de lluvia y niebla -> resplandor -> ACES. */
export class Post {
  q = new T.Mesh(new T.PlaneGeometry(2, 2)); cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); esc: T.WebGLRenderTarget; ao: T.WebGLRenderTarget; ao2: T.WebGLRenderTarget; c: T.WebGLRenderTarget; b: T.WebGLRenderTarget[] = []; f: T.WebGLRenderTarget;
  op = { ao: true, ssr: true, bloom: true, niebla: true, msaa: 4 }; exp = 1; m: Record<string, T.ShaderMaterial> = {}; u: any;
  constructor(public r: T.WebGLRenderer) {
    this.q.frustumCulled = false; const u = this.u = { tD: { value: null }, tE: { value: null }, tA: { value: null }, tB: { value: null }, iP: { value: new T.Matrix4() }, iV: { value: new T.Matrix4() }, uP: { value: new T.Matrix4() }, uV: { value: new T.Matrix4() }, uCam: { value: new T.Vector3() }, uR: { value: new T.Vector2() }, uE: { value: 1 }, uAO: { value: 1 }, uSSR: { value: 1 }, uNie: { value: 1 }, uBl: { value: 1 }, uFx: { value: 0 }, uDir: { value: new T.Vector2() }, ...U, ...LUZ };
    const M = (fs: string) => new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: u, vertexShader: VS, fragmentShader: 'varying vec2 v;\n' + fs });
    this.m.ao = M(`${POS}uniform vec2 uR;float ru(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){float d=texture(tD,v).r;if(d>=.9999999){gl_FragColor=vec4(1.);return;}vec3 p=vista(v);if(-p.z>220.){gl_FragColor=vec4(1.);return;}
 vec2 e=1./uR;vec3 a=vista(v+vec2(e.x,0))-p,b=p-vista(v-vec2(e.x,0)),c=vista(v+vec2(0,e.y))-p,f=p-vista(v-vec2(0,e.y));vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(f.z)?c:f));
 float g=ru(gl_FragCoord.xy)*6.2832,o=0.;float R=1.4;vec2 k=R*vec2(uP[0][0],uP[1][1])*.5/-p.z;k=min(k,vec2(.12));
 for(int i=0;i<12;i++){float s=(float(i)+.5)/12.,an=g+float(i)*2.39996;vec2 q=v+vec2(cos(an),sin(an))*k*sqrt(s);vec3 w=vista(q)-p;float l=length(w);o+=max(0.,dot(w/l,n)-.08-.02*-p.z/20.)*smoothstep(R*1.6,R*.3,l);}
 gl_FragColor=vec4(pow(clamp(1.-o/12.*2.1,0.,1.),1.3));}`);
    this.m.blur = M(`${POS}uniform sampler2D tA;uniform vec2 uDir;void main(){float z=vista(v).z,s=0.,w=0.;for(int i=-3;i<=3;i++){vec2 q=v+uDir*float(i);float k=exp(-float(i*i)*.12)*exp(-abs(vista(q).z-z)*3./max(1.,-z*.08));s+=texture(tA,q).r*k;w+=k;}gl_FragColor=vec4(s/w);}`);
    this.m.comp = M(`${POS}${RUIDO}${CIELO_GLSL}uniform sampler2D tE,tA;uniform float uAO,uSSR,uNie,uT,uNoche,uLluvia;
vec4 niebla(vec3 c,vec3 w){vec3 r=w-uCam;float l=length(r);vec3 d=r/l;float H=2200.,den=mix(.000062,.0008,uGris);float hy=max(w.y,0.),cy=max(uCam.y,0.);float it=abs(hy-cy)<1.?exp(-cy/H):H*(exp(-min(hy,cy)/H)-exp(-max(hy,cy)/H))/abs(hy-cy);float f=1.-exp(-l*den*it);vec3 col=atm(normalize(vec3(d.x,max(d.y,.03)+.05,d.z)));float mu=max(dot(d,uSol),0.);col+=pow(mu,8.)*vec3(.35,.22,.1)*smoothstep(-.05,.1,uSol.y)*(1.-uGris);return vec4(mix(c,col*.92,f*uNie),f);}
void main(){vec4 s=texture(tE,v);vec3 c=s.rgb;float d=texture(tD,v).r;if(d<.9999999){vec3 p=vista(v);vec3 w=(iV*vec4(p,1.)).xyz;float ao=mix(1.,texture(tA,v).r,uAO);c*=mix(ao,1.,clamp(dot(c,vec3(.33))*.25,0.,.5));
 float mk=1.-s.a;if(mk>.02&&uSSR>.5){vec3 I=normalize(w-uCam);vec3 n=vec3(0,1,0);vec2 rz=vec2(vn(w.xz*9.+uT*3.),vn(w.xz*9.+7.-uT*3.))-.5;n=normalize(n+vec3(rz.x,0,rz.y)*mix(.012,.05,uLluvia)*mix(1.7,1.,step(.8,mk)));vec3 R=reflect(I,n);R.y=abs(R.y);
  float fr=.03+.97*pow(1.-max(dot(-I,n),0.),5.);vec3 ref=atm(R)*.85;float t=.15,paso=.25;float jit=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))));t+=paso*jit;
  for(int i=0;i<34;i++){vec3 q=w+R*t;vec4 k=uP*uV*vec4(q,1.);if(k.w<=0.)break;vec2 h=k.xy/k.w*.5+.5;if(h.x<0.||h.x>1.||h.y<0.||h.y>1.)break;float zq=(uV*vec4(q,1.)).z,zs=vista(h).z,df=zs-zq;
   if(df>0.&&df<paso*1.7+.25){float bo=smoothstep(0.,.08,min(min(h.x,1.-h.x),1.-h.y));ref=mix(ref,min(texture(tE,h).rgb,vec3(12.)),bo);break;}t+=paso;paso*=1.17;}
  c+=ref*fr*mk;}
 c=niebla(c,w).rgb;}
 gl_FragColor=vec4(min(c,vec3(60.)),1.);}`);
    this.m.baja = M(`uniform sampler2D tB;uniform vec2 uR;uniform float uE;void main(){vec2 e=.5/uR;vec3 c=texture(tB,v+e*vec2(-1,-1)).rgb+texture(tB,v+e*vec2(1,-1)).rgb+texture(tB,v+e*vec2(-1,1)).rgb+texture(tB,v+e).rgb+texture(tB,v).rgb*4.;c/=8.;if(uE>0.){float l=max(c.r,max(c.g,c.b))*uE;c*=smoothstep(.9,2.4,l);}gl_FragColor=vec4(c,1.);}`);
    this.m.sube = M(`uniform sampler2D tB;uniform vec2 uR;void main(){vec2 e=1./uR;vec3 c=vec3(0);for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)c+=texture(tB,v+vec2(i,j)*e).rgb*(i==0?2.:1.)*(j==0?2.:1.);gl_FragColor=vec4(c/16.*.8,1.);}`); this.m.sube.blending = T.CustomBlending; this.m.sube.blendSrc = this.m.sube.blendDst = T.OneFactor;
    this.m.fin = M(`uniform sampler2D tE,tB;uniform vec2 uR;uniform float uE,uBl,uFx,uNoche,uT;
vec3 aces(vec3 x){x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*x;vec3 a=x*(x+.0245786)-.000090537,b=x*(.983729*x+.432951)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
vec3 rev(vec2 u){vec3 c=(texture(tE,u).rgb+texture(tB,u).rgb*uBl*.10)*uE*1.25;return pow(aces(c),vec3(1./2.2));}
void main(){vec3 c=rev(v);if(uFx>.5){vec2 e=1./uR;vec3 L=vec3(.3,.59,.11);float m=dot(c,L),nw=dot(rev(v+vec2(-e.x,e.y)),L),ne=dot(rev(v+e),L),sw=dot(rev(v-e),L),se=dot(rev(v+vec2(e.x,-e.y)),L),mn=min(m,min(min(nw,ne),min(sw,se))),mx=max(m,max(max(nw,ne),max(sw,se)));if(mx-mn>max(.03,mx*.1)){vec2 d=vec2(-((nw+ne)-(sw+se)),(nw+sw)-(ne+se));d=vec2(-(nw+ne)+(sw+se),(nw+sw)-(ne+se));float q=max((nw+ne+sw+se)*.03,.008),z=1./(min(abs(d.x),abs(d.y))+q);d=clamp(d*z,-8.,8.)*e;vec3 A=.5*(rev(v+d*(1./3.-.5))+rev(v+d*(2./3.-.5)));c=A;}}
 // etalonaje calido, propio
 float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.08);c*=mix(vec3(1.035,1.005,.955),vec3(1.,1.,1.),uNoche*.6);c=mix(c,c*c*(3.-2.*c),.18);vec2 p=v-.5;c*=1.-dot(p,p)*.32;c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23))+uT)*43758.5)-.5)/255.;gl_FragColor=vec4(c,1.);}`);
  }
  tam(w: number, h: number) {
    for (const t of [this.esc, this.ao, this.ao2, this.c, ...this.b]) { t?.depthTexture?.dispose(); t?.dispose(); } const R = (a: number, b: number, o: any = {}) => new T.WebGLRenderTarget(Math.max(2, a | 0), Math.max(2, b | 0), { type: T.HalfFloatType, depthBuffer: false, minFilter: T.LinearFilter, ...o });
    const dt = new T.DepthTexture(w, h, T.UnsignedInt248Type); dt.format = T.DepthStencilFormat; this.esc = R(w, h, { depthBuffer: true, stencilBuffer: true, samples: this.op.msaa, depthTexture: dt }); this.ao = R(w / 2, h / 2, { type: T.UnsignedByteType }); this.ao2 = this.ao.clone(); this.c = R(w, h); this.b = [1, 2, 3, 4, 5, 6].map(i => R(w / 2 ** i, h / 2 ** i));
  }
  pasa(k: string, t: T.WebGLRenderTarget) { this.q.material = this.m[k]; this.r.setRenderTarget(t); this.r.render(this.q, this.cam); }
  dibuja(s: T.Scene, cam: T.PerspectiveCamera) {
    const u = this.u, r = this.r, o = this.op; r.setRenderTarget(this.esc); r.render(s, cam); r.shadowMap.autoUpdate = false;
    u.tD.value = this.esc.depthTexture; u.iP.value.copy(cam.projectionMatrixInverse); u.uP.value.copy(cam.projectionMatrix); u.iV.value.copy(cam.matrixWorld); u.uV.value.copy(cam.matrixWorldInverse); u.uCam.value.copy(cam.position);
    if (o.ao) { u.uR.value.set(this.ao.width, this.ao.height); this.pasa('ao', this.ao); u.tA.value = this.ao.texture; u.uDir.value.set(1.2 / this.ao.width, 0); this.pasa('blur', this.ao2); u.tA.value = this.ao2.texture; u.uDir.value.set(0, 1.2 / this.ao.height); this.pasa('blur', this.ao); u.tA.value = this.ao.texture; }
    u.uAO.value = +o.ao; u.uSSR.value = +o.ssr; u.uNie.value = +o.niebla; u.tE.value = this.esc.texture; this.pasa('comp', this.c);
    if (o.bloom) { let a = this.c; this.b.forEach((b, i) => { u.tB.value = a.texture; u.uR.value.set(a.width, a.height); u.uE.value = i ? 0 : this.exp; this.pasa('baja', b); a = b; }); const ac = r.autoClear; r.autoClear = false; for (let i = this.b.length - 1; i > 0; i--) { u.tB.value = this.b[i].texture; u.uR.value.set(this.b[i].width, this.b[i].height); this.pasa('sube', this.b[i - 1]); } r.autoClear = ac; }
    u.tE.value = this.c.texture; u.tB.value = this.b[0].texture; u.uBl.value = +o.bloom; u.uE.value = this.exp; u.uFx.value = +(o.msaa < 2); u.uR.value.set(this.c.width, this.c.height); this.pasa('fin', null); r.shadowMap.autoUpdate = true;
  }
}
/** Lluvia: trazos alrededor de la camara, movidos en el shader. */
export function hacerLluvia() {
  const n = 9000, p = new Float32Array(n * 6), e = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const a = Math.random(), b = Math.random(), c = Math.random(); p.set([a, b, c, a, b, c], i * 6); e[i * 2 + 1] = 1; } const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setAttribute('e', new T.BufferAttribute(e, 1));
  const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: U.uT, uLluvia: U.uLluvia, uNoche: U.uNoche }, vertexShader: `attribute float e;uniform float uT;varying float a;void main(){vec3 L=vec3(34.,18.,34.);vec3 q=position*L;q.y-=uT*(13.+position.x*4.);q.x+=uT*1.2;q=mod(q-cameraPosition,L)-L*.5+cameraPosition;q+=e*vec3(-.05,.62,0.);a=.32*(1.-e*.7)*smoothstep(17.,6.,distance(q,cameraPosition));if(q.y<0.)a=0.;gl_Position=projectionMatrix*viewMatrix*vec4(q,1.);}`, fragmentShader: 'varying float a;uniform float uLluvia,uNoche;void main(){gl_FragColor=vec4(mix(vec3(.62,.67,.72),vec3(.16,.16,.17),uNoche),a*uLluvia);}' });
  const l = new T.LineSegments(g, m); l.frustumCulled = false; l.renderOrder = 10; return l;
}
