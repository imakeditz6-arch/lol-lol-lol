// tiny GLB reader for single/multi-mesh files with POSITION, NORMAL, COLOR_0, TEXCOORD_0, indices (no textures needed)
import * as T from './vendor/three.module.js';
const CT = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array }, NC = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
export async function loadGLB(url) {
  const buf = await (await fetch(url)).arrayBuffer(), dv = new DataView(buf), jl = dv.getUint32(12, true), J = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, jl))), bo = 20 + jl + 8;
  const acc = i => { const a = J.accessors[i], bv = J.bufferViews[a.bufferView], n = NC[a.type], C = CT[a.componentType], off = bo + (bv.byteOffset || 0) + (a.byteOffset || 0), st = bv.byteStride || 0, es = C.BYTES_PER_ELEMENT * n;
    let arr; if (!st || st === es) arr = new C(buf.slice(off, off + a.count * es)); else { arr = new C(a.count * n); const src = new DataView(buf); for (let k = 0; k < a.count; k++) for (let j = 0; j < n; j++) arr[k * n + j] = new C(buf.slice(off + k * st + j * C.BYTES_PER_ELEMENT, off + k * st + (j + 1) * C.BYTES_PER_ELEMENT))[0]; }
    if (a.normalized && C !== Float32Array) { const f = new Float32Array(arr.length), mx = C === Uint8Array ? 255 : C === Uint16Array ? 65535 : 1; for (let k = 0; k < arr.length; k++) f[k] = arr[k] / mx; arr = f; } return { arr, n }; };
  const out = new T.Group();
  for (const m of J.meshes) for (const p of m.primitives) { const g = new T.BufferGeometry(), A = p.attributes;
    const P = acc(A.POSITION); g.setAttribute('position', new T.BufferAttribute(P.arr, 3));
    if (A.NORMAL !== undefined) g.setAttribute('normal', new T.BufferAttribute(acc(A.NORMAL).arr, 3));
    if (A.COLOR_0 !== undefined) { const c = acc(A.COLOR_0); let rgb = c.arr; if (c.n === 4) { rgb = new Float32Array(c.arr.length / 4 * 3); for (let k = 0; k < rgb.length / 3; k++) for (let j = 0; j < 3; j++) rgb[k * 3 + j] = c.arr[k * 4 + j]; } g.setAttribute('color', new T.BufferAttribute(rgb, 3)); }
    if (A.TEXCOORD_0 !== undefined) g.setAttribute('uv', new T.BufferAttribute(acc(A.TEXCOORD_0).arr, 2));
    if (p.indices !== undefined) g.setIndex(new T.BufferAttribute(acc(p.indices).arr, 1));
    if (!g.attributes.normal) g.computeVertexNormals();
    out.add(new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: !!g.attributes.color, side: T.DoubleSide, roughness: .7 }))); }
  return out;
}
