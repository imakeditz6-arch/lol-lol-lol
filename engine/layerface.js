// LAYER FACE: a living face for one character, made of see-through layers cut from the owner's own art (assets/faces/<name>/layers.json).
// The face is painted into the character's own head texture, so hair, skin and light stay the same.
//   const F = await attachFace(A, actor, 'Inox');   F.draw({ eyes, brows, mouth, look: [x, y], blink: 0..1, blush, blushHeavy, tears, sweat, dark });
//   eyes  Open Sleepy Angry Happy Closed Heart Star Cry Shock      brows  Normal Angry Sad Up None
//   mouth Neutral Talk Open O Grin Small Cat Smile Sad Shout Smirk Wobble  +  Laugh Teeth Frown Yell BigSmirk Wave Happy Annoyed Oh SmallO Speak Line Scream Cry Pout SideTalk Evil Fang Flat Mumble
import * as T from 'three';
const img = src => new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error('no picture ' + src)); i.src = src; });
const sets = new Map();
export function loadLayers(dir) {
  if (!sets.has(dir)) sets.set(dir, (async () => { const J = await (await fetch(dir + 'layers.json')).json(), P = {}; await Promise.all(Object.keys(J.layers).map(async n => { P[n] = await img(dir + n + '.png'); })); return { J, P }; })());
  return sets.get(dir);
}
const STEP = [[.12, 'Open'], [.34, 'Blink1'], [.58, 'Blink2'], [.79, 'Blink3'], [.94, 'Blink4'], [9, 'Closed']];
export async function attachFace(A, actor, name, o = {}) {
  const { J, P } = await loadLayers(A.base + (((A.M.faces || []).find(f => f.name.toLowerCase() === name.toLowerCase()) || {}).folder || 'faces/' + name.toLowerCase() + '/')), L = J.layers; let head; actor.model.traverse(m => { if (m.isMesh && /head/i.test(m.name + ' ' + m.material.name)) head = m; }); if (!head) throw new Error('no head: ' + name);
  const old = head.material.map, H = o.size || 2048, cv = document.createElement('canvas'); cv.width = H * 2; cv.height = H; const g = cv.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(old.image, 0, 0, H * 2, H);
  // skin colour: a corner of the face half, where nothing is painted
  const px = g.getImageData(H + H * .5 | 0, H * .68 | 0, 1, 1).data, skin = `rgb(${px[0]},${px[1]},${px[2]})`, tmp = document.createElement('canvas'); tmp.width = tmp.height = H; const tg = tmp.getContext('2d');
  const tex = new T.CanvasTexture(cv); tex.colorSpace = old.colorSpace; tex.flipY = old.flipY; tex.wrapS = old.wrapS; tex.wrapT = old.wrapT; tex.anisotropy = 8; head.material.map = tex;
  // anime skin: a little own light, so the colour of the ground does not stain the face
  head.material.color.set(o.tint || '#ead9d2'); head.material.emissive.set('#ffffff'); head.material.emissiveMap = tex; head.material.emissiveIntensity = o.glow ?? .16; head.material.needsUpdate = true;
  const k = (o.width || .70) * H / 1117, mk = (o.mouthWidth || .86) * H / 1117, ey = (o.eyeY || .53) * H, my = (o.mouthY || .80) * H, at = n => n.startsWith('mouth') ? [mk, my, 995] : [k, ey, 590];
  const put = (c, n, ox, dx = 0, dy = 0, al = 1) => { const l = L[n]; if (!l) throw new Error('no face part ' + n); const [q, y0, r0] = at(n); c.globalAlpha = al; c.drawImage(P[n], ox + H / 2 + (l[0] + dx - J.middle) * q, y0 + (l[1] + dy - r0) * q, l[2] * q, l[3] * q); c.globalAlpha = 1; };
  let last = '';
  const F = { canvas: cv, texture: tex, draw(st = {}) {
    const key = JSON.stringify(st); if (key === last) return; last = key; g.save(); g.beginPath(); g.rect(H, 0, H, H); g.clip(); g.fillStyle = skin; g.fillRect(H, 0, H, H);
    { const x = H * 1.5, y = H * .15, q = g.createRadialGradient(x, y, 0, x, y, H * .09); q.addColorStop(0, '#1c181c'); q.addColorStop(.62, '#1c181c'); q.addColorStop(1, 'rgba(28,24,28,0)'); if (o.hairGap !== false) { g.fillStyle = q; g.fillRect(x - H * .1, y - H * .1, H * .2, H * .155); } }   // the small gap in the parting shows hair, not skin
    const both = (n, al = 1, dx = 0, dy = 0) => { for (const s of 'LR') put(g, n + '_' + s, H, dx, dy, al); }, eyes = st.eyes || 'Open', brows = st.brows || (eyes === 'Angry' ? 'Angry' : 'Normal'), lk = [(st.look || [0, 0])[0] * 36, (st.look || [0, 0])[1] * 9];
    if (st.blush) both('blush', st.blush); if (st.blushHeavy) put(g, 'blush_heavy', H, 0, 0, st.blushHeavy); if (st.dark) put(g, 'dark', H, 0, 0, st.dark);
    if (brows === 'Normal') both('socket'); if (brows !== 'None') both({ Normal: 'brow', Angry: 'browangry', Sad: 'browsad', Up: 'browup' }[brows], 1, 0, st.browY || 0);
    let e = eyes, stage = ['Sleepy', 'Angry'].includes(e) ? e : 'Open'; const b = st.blink || 0; if (b > .12 && !['Happy', 'Closed'].includes(e)) { const q = STEP.find(q => b <= q[0])[1]; if (q === 'Closed') e = 'Closed'; else if (stage === 'Open' || b > .5) stage = q; }
    if (e === 'Happy' || e === 'Closed') both('lash_' + e);
    else for (const s of 'LR') {
      const f = (s === 'L') === (lk[0] > 0) ? .72 : 1, dx = lk[0] * f, dy = lk[1]; put(g, `white_${stage}_${s}`, H);
      tg.globalCompositeOperation = 'source-over'; tg.clearRect(0, 0, H, H); put(tg, ({ Heart: 'irisred', Star: 'irisplain', Shock: 'dot' }[e] || 'iris') + '_' + s, 0, dx, dy); if (e === 'Heart' || e === 'Star') put(tg, e.toLowerCase() + '_' + s, 0, dx, dy);
      tg.globalCompositeOperation = 'destination-in'; put(tg, `white_${stage}_${s}`, 0); g.drawImage(tmp, H, 0); put(g, `lash_${stage}_${s}`, H);
      const sy = { Open: 0, Blink1: 8, Angry: 8, Sleepy: 24 }[stage]; if (sy !== undefined && !['Heart', 'Star', 'Shock'].includes(e)) put(g, 'shine_' + s, H, dx, dy + sy);
      if (e === 'Cry') put(g, 'water_' + s, H);
    }
    put(g, 'mouth_' + (st.mouth || 'Neutral'), H); if (st.tears) both('tears', st.tears); if (st.sweat) put(g, 'sweat', H, 0, 0, st.sweat);
    g.restore(); tex.needsUpdate = true;
  } };
  F.draw({}); return F;
}
// natural blinks: closes fast, opens softly, random gaps, sometimes twice. 0 open .. 1 shut
export function blinkAt(t, seed = 1) {
  let x = .9 + (seed * .37) % 1; const rnd = i => { const v = Math.sin(seed * 12.9 + i * 78.233) * 43758.5; return v - Math.floor(v); };
  for (let i = 0; x < t + .01; i++) { for (const b of rnd(i) < .18 ? [x, x + .34] : [x]) { const d = t - b; if (d >= 0 && d < .30) return d < .07 ? d / .07 : d < .13 ? 1 : 1 - (d - .13) / .17; } x += 2.2 + rnd(i + 50) * 2.4; }
  return 0;
}
