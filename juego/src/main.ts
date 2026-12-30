import * as T from 'three';
import { CSM } from 'three/addons/csm/CSM.js';
import { U, cargarTexturas, pintaInteriores, sombra } from './material';
import { Cielo, LUZ, hacerCerros } from './cielo';
import { D, trozo, materiales, puentes, type Trozo } from './mundo';
import { Props } from './props';
import { Niveles } from './lod';
import { Hierba } from './hierba';
import { extras, Lejos } from './extras';
import { hacerMuestra } from './muestra';
import { Post, hacerLluvia } from './post';
const $ = (i: string) => document.getElementById(i), H = new URLSearchParams(location.hash.slice(1));
const NIV: any = { Baja: { esc: .7, dist: 500, lod: [40, 120], pasto: 0, som: 0, arb: .45, ao: 0, ssr: 0, bloom: 0, msaa: 0 }, Media: { esc: .85, dist: 800, lod: [75, 200], pasto: 30, som: 1024, arb: .7, ao: 1, ssr: 0, bloom: 1, msaa: 0 }, Alta: { esc: 1, dist: 1100, lod: [110, 280], pasto: 48, som: 2048, arb: 1, ao: 1, ssr: 1, bloom: 1, msaa: 0 }, Ultra: { esc: 1, dist: 1800, lod: [170, 450], pasto: 70, som: 4096, arb: 1.6, ao: 1, ssr: 1, bloom: 1, msaa: 4 } };
export const op: any = { cal: H.get('q') ?? 'Alta', ...NIV[H.get('q') ?? 'Alta'], dinamica: H.has('p') ? 0 : 1, niebla: 1 };
const r = new T.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' }); document.body.prepend(r.domElement); r.info.autoReset = false; r.toneMapping = T.NoToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
const esc = new T.Scene(), cam = new T.PerspectiveCamera(62, 1, .3, 32000); cam.rotation.order = 'YXZ';
const csm = new CSM({ maxFar: 420, cascades: 3, mode: 'practical', parent: esc, shadowMapSize: op.som || 512, lightDirection: new T.Vector3(-1, -1, -1).normalize(), camera: cam, lightIntensity: 3, lightMargin: 160 } as any); csm.fade = true; sombra.prepara = m => csm.setupMaterial(m);
for (const [i, l] of csm.lights.entries()) { l.shadow.normalBias = [.05, .12, .3][i]; l.shadow.bias = -.0002; l.castShadow = op.som > 0; }
const cielo = new Cielo(r), post = new Post(r), hemi = new T.HemisphereLight(0x9fb6d8, 0x5a4a38, 0); esc.add(cielo.domo, hemi);
let hora = +(H.get('h') ?? 15.5), llueve = +(H.get('ll') ?? 0), corre = 1, w = 0, h = 0, din = 1;
export const estado = { get hora() { return hora; }, set hora(v) { hora = (v + 24) % 24; luz(true); }, get lluvia() { return llueve; }, set lluvia(v) { llueve = v; } };
let ultH = -9, ultG = -9;
function luz(f = false) {
  cielo.hora(hora); const g = LUZ.uGris.value; if (f || Math.abs(hora - ultH) > .02 || Math.abs(g - ultG) > .03) { ultH = hora; ultG = g; cielo.hornea(esc); }
  const y = LUZ.uSol.value.y, dia = T.MathUtils.smoothstep(y, -.03, .22), sol = y > -.02; U.uNoche.value = 1 - T.MathUtils.smoothstep(y, -.06, .12); const c = new T.Color().setRGB(1, .55 + .39 * dia, .28 + .56 * dia), k = sol ? 4.6 * T.MathUtils.smoothstep(y, -.02, .25) * (1 - g * .93) : .16 * (1 - g * .7);
  csm.lightDirection.copy(sol ? LUZ.uSol.value : LUZ.uLuna.value).multiplyScalar(-1); for (const l of csm.lights) { l.color.copy(sol ? c : c.setRGB(.55, .68, 1)); l.intensity = k; } hemi.intensity = .30 * U.uNoche.value; esc.environmentIntensity = 1; post.exp = T.MathUtils.lerp(.82, 1.55, U.uNoche.value) * (1 + .25 * g);
}
function tam() { w = innerWidth; h = innerHeight; const s = op.esc * din * Math.min(devicePixelRatio, 1.5); r.setPixelRatio(1); r.setSize(Math.round(w * s), Math.round(h * s), false); r.domElement.style.cssText = `width:${w}px;height:${h}px`; Object.assign(post.op, { ao: !!op.ao, ssr: !!op.ssr, bloom: !!op.bloom, niebla: !!op.niebla, msaa: op.msaa }); post.tam(r.domElement.width, r.domElement.height); cam.aspect = w / h; cam.updateProjectionMatrix(); csm.updateFrustums(); if (props) props.dist = op.arb; niv.dist = op.lod; hierba && (hierba.radio = op.pasto); }
let props: Props = null, hierba: Hierba, lejos: Lejos; const niv = new Niveles(); const vivos = new Map<string, Trozo>(), claves = Object.keys(D.ch).map(k => { const [i, j] = k.split(',').map(Number); return { k, x: (i + .5) * D.t, y: (j + .5) * D.t }; });
function chunks(ms: number) { // carga lo cercano primero, libera lo lejano
  const px = cam.position.x, py = -cam.position.z, t = performance.now(), l = claves.map(c => ({ c, d: Math.hypot(c.x - px, c.y - py) })).sort((a, b) => a.d - b.d); let falta = 0;
  for (const { c, d } of l) { if (d < op.dist && !vivos.has(c.k)) { if (performance.now() - t < ms) { const q = trozo(c.k); vivos.set(c.k, q); esc.add(q.g); niv.alta(c.k); lejos.suc.add(c.k); } else falta++; } else if (d > op.dist + 250 && vivos.has(c.k)) { niv.baja(c.k); vivos.get(c.k).libera(); vivos.delete(c.k); lejos.suc.add(c.k); } } lejos.paso(); return falta;
}
const busca = (n: string) => D.neg.find((q: any) => q[0] === n), VIAJES: (() => number[])[] = [() => [0, 0, 160, 3180], ...['Unicentro Cali', 'Jardín Plaza', 'Pontificia Universidad Javeriana', 'Universidad Icesi', 'El Parque'].map(n => () => busca(n))];
const tecla: Record<string, boolean> = {}; let pausa = false;
const ir = (n: number) => { const p = VIAJES[n]?.(); if (p) { cam.position.set(p[2], 40, -p[3] + 90); cam.rotation.set(-.3, 0, 0); } };
addEventListener('keydown', e => { tecla[e.code] = true; if (e.code === 'F3') { e.preventDefault(); $('f3').style.display = $('f3').style.display === 'block' ? 'none' : 'block'; } if (/^Digit[1-6]$/.test(e.code)) ir(+e.code[5] - 1); if (e.code === 'KeyT') estado.hora = hora + 1; if (e.code === 'KeyL') llueve = +!llueve; if (e.code === 'KeyP') menu(!pausa); }); addEventListener('keyup', e => tecla[e.code] = false); addEventListener('blur', () => { for (const k in tecla) tecla[k] = false; });
r.domElement.onclick = () => r.domElement.requestPointerLock(); document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && !H.has('p')) menu(true); }); addEventListener('mousemove', e => { if (document.pointerLockElement) { cam.rotation.y -= e.movementX * .0022; cam.rotation.x = Math.max(-1.5, Math.min(1.5, cam.rotation.x - e.movementY * .0022)); } });
function menu(v: boolean) { pausa = v; $('menu').classList.toggle('v', v); if (v) document.exitPointerLock(); }
function pinta() {
  const c = $('cal'); c.innerHTML = '<h3>Gráficos</h3>'; const n = document.createElement('p'); for (const k in NIV) { const b = document.createElement('button'); b.textContent = k; b.className = k === op.cal ? 's' : ''; b.onclick = () => { Object.assign(op, NIV[k], { cal: k }); aplica(); }; n.append(b, ' '); } c.append(n);
  for (const [k, t, on] of [['som', 'Sombras', 2048], ['ao', 'Oclusión ambiental', 1], ['ssr', 'Reflejos en el piso mojado', 1], ['bloom', 'Resplandor', 1], ['niebla', 'Bruma', 1], ['msaa', 'Suavizado de bordes', 4], ['dinamica', 'Resolución dinámica', 1]] as any) { const l = document.createElement('label'), i = document.createElement('input'); i.type = 'checkbox'; i.checked = !!op[k]; i.onchange = () => { op[k] = i.checked ? on : 0; aplica(); }; l.append(t, i); c.append(l); }
  $('ctl').innerHTML = '<h3>Controles</h3><p>Clic: mirar con el mouse</p><p>W A S D: volar · Espacio y C: subir y bajar</p><p>Shift: más rápido · 1 a 6: ir a un lugar</p><p>T: avanzar una hora · L: lluvia</p><p>F3: FPS y triángulos · P: pausa</p>';
}
function aplica() { din = 1; for (const l of csm.lights) { l.castShadow = op.som > 0; if (op.som && l.shadow.mapSize.x !== op.som) { l.shadow.mapSize.set(op.som, op.som); l.shadow.map?.dispose(); l.shadow.map = null; } } tam(); props?.actualiza(cam, true); pinta(); }
$('seguir').onclick = () => { menu(false); r.domElement.requestPointerLock(); };
let tCalle = 0; function calle() { const x = cam.position.x, y = -cam.position.z; let b = 1e9, n = ''; for (const v of D.via) { if (!v[0]) continue; const p = v[3]; for (let i = 0; i + 3 < p.length; i += 2) { const dx = p[i + 2] - p[i], dy = p[i + 3] - p[i + 1], t = Math.max(0, Math.min(1, ((x - p[i]) * dx + (y - p[i + 1]) * dy) / (dx * dx + dy * dy || 1))), d = Math.hypot(p[i] + dx * t - x, p[i + 1] + dy * t - y) - v[2] / 2; if (d < b) { b = d; n = v[0]; } } } $('lugar').innerHTML = b < 80 ? `<b></b>` : ''; if (b < 80) $('lugar').firstChild.textContent = n; }
const lluvia = hacerLluvia(); let ta = 0, acF = 0, nF = 0, fps = 0; const extra: ((dt: number) => void)[] = [];
const medida = [0, 0, 0, 0, 0]; let falta = 0; const vel = new T.Vector3();
function cuadro(t: number) {
  requestAnimationFrame(cuadro); const dt = Math.min(.1, (t - ta) / 1000); ta = t; if (pausa) return; U.uT.value += dt;
  const v = (tecla.ShiftLeft ? 90 : 16) , q = new T.Vector3(+!!tecla.KeyD - +!!tecla.KeyA, 0, +!!tecla.KeyS - +!!tecla.KeyW).applyEuler(cam.rotation); q.y += +!!tecla.Space - +!!tecla.KeyC; vel.lerp(q.multiplyScalar(v), 1 - Math.exp(-dt * 8)); cam.position.addScaledVector(vel, dt); cam.position.y = Math.max(.6, cam.position.y); cam.updateMatrixWorld();
  U.uLluvia.value += (llueve - U.uLluvia.value) * Math.min(1, dt * .8); U.uMojado.value += (llueve - U.uMojado.value) * Math.min(1, dt * (llueve ? .35 : .05)); LUZ.uGris.value += (llueve - LUZ.uGris.value) * Math.min(1, dt * .6); lluvia.visible = U.uLluvia.value > .02;
  for (const f of [...extra]) f(dt); luz(); const m0 = performance.now(); falta = chunks(4); const m1 = performance.now(); falta += niv.paso(cam.position, vivos, 3.5); const m2 = performance.now(); falta += hierba.paso(cam.position); const m3 = performance.now(); props.actualiza(cam); const m4 = performance.now(); const no = U.uNoche.value; props.charcos.visible = no > .05; for (const l of props.luces) l.intensity = no * 40; if (op.som) csm.update(); r.info.reset(); post.dibuja(esc, cam); medida[0] = m1 - m0; medida[1] = m2 - m1; medida[2] = m3 - m2; medida[3] = m4 - m3; medida[4] = performance.now() - m4;
  acF += dt; nF++; if (acF > .5) { fps = nF / acF; acF = nF = 0; if (op.dinamica && !document.hidden) { const a = din; if (fps < 50) din = Math.max(.6, din - .08); else if (fps > 58 && din < 1) din = Math.min(1, din + .04); if (a !== din) tam(); } $('f3').textContent = `${fps.toFixed(0)} FPS   ${(1000 / fps).toFixed(1)} ms\n${(r.info.render.triangles / 1e6).toFixed(2)} M triángulos (con sombras)\n${r.info.render.calls} dibujos\n${r.domElement.width}×${r.domElement.height}  ${op.cal}\n${vivos.size} zonas  ${r.info.memory.geometries} mallas\n${cam.position.x.toFixed(0)}, ${(-cam.position.z).toFixed(0)}  ${Math.floor(hora)}:${String(Math.floor(hora % 1 * 60)).padStart(2, '0')}`; if ((tCalle ^= 1)) calle(); }
}
async function arranca() {
  const b = $('barra'), p = $('paso'), di = async (t: string, f: number) => { p.textContent = t; b.style.width = f * 100 + '%'; await new Promise(q => setTimeout(q, 0)); };
  await di('Cargando texturas', .05); await cargarTexturas(r.capabilities.getMaxAnisotropy() >= 8 ? 8 : 4, f => b.style.width = 5 + f * 35 + '%'); await di('Sembrando árboles y postes', .42); pintaInteriores(r); materiales(); props = new Props(); const mu = hacerMuestra(esc, () => hora); extra.push(mu.paso); (window as any).muestra = mu; hierba = new Hierba(); lejos = new Lejos(vivos); esc.add(hierba.g, niv.g, lejos.g, extras(), props.g, puentes(), hacerCerros(), lluvia);
  if (H.has('p')) { const a = H.get('p').split(',').map(Number); cam.position.set(a[0], a[2], -a[1]); cam.rotation.set(a[4] ?? 0, a[3] ?? 0, 0); $('cred').style.zIndex = '1'; } else { cam.position.set(351.2, 1.9, -3399.5); cam.rotation.set(.03, -.42, 0); }
  U.uLluvia.value = U.uMojado.value = LUZ.uGris.value = llueve; tam(); luz(true); let f = 1, t0 = 0; while ((f = chunks(60))) { t0 ||= f; await di('Levantando el barrio', .5 + .3 * (1 - f / t0)); } t0 = 0; while ((f = niv.paso(cam.position, vivos, 80))) { t0 ||= f; await di('Detallando las fachadas', .8 + .19 * (1 - f / t0)); } hierba.paso(cam.position, 99); await di('Preparando la luz', .99); props.actualiza(cam, true); r.setRenderTarget(post.esc);
  // los vehiculos se compilan aparte: el juego arranca y ellos aparecen en cuanto estan listos
  const veh: T.Mesh[] = [], mun: T.Object3D[] = [], gv = new Set<T.Object3D>([...mu.carros, ...mu.motos, mu.p].map((q: any) => q.g)); for (const c of esc.children) if (gv.has(c)) c.traverse(o => { if ((o as any).material && o.visible) veh.push(o as T.Mesh); }); else c.traverse(o => mun.push(o));
  const lista = (l: T.Object3D[]) => ({ traverse: (f: any) => l.forEach(f), traverseVisible() { } }) as any; const cm = r.compileAsync(lista(mun), cam, esc); for (const o of veh) o.visible = false; r.setRenderTarget(null); await cm;
  let nc = 0; const cv = () => { if (++nc !== 25) return; extra.splice(extra.indexOf(cv), 1); r.setRenderTarget(post.esc); r.compileAsync(lista(veh), cam, esc).then(() => { for (const o of veh) o.visible = true; (window as any).juego.veh = true; }); r.setRenderTarget(null); }; extra.push(cv);
  pinta(); (window as any).juego = { estado, cam, esc, op, r, post, props, vivos, niv, hierba, lejos, medida, D, ir, menu, get fps() { return fps; }, get falta() { return falta; }, tam, csm, extra, T, listo: true }; requestAnimationFrame(q => { ta = q; cuadro(q); }); $('carga').style.opacity = '0'; setTimeout(() => $('carga').remove(), 600);
}
addEventListener('resize', () => { if (props) tam(); }); arranca().catch(e => { $('paso').textContent = 'Error: ' + e.message; console.error(e); });
