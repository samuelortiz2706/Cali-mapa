// Lectura de GLB sin comprimir: devuelve las piezas ya en ejes del juego (+x adelante, +y arriba, +z derecha), en metros.
import fs from 'fs';
const TI = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const mul = (a, b) => { const o = new Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
const local = n => { if (n.matrix) return n.matrix; const [x, y, z, w] = n.rotation ?? [0, 0, 0, 1], [a, b, c] = n.scale ?? [1, 1, 1], [p, q, r] = n.translation ?? [0, 0, 0]; return [(1 - 2 * (y * y + z * z)) * a, 2 * (x * y + z * w) * a, 2 * (x * z - y * w) * a, 0, 2 * (x * y - z * w) * b, (1 - 2 * (x * x + z * z)) * b, 2 * (y * z + x * w) * b, 0, 2 * (x * z + y * w) * c, 2 * (y * z - x * w) * c, (1 - 2 * (x * x + y * y)) * c, 0, p, q, r, 1]; };
/** ejes: [adelante, arriba, derecha] como vectores del archivo; esc: metros por unidad; org: origen en el juego. */
export function leer(ruta, ejes, esc, org = [0, 0, 0]) {
  const d = fs.readFileSync(ruta), nj = d.readUInt32LE(12), J = JSON.parse(d.toString('utf8', 20, 20 + nj)), B = 20 + nj + 8, P = [];
  const acc = i => { const a = J.accessors[i], v = J.bufferViews[a.bufferView], T = TI[a.componentType], n = NC[a.type], st = v.byteStride ?? n * T.BYTES_PER_ELEMENT, o = new T(a.count * n), b = B + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), g = { 1: 'readUInt8', 2: 'readUInt16LE', 4: T === Float32Array ? 'readFloatLE' : 'readUInt32LE' }[T.BYTES_PER_ELEMENT]; for (let k = 0; k < a.count; k++) for (let c = 0; c < n; c++) o[k * n + c] = d[g](b + k * st + c * T.BYTES_PER_ELEMENT); return o; };
  const ve = (i, M) => { const n = J.nodes[i], W = mul(M, local(n)); if (n.mesh != null) for (const p of J.meshes[n.mesh].primitives) { if ((p.mode ?? 4) !== 4) continue; // solo triangulos
    const q = acc(p.attributes.POSITION), nn = p.attributes.NORMAL != null ? acc(p.attributes.NORMAL) : null, uv = p.attributes.TEXCOORD_0 != null ? acc(p.attributes.TEXCOORD_0) : null, N = q.length / 3, pos = new Float32Array(N * 3), nor = new Float32Array(N * 3), [a, b, c, , e, f, g, , h, k, l] = W, det = a * (f * l - g * k) - e * (b * l - c * k) + h * (b * g - c * f);
    const co = [f * l - g * k, g * h - e * l, e * k - f * h, c * k - b * l, a * l - c * h, b * h - a * k, b * g - c * f, c * e - a * g, a * f - b * e].map(v => v * Math.sign(det));
    for (let t = 0; t < N; t++) { const x = q[t * 3], y = q[t * 3 + 1], z = q[t * 3 + 2], w = [a * x + e * y + h * z + W[12], b * x + f * y + k * z + W[13], c * x + g * y + l * z + W[14]]; for (let r = 0; r < 3; r++) pos[t * 3 + r] = (w[0] * ejes[r][0] + w[1] * ejes[r][1] + w[2] * ejes[r][2]) * esc + org[r]; if (nn) { const x = nn[t * 3], y = nn[t * 3 + 1], z = nn[t * 3 + 2], m = [co[0] * x + co[3] * y + co[6] * z, co[1] * x + co[4] * y + co[7] * z, co[2] * x + co[5] * y + co[8] * z], L = Math.hypot(...m) || 1; for (let r = 0; r < 3; r++) nor[t * 3 + r] = (m[0] * ejes[r][0] + m[1] * ejes[r][1] + m[2] * ejes[r][2]) / L; } }
    const I = p.indices != null ? Uint32Array.from(acc(p.indices)) : Uint32Array.from({ length: N }, (_, i) => i); if (det < 0) for (let t = 0; t < I.length; t += 3) { const s = I[t]; I[t] = I[t + 1]; I[t + 1] = s; }
    P.push({ nodo: n.name, id: i, mat: J.materials[p.material].name, base: J.materials[p.material].pbrMetallicRoughness?.baseColorFactor ?? [1, 1, 1, 1], pos, nor: nn ? nor : null, uv, I }); } for (const h of n.children ?? []) ve(h, W); };
  for (const r of J.scenes[J.scene ?? 0].nodes) ve(r, [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); return P;
}
export const caja = (p, f) => { const b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; const ve = i => { for (let r = 0; r < 3; r++) { b[r] = Math.min(b[r], p.pos[i * 3 + r]); b[r + 3] = Math.max(b[r + 3], p.pos[i * 3 + r]); } }; if (f) f.forEach(ve); else p.I.forEach(ve); return b; };
/** Trozos sueltos de una pieza: listas de triangulos unidos por vertices en el mismo punto. */
export function trozos(p) {
  const N = p.pos.length / 3, pa = new Int32Array(N).map((_, i) => i), m = new Map(), ra = i => { while (pa[i] !== i) i = pa[i] = pa[pa[i]]; return i; };
  for (let i = 0; i < N; i++) { const k = [0, 1, 2].map(r => Math.round(p.pos[i * 3 + r] * 2e4)).join(); const j = m.get(k); if (j === undefined) m.set(k, i); else pa[ra(i)] = ra(j); }
  for (let t = 0; t < p.I.length; t += 3) { const a = ra(p.I[t]); pa[ra(p.I[t + 1])] = a; pa[ra(p.I[t + 2])] = a; }
  const g = new Map(); for (let t = 0; t < p.I.length; t += 3) { const a = ra(p.I[t]); (g.get(a) ?? g.set(a, []).get(a)).push(p.I[t], p.I[t + 1], p.I[t + 2]); } return [...g.values()];
}
