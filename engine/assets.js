// ASSETS: load the owner's Blender library (characters, buildings, animations, props) from manifest.json.
// Characters are cloned per actor (own skeleton + own materials, recolourable), animations can come from the
// character itself or from shared animation packs (re-bound by bone name: Mixamo, Roblox R15, VRM, Rigify-ish names).
// Time is set explicitly per frame (actor.at(t, plan)), so every render is frame-exact.
import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';

const draco = new DRACOLoader().setDecoderPath(new URL('./vendor/jsm/libs/draco/', import.meta.url).href);
const loader = new GLTFLoader().setDRACOLoader(draco).setMeshoptDecoder(MeshoptDecoder);
const cache = new Map();
export const gltf = url => { if (!cache.has(url)) cache.set(url, loader.loadAsync(url)); return cache.get(url); };

// ---- bone names -> one canonical set (Mixamo names without prefix, lower case)
const ALIAS = {
  pelvis: 'hips', root: 'hips', lowertorso: 'hips', hip: 'hips', spine01: 'spine', spine02: 'spine1', spine03: 'spine2', chest: 'spine1', upperchest: 'spine2', uppertorso: 'spine2', abdomen: 'spine',
  neck01: 'neck', head01: 'head',
  leftupperarm: 'leftarm', leftlowerarm: 'leftforearm', leftclavicle: 'leftshoulder', upperarml: 'leftarm', lowerarml: 'leftforearm', forearml: 'leftforearm', handl: 'lefthand', claviclel: 'leftshoulder', shoulderl: 'leftshoulder',
  rightupperarm: 'rightarm', rightlowerarm: 'rightforearm', rightclavicle: 'rightshoulder', upperarmr: 'rightarm', lowerarmr: 'rightforearm', forearmr: 'rightforearm', handr: 'righthand', clavicler: 'rightshoulder', shoulderr: 'rightshoulder',
  leftupperleg: 'leftupleg', leftlowerleg: 'leftleg', leftthigh: 'leftupleg', leftcalf: 'leftleg', leftshin: 'leftleg', thighl: 'leftupleg', calfl: 'leftleg', shinl: 'leftleg', footl: 'leftfoot', toel: 'lefttoebase', lefttoes: 'lefttoebase', lefttoe: 'lefttoebase',
  rightupperleg: 'rightupleg', rightlowerleg: 'rightleg', rightthigh: 'rightupleg', rightcalf: 'rightleg', rightshin: 'rightleg', thighr: 'rightupleg', calfr: 'rightleg', shinr: 'rightleg', footr: 'rightfoot', toer: 'righttoebase', righttoes: 'righttoebase', righttoe: 'righttoebase',
};
export function canon(name) {
  let s = String(name).replace(/^mixamorig\d*[:_]?/i, '').replace(/^(armature|bip01|def|org|j_bip_c|j_bip_l|j_bip_r)[\s_.:-]*/i, '').replace(/[\s_.:-]/g, '').toLowerCase();
  return ALIAS[s] || s;
}

export class Assets {
  constructor(base = 'assets/') { this.base = base.endsWith('/') ? base : base + '/'; }
  async init() {
    this.M = await (await fetch(this.base + 'manifest.json')).json(); this.byId = {};
    for (const k of ['characters', 'buildings', 'animations', 'props', 'hair']) for (const e of this.M[k] || []) this.byId[e.id] = { ...e, kind: k };
    this.byName = {}; for (const e of this.M.characters || []) if (e.meta && e.meta.name) this.byName[e.meta.name.toLowerCase()] = e.id;   // 'Inox' works like 'inox', 'Leo' like 'character_005'
    return this;
  }
  get(id) { const e = this.byId[id] || this.byId[this.byName[String(id).toLowerCase()]]; if (!e) throw new Error('asset not found: ' + id); return e; }
  url(e) { return this.base + e.file; }
  list(kind, filter = () => true) { return (this.M[kind] || []).filter(filter); }
  /** names: only these moves (file ids, 'idle' is always added); nothing = every move of every pack */
  async sharedClips(names) {
    const out = [], L = (this.M.animations || []).filter(e => !names || e.id === 'idle' || names.includes(e.id));
    if (names) for (const n of names) if (!this.byId[n]) console.warn('no move called ' + n);
    await Promise.all(L.map(async (e, i) => { const g = await gltf(this.url(e)); out[i] = g.animations.map(c => { if (g.animations.length === 1) c.name = e.id; g.scene.traverse(n => { if (canon(n.name) === 'hips' && n.name !== 'Root') c.hipsRest = n.position.clone(); }); return c; }); }));
    return out.flat();
  }
}

// rename tracks to this skeleton's bones; hips position becomes an offset from the target's rest position
export function retarget(clip, bones, rest) {
  const tracks = [];
  for (const tr of clip.tracks) {
    const k = tr.name.lastIndexOf('.'), node = tr.name.slice(0, k), prop = tr.name.slice(k + 1), b = bones[canon(node)];
    if (!b) continue;
    const t2 = tr.clone(); t2.name = b.name + '.' + prop;
    if (prop === 'position') {
      if (canon(node) !== 'hips') continue;
      const v = t2.values, r = rest[b.name], h = clip.hipsRest, v0 = h ? [h.x, h.y, h.z] : [v[0], v[1], v[2]];   // measured from the rest pose, so sitting and lying down stay low
      for (let i = 0; i < v.length; i += 3) { v[i] = r.x + (v[i] - v0[0]); v[i + 1] = r.y + (v[i + 1] - v0[1]); v[i + 2] = r.z + (v[i + 2] - v0[2]); }
    }
    if (prop === 'scale') continue;
    tracks.push(t2);
  }
  return new T.AnimationClip(clip.name, clip.duration, tracks);
}

