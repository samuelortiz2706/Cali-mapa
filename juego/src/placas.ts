import * as T from 'three';
import { textura, liso } from './geo';
/** Letras propias de trazo parejo sobre una caja de 40x100, al estilo de las placas de transito. */
const L: Record<string, string> = {
  A: 'M2 100L16 3Q20 -3 24 3L38 100M8 66H32', B: 'M4 0V100H20Q37 100 37 74Q37 50 20 49H4M20 49Q34 48 34 25Q34 0 19 0H4', C: 'M37 26Q36 0 20 0Q3 0 3 28V72Q3 100 20 100Q36 100 37 74', D: 'M4 0V100H16Q37 100 37 68V32Q37 0 16 0Z', E: 'M36 0H4V100H36M4 49H30', F: 'M36 0H4V100M4 49H30', G: 'M37 26Q36 0 20 0Q3 0 3 28V72Q3 100 20 100Q37 100 37 74V54H22',
  H: 'M4 0V100M36 0V100M4 49H36', I: 'M20 0V100M8 0H32M8 100H32', J: 'M34 0V74Q34 100 18 100Q3 100 3 76', K: 'M4 0V100M36 0L5 58M15 42L37 100', L: 'M5 0V100H36', M: 'M3 100V0L20 58L37 0V100', N: 'M4 100V0L36 100V0', O: 'M20 0Q3 0 3 28V72Q3 100 20 100Q37 100 37 72V28Q37 0 20 0Z', P: 'M4 100V0H19Q37 0 37 28Q37 56 19 56H4', Q: 'M20 0Q3 0 3 28V72Q3 100 20 100Q37 100 37 72V28Q37 0 20 0ZM24 80L38 104', R: 'M4 100V0H19Q36 0 36 26Q36 52 19 52H4M19 52L37 100',
  S: 'M36 24Q35 0 20 0Q4 0 4 24Q4 42 20 49Q37 56 37 76Q37 100 20 100Q4 100 3 76', T: 'M2 0H38M20 0V100', U: 'M4 0V74Q4 100 20 100Q36 100 36 74V0', V: 'M2 0L20 98L38 0', W: 'M1 0L10 98L20 40L30 98L39 0', X: 'M3 0L37 100M37 0L3 100', Y: 'M2 0L20 50L38 0M20 50V100', Z: 'M4 0H36L4 100H37',
  0: 'M20 0Q4 0 4 28V72Q4 100 20 100Q36 100 36 72V28Q36 0 20 0Z', 1: 'M8 16L22 1V100', 2: 'M4 26Q4 0 20 0Q36 0 36 25Q36 42 22 62L4 100H37', 3: 'M4 20Q6 0 20 0Q35 0 35 24Q35 48 16 48Q37 49 37 74Q37 100 20 100Q4 100 3 78', 4: 'M28 100V0L3 70H38', 5: 'M35 0H7L5 45Q11 38 21 38Q37 38 37 68Q37 100 19 100Q4 100 3 79', 6: 'M34 18Q32 0 20 0Q4 0 4 34V70Q4 100 20 100Q37 100 37 70Q37 43 21 43Q4 43 4 68', 7: 'M4 0H37L16 100', 8: 'M20 48Q5 47 5 24Q5 0 20 0Q35 0 35 24Q35 47 20 48Q3 49 3 74Q3 100 20 100Q37 100 37 74Q37 49 20 48Z', 9: 'M36 32Q36 57 19 57Q3 57 3 30Q3 0 20 0Q36 0 36 30V66Q36 100 20 100Q8 100 6 82',
};
/** Escribe centrado en cx; devuelve nada. alto y paso en pixeles. */
export function letras(g: CanvasRenderingContext2D, t: string, cx: number, y: number, alto: number, ancho: number, paso: number, gr: number, esp = .55) {
  const w = [...t].map(c => c === ' ' ? paso * esp : paso), W = w.reduce((a, b) => a + b, 0) - (paso - ancho); let x = cx - W / 2; g.lineWidth = gr; g.lineCap = 'butt'; g.lineJoin = 'round';
  [...t].forEach((c, i) => { if (L[c]) { const p = new Path2D(); p.addPath(new Path2D(L[c]), new DOMMatrix([ancho / 40, 0, 0, alto / 100, x, y])); g.stroke(p); } x += w[i]; });
}
export function texPlaca(txt: string, moto = false, ciudad = 'CALI', blanca = false) {
  return textura(moto ? 704 : 990, moto ? 315 : 480, (g, w, h) => {
    const m = moto ? 12 : 16; g.fillStyle = blanca ? '#f1f1ec' : '#ffc400'; g.fillRect(0, 0, w, h); g.strokeStyle = g.fillStyle = '#0b0b0b'; g.lineWidth = moto ? 7 : 9; g.beginPath(); g.roundRect(m, m, w - 2 * m, h - 2 * m, moto ? 22 : 30); g.stroke();
    // sello en relieve apenas visible en la lamina
    g.globalAlpha = .10; g.lineWidth = 3; for (let i = 0; i < 8; i++) { g.beginPath(); g.arc(w * (.12 + i * .108), moto ? 34 : 46, moto ? 9 : 13, 0, 7); g.stroke(); } g.globalAlpha = 1;
    if (moto) { const al = 178, y = 44; letras(g, txt, w / 2, y, al, txt.length > 6 ? 78 : 92, txt.length > 6 ? 101 : 116, 21, .5); letras(g, ciudad, w / 2, 251, 34, 22, 42, 6.5); }
    else { letras(g, txt, w / 2, 78, 250, 108, 132, 29, .72); g.lineWidth = 5; g.beginPath(); g.arc(w / 2, 212, 23, 0, 7); g.stroke(); g.lineWidth = 6; g.beginPath(); for (const x of [-10, 0, 10]) { g.moveTo(w / 2 + x, 226); g.lineTo(w / 2 + x, 203); } g.moveTo(w / 2 - 12, 202); g.lineTo(w / 2 + 12, 202); g.stroke(); letras(g, ciudad, w / 2, 372, 62, 38, 64, 11); }
    g.fillStyle = '#6d5f33'; for (const [x, y] of [[.13, .1], [.87, .1], [.13, .9], [.87, .9]]) { g.beginPath(); g.roundRect(w * x - 20, h * y - 7, 40, 14, 7); g.fill(); }
  });
}
const usadas = new Set<string>(['MALOH']); let sem = 20270;
const az = () => { sem = (sem * 48271) % 2147483647; return sem / 2147483647; }, le = () => 'ABCDEFGHJKLMNPRSTUVWXYZ'[Math.floor(az() * 23)], nu = () => Math.floor(az() * 10);
/** Placa inventada con el formato real: carro ABC 123, moto ABC 12D. No se repite. */
export function placaNueva(moto = false): string { let t: string; do t = `${le()}${le()}${le()} ${nu()}${nu()}${moto ? 'ABCDEFGH'[Math.floor(az() * 8)] : nu()}`; while (usadas.has(t)); usadas.add(t); return t; }
/** Malla de la placa mirando a +z: carro 33x16 cm, moto 23,5x10,5 cm. */
export function hacerPlaca(txt: string, moto = false, blanca = false) { const w = moto ? .235 : .33, h = moto ? .105 : .16, q = new T.Mesh(new T.PlaneGeometry(w, h), liso('#ffffff', .42, 0, { map: texPlaca(txt, moto, 'CALI', blanca) })); q.receiveShadow = true; const b = new T.Mesh(new T.BoxGeometry(w + .008, h + .008, .004), liso('#17181a', .7)); b.position.z = -.003; const g = new T.Group(); g.add(q, b); g.name = 'placa'; return g; }