function recolor(root, colors) {
  const keys = Object.keys(colors);
  root.traverse(m => {
    if (!m.isMesh) return;
    for (const mt of Array.isArray(m.material) ? m.material : [m.material]) {
      const nm = (mt.name || '').toLowerCase(), k = keys.find(k => nm.includes(k.toLowerCase()));
      if (k) mt.color.set(colors[k]);
    }
  });
}

export class Actor {
  constructor(group, model, mixer, clips, bones) {
    Object.assign(this, { group, model, mixer, clips, bones }); this.actions = {};
    for (const [n, c] of Object.entries(clips)) { const a = mixer.clipAction(c); a.play(); a.setEffectiveWeight(0); this.actions[n] = a; }
  }
  has(name) { return !!this.actions[name]; }
  /** plan: [{clip, t0, t1, speed=1, offset=0, loop=true, fade=.25}] - segments may overlap to crossfade. Falls back to 'idle'. */
  at(t, plan = []) {
    const W = {};
    for (const s of plan) {
      if (!this.actions[s.clip] || t < s.t0 - 1e-6 || t > (s.t1 ?? 1e9)) continue;
      const f = s.fade ?? .25, wIn = f ? Math.min(1, (t - s.t0) / f) : 1, wOut = f && s.t1 != null ? Math.min(1, (s.t1 - t) / f) : 1, w = Math.max(0, Math.min(wIn, wOut));
      const a = this.actions[s.clip], d = a.getClip().duration || 1, lt = (t - s.t0) * (s.speed ?? 1) + (s.offset || 0);
      a.time = s.loop === false ? Math.min(lt, d - 1e-3) : ((lt % d) + d) % d; W[s.clip] = Math.max(W[s.clip] || 0, w);
    }
    let sum = Object.values(W).reduce((a, b) => a + b, 0);
    if (sum < 1 && this.actions.idle) { const a = this.actions.idle, d = a.getClip().duration; if (!(W.idle > 0)) a.time = t % d; W.idle = (W.idle || 0) + (1 - sum); sum = 1; }
    for (const [n, a] of Object.entries(this.actions)) a.setEffectiveWeight(sum ? (W[n] || 0) / Math.max(sum, 1) : 0);
    this.mixer.update(0);
  }
}

/** o: {colors: {shirt:'#f00', pants:..., hair:..., skin:...}, height: metres, shared: true, clips: ['walk', 'talk'] (moves to load, default all)} */
export async function makeCharacter(A, id, o = {}) {
  const e = A.get(id), g = await gltf(A.url(e)), model = skClone(g.scene);
  model.traverse(m => { if (m.isMesh) { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; m.material = Array.isArray(m.material) ? m.material.map(x => x.clone()) : m.material.clone(); } });
  if (o.colors) recolor(model, o.colors);
  const group = new T.Group(); group.add(model);
  if (e.rig === 'r15') { const k = (o.height || 1.75) / e.height; model.scale.setScalar(k); model.position.y = -e.floor * k; }   // body height without the hair, so everybody really has the same height
  else if (o.height) { const bb = new T.Box3().setFromObject(model); model.scale.multiplyScalar(o.height / (bb.max.y - bb.min.y)); }
  const bones = {}, rest = {}; model.traverse(n => { if (n.isBone) { bones[canon(n.name)] = n; rest[n.name] = n.position.clone(); } });
  const clips = {};
  if (o.shared !== false) for (const c of await A.sharedClips(o.clips)) clips[c.name] = retarget(c, bones, rest);
  for (const c of g.animations) clips[c.name] = retarget(c, bones, rest);
  return new Actor(group, model, new T.AnimationMixer(model), clips, bones);
}

/** buildings / props: a plain clone; .parts = named moving pieces (door, gate, window...) */
export async function makeBuilding(A, id) {
  const e = A.get(id), g = await gltf(A.url(e)), root = g.scene.clone(true), parts = {};
  root.traverse(n => { if (n.isMesh) { n.castShadow = n.receiveShadow = true; } const k = (n.name || '').toLowerCase(); if (/door|gate|window|shutter|garage|lid|drawer/.test(k)) parts[k] = n; });
  return { root, parts, entry: e };
}

/** height of the floor under a place, so feet never sink or float. grounds = array of building roots; from = start height (use a small number under roofs) */
const _ray = new T.Raycaster(), _down = new T.Vector3(0, -1, 0);
export function floorAt(grounds, x, z, from = 2.2) {
  _ray.set(new T.Vector3(x, from, z), _down); _ray.far = from + 1; const h = _ray.intersectObjects(grounds, true).find(q => q.face && q.face.normal.y > .5);
  return h ? h.point.y : 0;
}
