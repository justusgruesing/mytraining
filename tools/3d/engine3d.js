const D2R = Math.PI / 180, G = 181, FT = 107;
const LEN = {lum:24, tho1:16, tho2:14, neck:19, ua:31, fa:29, th:44, sh:43, ft:17, hand:7.5};
// half-widths of the limb shapes at their two ends
const RAD = {th:[8, 5.9], sh:[5.7, 3.9], ua:[5.4, 4.2], fa:[4.2, 3.2], hand:[3.4, 3], ft:[3.8, 2.6]};
// kettlebell colours and their number colour, as in the app
const KBHEX = {4:'#C3C9CF',6:'#B4BBC2',8:'#EE7BB0',10:'#A6ADB5',12:'#2D6CD2',14:'#98A0A8',16:'#F0B400',18:'#8B939C',20:'#7A4CC3',22:'#7E8790',24:'#2E9A55',28:'#E8782A',32:'#D5392B',36:'#6B727A',40:'#5E656D',48:'#C9A227'},
  KBTEXT = {4:'#22262C',6:'#22262C',8:'#22262C',10:'#22262C',12:'#fff',14:'#22262C',16:'#22262C',18:'#fff',20:'#fff',22:'#fff',24:'#fff',28:'#22262C',32:'#fff',36:'#fff',40:'#fff',48:'#22262C'};
// what a loop band can lie around: the two joints, the drawn part, its half-widths at both ends; a fist is held upright
const LIMB = {th:['hp', 'kn', 'th', RAD.th], sh:['kn', 'an', 'sh', RAD.sh], ft:['he', 'to', 'sh', RAD.ft], fa:['el', 'ha', 'fa', RAD.fa], hd:['ha', 'fi', 'fa', [2.4, 2.4], [0, 1, 0]]};
const NEAR = [46, 51, 59], FAR = [166, 173, 182];
const NS = 'http://www.w3.org/2000/svg';
const el = (tag, attrs = {}, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const V = {
  add:(a, b, s = 1) => [a[0] + b[0]*s, a[1] + b[1]*s, a[2] + b[2]*s],
  sub:(a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  dot:(a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2],
  cross:(a, b) => [a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]],
  len:a => Math.hypot(a[0], a[1], a[2]),
  scale:(a, s) => [a[0]*s, a[1]*s, a[2]*s],
  norm:a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0]/l, a[1]/l, a[2]/l]; },
  lerp:(a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)]
};
const sdir = (a, b = 0, side = 1) => [Math.sin(a*D2R)*Math.cos(b*D2R), -Math.cos(a*D2R)*Math.cos(b*D2R), side*Math.sin(b*D2R)];
const yaw = (v, deg) => { const c = Math.cos(deg*D2R), s = Math.sin(deg*D2R); return [v[0]*c - v[2]*s, v[1], v[2]*c + v[0]*s]; };
const rotAxis = (v, k, ang) => { const c = Math.cos(ang), s = Math.sin(ang); return V.add(V.add(V.scale(v, c), V.cross(k, v), s), k, V.dot(k, v)*(1 - c)); };
const segDist = (p, a, b) => { const ab = V.sub(b, a), t = clamp(V.dot(V.sub(p, a), ab) / (V.dot(ab, ab) || 1), 0, 1); return V.len(V.sub(p, V.add(a, ab, t))); };

/* Normal range of motion used for the figures (degrees), from published reference tables (AAOS, CDC, DVA):
   elbow flexion 0-150, no hyperextension; knee flexion 0-150, no hyperextension; shoulder flexion 0-180, extension 0-50,
   abduction 0-180, adduction across the body 0-45; hip flexion 0-130 (AAOS average about 128, reached with the knee bent), extension 0-25, abduction 0-45, adduction 0-25;
   ankle dorsiflexion 0-20 (up to about 40 when loaded in a squat), plantarflexion 0-50; neck flexion and extension 0-45. */
const ROM = {shOver:10, elbow:150, knee:150, shExt:50, shCross:45, hipFlex:130, hipExt:25, hipAbd:45, hipAdd:25, dorsi:40, plantar:50, neck:45, kneeAlign:12};
function ik3(a, target, l1, l2, hint, maxFlex = 179){
  const dv = V.sub(target, a); let d = V.len(dv) || .001; const u = V.scale(dv, 1/d);
  const dMin = Math.sqrt(l1*l1 + l2*l2 - 2*l1*l2*Math.cos((180 - maxFlex)*D2R));
  d = clamp(d, Math.max(Math.abs(l1 - l2) + .01, dMin), l1 + l2 - .01);
  const aa = (l1*l1 - l2*l2 + d*d) / (2*d), h = Math.sqrt(Math.max(0, l1*l1 - aa*aa));
  let n = V.sub(hint, V.scale(u, V.dot(hint, u)));
  if (V.len(n) < 1e-4) n = Math.abs(u[1]) < .9 ? V.sub([0,1,0], V.scale(u, u[1])) : [1,0,0];
  n = V.norm(n);
  return {mid:V.add(V.add(a, u, aa), n, h), end:V.add(a, u, d)};
}

/* ---------- skeleton ---------- */
function normLimb(x){
  // fa: the foot follows the shin, fa degrees pointed beyond a right angle (instead of the absolute angles ft and fy)
  const base = {s1:x.s ? x.s[0] : 1, s2:x.s ? x.s[1] : 1, ft:x.ft ?? FT, fy:x.fy ?? 0, fs:x.fs ?? 1, fa:x.fa ?? null};
  // tr: target and elbow direction are given in the trunk's own axes [forward, up, right] from the base of the neck, so the hand
  // moves with the trunk, for example on a bar that lies on the back. st: a long, hanging arm; only x and z of the target count, the
  // height follows from the shoulder
  if (x.ik) return Object.assign(base, {ik:x.ik.slice(), k:(x.k || [1,0,0]).slice(), tr:!!x.tr, st:!!x.st});
  if (x.D1) return Object.assign(base, {D1:x.D1, D2:x.D2});
  return Object.assign(base, {a:x.a.slice(), b:x.b ? x.b.slice() : [0,0]});
}
// llean: extra sideways bend of the upper body against the pelvis (lean tilts both)
// car: where the carriage of the reformer is
const SCAL = ['t', 'lean', 'llean', 'tw', 'ptw', 'roll', 'proll', 'h', 'hy', 'hl', 'bend', 'car'];
const DEF = {t:0, lean:0, llean:0, tw:0, ptw:0, roll:0, proll:0, h:0, hy:0, hl:0, bend:0, car:0};
const torsoDir = (t, lean) => V.norm([Math.sin(t*D2R)*Math.cos(lean*D2R), -Math.cos(t*D2R)*Math.cos(lean*D2R), Math.sin(lean*D2R)]);
const ortho = (v, d) => V.norm(V.sub(v, V.scale(d, V.dot(v, d))));

// arm with shoulder girdle and obstacle avoidance; state keeps the elbow swivel smooth between frames
const AVOID = {on:true, head:14.5, neck:8};
// shoulders about twice as wide as the head, as in adults
const SHW = 18;
const inTrunk = (B, v) => V.add(V.add(V.scale(B.Fw, v[0]), B.d, v[1]), B.Ls, v[2]);
function solveArm(J, side, A, state){
  const key = side > 0 ? 'R' : 'L', B = J.B;
  if (A.tr) A = Object.assign({}, A, {ik:V.add(J.sc, inTrunk(B, A.ik)), k:inTrunk(B, A.k)});
  let sh = V.add(J.sc, B.Ls, SHW*side);
  const l1 = LEN.ua*A.s1, l2 = LEN.fa*A.s2;
  const base = (shoulder) => {
    if (A.st){ const l = l1 + l2 - .06, x = A.ik[0] - shoulder[0], z = A.ik[2] - shoulder[2]; return ik3(shoulder, [A.ik[0], shoulder[1] + Math.sqrt(Math.max(1, l*l - x*x - z*z)), A.ik[2]], l1, l2, A.k, ROM.elbow); }
    if (A.ik) return ik3(shoulder, A.ik, l1, l2, A.k, ROM.elbow);
    const m = V.add(shoulder, A.D1 || sdir(A.a[0], A.b[0], side), l1);
    return {mid:m, end:V.add(m, A.D2 || sdir(A.a[1], A.b[1], side), l2)};
  };
  let r = base(sh);
  // shoulder girdle: raising the arm lifts the shoulder a little and draws it in
  const up = clamp(-V.norm(V.sub(r.mid, sh))[1], 0, 1);
  sh = V.add(V.add(sh, [0, -1, 0], 3.6*up), B.Ls, -.8*up*side);
  r = base(sh);
  if (A.ik && AVOID.on){
    // keep the hand outside the head, then swivel the elbow around the shoulder-hand axis until arm clears head and neck
    const obs = [{c:J.head, r:AVOID.head}, {c:V.lerp(J.sc, J.head, .5), r:AVOID.neck}];
    const clear = (m, e) => Math.min(...obs.map(o => Math.min(segDist(o.c, sh, m) - o.r, segDist(o.c, m, e) - o.r)));
    const axis = V.norm(V.sub(r.end, sh)), rel = V.sub(r.mid, sh);
    const at = ang => V.add(sh, rotAxis(rel, axis, ang));
    // among elbow positions that clear head and neck, take the one closest to last frame's elbow (smooth),
    // with a pull back toward the natural, hinted position; if none clears, take the one with most room
    const prev = state && state['e' + key] ? state['e' + key] : r.mid;
    // cost: stay near the intended elbow and last frame's elbow; penalties for touching head or neck and for
    // lifting the upper arm back past vertical (beyond normal shoulder flexion and abduction)
    const upT = B.d, over = m => { const u = V.norm(V.sub(m, sh)), fw = V.dot(u, B.Fw), upc = V.dot(u, upT);
      return upc > 0 && fw < 0 ? Math.atan2(-fw, upc) / D2R : 0; };
    const score = m => { const c = clear(m, r.end);
      return V.len(V.sub(m, r.mid)) + .35*V.len(V.sub(m, prev)) + 10*Math.max(0, .3 - c) + .8*Math.max(0, over(m) - ROM.shOver); };
    let m = r.mid, cost = Infinity;
    for (let i = 0; i < 72; i++){ const q = at(i*5*D2R), k = score(q); if (k < cost){ cost = k; m = q; } }
    if (state && state['e' + key]){
      // ease the elbow toward its new place, staying on the circle it can reach
      const c0 = V.add(sh, axis, V.dot(rel, axis)), rad = V.len(V.sub(r.mid, c0));
      let v = V.sub(V.lerp(prev, m, .45), c0); v = V.sub(v, V.scale(axis, V.dot(v, axis)));
      const ms = V.add(c0, V.norm(v), rad);
      if (V.len(v) > .01 && clear(ms, r.end) >= Math.min(0, clear(m, r.end)) - .3 && over(ms) <= Math.max(ROM.shOver, over(m))) m = ms;
    }
    if (state) state['e' + key] = m;
    r = {mid:m, end:r.end};
  }
  const hd = V.norm(V.sub(r.end, r.mid));
  return {sh, el:r.mid, ha:r.end, fin:V.add(r.end, hd, LEN.hand)};
}

function joints3(P, state){
  const dL = torsoDir(P.t - P.bend*.5, P.lean), dT = torsoDir(P.t + P.bend*.5, P.lean + P.llean);
  // roll turns shoulders (roll) or pelvis (proll) about the body's long axis: positive lifts the right side when lying on the back
  let Lp = ortho(yaw([0, 0, 1], P.ptw), dL); if (P.proll) Lp = rotAxis(Lp, dL, -P.proll*D2R);
  let Ls = ortho(yaw([0, 0, 1], P.tw), dT); if (P.roll) Ls = rotAxis(Ls, dT, -P.roll*D2R);
  const B = {d:dT, Ls, Lp, Fw:V.norm(V.cross(Ls, dT)), Fp:V.norm(V.cross(Lp, dL))};
  const S0 = P.hip, S1 = V.add(S0, dL, LEN.lum), S2 = V.add(S1, dT, LEN.tho1), S3 = V.add(S2, dT, LEN.tho2);
  const J = {B, hip:S0, spine:[S0, S1, S2, S3], sc:S3, car:P.car};
  J.head = V.add(S3, V.norm(yaw(sdir(P.h, P.lean + P.llean + P.hl), P.tw*.5 + P.hy)), LEN.neck);
  J.noseDir = V.norm(yaw(sdir(P.h + 90, 0), P.tw*.6 + P.hy));
  for (const [s, side] of [['R', 1], ['L', -1]]){
    const arm = solveArm(J, side, P['a'+s], state);
    J['sh'+s] = arm.sh; J['el'+s] = arm.el; J['ha'+s] = arm.ha; J['fi'+s] = arm.fin;
    const Lg = P['l'+s], hp = V.add(S0, Lp, 8*side), l1 = LEN.th*Lg.s1, l2 = LEN.sh*Lg.s2;
    let kn, an;
    if (Lg.ik){ const r = ik3(hp, Lg.ik, l1, l2, Lg.k, ROM.knee); kn = r.mid; an = r.end; }
    else { kn = V.add(hp, Lg.D1 || sdir(Lg.a[0], Lg.b[0], side), l1); an = V.add(kn, Lg.D2 || sdir(Lg.a[1], Lg.b[1], side), l2); }
    let fd = V.norm(yaw(sdir(Lg.ft, 0), side*Lg.fy));
    if (Lg.fa != null){
      const sh = V.norm(V.sub(an, kn)), n = V.cross(V.sub(kn, hp), sh);
      if (V.len(n) > 1e-3){ const front = V.norm(V.cross(sh, V.norm(n))); fd = V.norm(V.add(V.scale(front, Math.cos(Lg.fa*D2R)), sh, Math.sin(Lg.fa*D2R))); }
    }
    Object.assign(J, {['hp'+s]:hp, ['kn'+s]:kn, ['an'+s]:an, ['to'+s]:V.add(an, fd, LEN.ft*Lg.fs), ['he'+s]:V.add(an, fd, -4.5*Lg.fs)});
  }
  return J;
}

/* ---------- key poses and spline motion ---------- */
function makePose(f){
  const P = {hip:f.hip.slice(), label:f.label, hold:f.hold ?? 0, dur:f.dur ?? .8,
    bells:(f.bells || []).map(b => ({h:b.h, w:b.w, d:V.norm(b.d || [0,1,0])}))};
  for (const k of SCAL) P[k] = f[k] ?? DEF[k];
  for (const k of ['aR','aL','lR','lL']) P[k] = normLimb(f[k]);
  return P;
}
function prepare(ex){
  const frames = ex.frames.map(makePose);
  // a limb keeps its target-based (IK) form only if every key pose gives a target; otherwise it turns by direction
  const modes = {};
  // with ex.angles, limbs given as angles in every key pose blend their angles (like the 2D figures), so a swing can go the long way round
  for (const k of ['aR','aL','lR','lL']) modes[k] = frames.every(f => f[k].ik) ? 'ik' : ex.angles && frames.every(f => f[k].a) ? 'ang' : 'dir';
  for (const P of frames){
    const J = joints3(P, null);
    for (const [s] of [['R'], ['L']]){
      const sets = [['a'+s, J['sh'+s], J['el'+s], J['ha'+s]], ['l'+s, J['hp'+s], J['kn'+s], J['an'+s]]];
      for (const [k, r, m, e] of sets){
        const L = P[k];
        L.D1 = V.norm(V.sub(m, r)); L.D2 = V.norm(V.sub(e, m));
        if (modes[k] === 'ik'){ const ax = V.norm(V.sub(e, r)); L.k = V.sub(V.sub(m, r), V.scale(ax, V.dot(V.sub(m, r), ax))); if (L.tr) L.k = [V.dot(L.k, J.B.Fw), V.dot(L.k, J.B.d), V.dot(L.k, J.B.Ls)]; }
        else if (modes[k] === 'ang'){ delete L.D1; delete L.D2; }
        else { delete L.ik; }
      }
    }
  }
  return {frames, modes};
}
// Catmull-Rom blend of four key poses
function blend(Q, w, modes){
  const sum = get => { const v0 = get(Q[0]); if (Array.isArray(v0)){ const o = [0, 0, 0]; Q.forEach((q, i) => { const v = get(q); o[0] += v[0]*w[i]; o[1] += v[1]*w[i]; o[2] += v[2]*w[i]; }); return o; } return Q.reduce((a, q, i) => a + get(q)*w[i], 0); };
  const P = {hip:sum(q => q.hip)};
  for (const k of SCAL) P[k] = sum(q => q[k]);
  for (const k of ['aR','aL','lR','lL']){
    const L = {s1:sum(q => q[k].s1), s2:sum(q => q[k].s2), ft:sum(q => q[k].ft), fy:sum(q => q[k].fy), fs:sum(q => q[k].fs),
      fa:Q[1][k].fa == null ? null : sum(q => q[k].fa ?? Q[1][k].fa)};
    if (modes[k] === 'ik'){ L.ik = sum(q => q[k].ik); L.k = sum(q => q[k].k); L.tr = Q[1][k].tr; L.st = Q[1][k].st; }
    else if (modes[k] === 'ang'){ L.a = [sum(q => q[k].a[0]), sum(q => q[k].a[1])]; L.b = [sum(q => q[k].b[0]), sum(q => q[k].b[1])]; }
    else { L.D1 = V.norm(sum(q => q[k].D1)); L.D2 = V.norm(sum(q => q[k].D2)); }
    P[k] = L;
  }
  P.bells = Q[1].bells.map((b, i) => ({h:b.h, w:b.w, d:V.norm(sum(q => (q.bells[i] || b).d))}));
  return P;
}
const crw = u => [(-u*u*u + 2*u*u - u)/2, (3*u*u*u - 5*u*u + 2)/2, (-3*u*u*u + 4*u*u + u)/2, (u*u*u - u*u)/2];
// time warp: key poses with a hold come to a stop, the others are passed through at speed
const warp = (u, s0, s1) => s0 && s1 ? u*u*(3 - 2*u) : s0 ? u*u*(2 - u) : s1 ? 1 - (1 - u)*(1 - u)*(1 + u) : u;

/* ---------- drawing helpers ---------- */
// where two flat segments A–B and C–D come closest: [distance, position along A–B, position along C–D]
function near2(A, B, C, D){
  const rx = B[0] - A[0], ry = B[1] - A[1], sx = D[0] - C[0], sy = D[1] - C[1], k = rx*sy - ry*sx, qx = C[0] - A[0], qy = C[1] - A[1];
  if (Math.abs(k) > 1e-6){ const u = (qx*sy - qy*sx)/k, v = (qx*ry - qy*rx)/k; if (u >= 0 && u <= 1 && v >= 0 && v <= 1) return [0, u, v]; }
  const on = (p, a, x, y) => { const l = x*x + y*y; return l ? clamp(((p[0] - a[0])*x + (p[1] - a[1])*y)/l, 0, 1) : 0; };
  let best = [Infinity, 0, 0];
  for (const [u, v] of [[0, on(A, C, sx, sy)], [1, on(B, C, sx, sy)], [on(C, A, rx, ry), 0], [on(D, A, rx, ry), 1]]){
    const d = Math.hypot(A[0] + rx*u - C[0] - sx*v, A[1] + ry*u - C[1] - sy*v); if (d < best[0]) best = [d, u, v];
  }
  return best;
}
// write an SVG attribute only when its value changed: unchanged writes still cost the browser style work
const SA = (e, k, v) => { const key = '_' + k; if (e[key] !== v){ e[key] = v; e.setAttribute(k, v); } };
const mix = k => `rgb(${NEAR.map((c, i) => Math.round(lerp(c, FAR[i], k))).join(',')})`;
const f2 = v => v[0].toFixed(2) + ',' + v[1].toFixed(2);
const a2 = (p, v, s) => [p[0] + v[0]*s, p[1] + v[1]*s];
function capsule(P, Q, r1, r2){
  const dx = Q[0] - P[0], dy = Q[1] - P[1], L = Math.hypot(dx, dy);
  if (L < .05){ const r = Math.max(r1, r2); return `M${f2([P[0] - r, P[1]])}A${r} ${r} 0 1 0 ${f2([P[0] + r, P[1]])}A${r} ${r} 0 1 0 ${f2([P[0] - r, P[1]])}Z`; }
  const u = [dx/L, dy/L], n = [-u[1], u[0]], k1 = .5523*r1, k2 = .5523*r2;
  const a = a2(P, n, r1), b = a2(Q, n, r2), m2 = a2(Q, u, r2), c = a2(Q, n, -r2), d = a2(P, n, -r1), m1 = a2(P, u, -r1);
  return `M${f2(a)}L${f2(b)}C${f2(a2(b, u, k2))} ${f2(a2(m2, n, k2))} ${f2(m2)}C${f2(a2(m2, n, -k2))} ${f2(a2(c, u, k2))} ${f2(c)}L${f2(d)}C${f2(a2(d, u, -k1))} ${f2(a2(m1, n, -k1))} ${f2(m1)}C${f2(a2(m1, n, k1))} ${f2(a2(a, u, -k1))} ${f2(a)}Z`;
}
// outline along the two long sides only, starting a little away from the joint, so that a limb has no seam at the elbow or knee
function sides(P, Q, r1, r2){
  const dx = Q[0] - P[0], dy = Q[1] - P[1], L = Math.hypot(dx, dy);
  if (L < r1) return '';
  const u = [dx/L, dy/L], n = [-u[1], u[0]], o = Math.min(L*.4, r1*.8), ro = lerp(r1, r2, o/L);
  const s = a2(P, u, o);
  return `M${f2(a2(s, n, ro))}L${f2(a2(Q, n, r2))}M${f2(a2(s, n, -ro))}L${f2(a2(Q, n, -r2))}`;
}
// both long sides from end to end: for a bar made of pieces, whose outlines must not cut into the next piece
function edges(P, Q, r){
  const L = Math.hypot(Q[0] - P[0], Q[1] - P[1]); if (L < .05) return '';
  const n = [(P[1] - Q[1])/L, (Q[0] - P[0])/L];
  return `M${f2(a2(P, n, r))}L${f2(a2(Q, n, r))}M${f2(a2(P, n, -r))}L${f2(a2(Q, n, -r))}`;
}
// smooth closed curve through points (Catmull-Rom to cubic Bezier)
function smooth(pts){
  const n = pts.length; let d = `M${f2(pts[0])}`;
  for (let i = 0; i < n; i++){
    const p0 = pts[(i - 1 + n) % n], p1 = pts[i], p2 = pts[(i + 1) % n], p3 = pts[(i + 2) % n];
    const c1 = [p1[0] + (p2[0] - p0[0])/6, p1[1] + (p2[1] - p0[1])/6], c2 = [p2[0] - (p3[0] - p1[0])/6, p2[1] - (p3[1] - p1[1])/6];
    d += `C${f2(c1)} ${f2(c2)} ${f2(p2)}`;
  }
  return d + 'Z';
}

let FIGN = 0;
class Fig3 {
  constructor(svg, opts = {}){
    this.id = 'f' + (FIGN++);
    // top: where the picture starts; figures that lie on the floor all the time leave out the empty space above them
    const top = opts.top ?? -42; svg.setAttribute('viewBox', `0 ${top} 240 ${192 - top}`);
    this.defs = el('defs', {}, svg);
    const g = el('g', {}, svg);
    // a mat on the floor: X range and half width; seen from the side it is a thin strip whose length follows the rotation
    if (opts.mat){ this.matR = Object.assign({x0:14, x1:226, w:32}, opts.mat === true ? {} : opts.mat); this.mat = el(opts.pitch ? 'path' : 'rect', opts.pitch ? {class:'mat', 'stroke-linejoin':'round'} : {y:182.5, height:5.5, rx:2.5, class:'mat'}, g); }
    // walking: dashed marks on the ground that slide by
    if (opts.walk) this.ticks = el('line', {x1:6, y1:191, x2:234, y2:191, class:'tick'}, g);
    this.shadow = el('ellipse', {cx:120, cy:187, rx:30, ry:3.2, class:'shadow'}, g);
    // pitch: the camera looks down at the floor by this many degrees (for exercises on the floor); then the floor is shown by the mat alone
    this.pitch = opts.pitch || 0; this.wide = opts.wide;
    if (!this.pitch) el('line', {x1:6, y1:188.2, x2:234, y2:188.2, class:'ground'}, g);
    this.layer = el('g', {}, g);
    this.items = []; this.it = {}; this.state = {};
    const grad = name => {
      const lg = el('linearGradient', {id:this.id + name, gradientUnits:'userSpaceOnUse'}, this.defs);
      return {lg, s0:el('stop', {offset:'0'}, lg), s1:el('stop', {offset:'1'}, lg)};
    };
    // a limb segment; the distal one carries the hand or the foot
    const seg = (name, end) => {
      const grp = el('g', {}), ol = el('path', {class:'p3-ol'}, grp), gr = grad(name), fill = el('path', {fill:`url(#${this.id}${name})`}, grp);
      const it = {grp, ol, fill, gr, z:0};
      if (end){ it.endO = el('path', {class:'p3-ol'}, grp); it.end = el('path', {}, grp); }
      this.it[name] = it; this.items.push(it);
    };
    for (const s of ['R', 'L']){ seg('th'+s); seg('sh'+s, true); seg('ua'+s); seg('fa'+s, true); }
    const tg = el('g', {});
    this.torsoO = el('path', {class:'p3-ol p3-olt'}, tg);
    this.torsoHO = el('path', {class:'p3-ol p3-olt'}, tg);
    this.torso = el('path', {class:'nearf'}, tg);
    this.torsoH = el('path', {class:'nearf'}, tg);
    this.neck = el('line', {class:'ln near', 'stroke-width':8.5}, tg);
    this.it.torso = {grp:tg, z:0}; this.items.push(this.it.torso);
    const hg = el('g', {});
    this.headO = el('circle', {r:12.7, fill:'var(--paper)'}, hg);
    this.head = el('circle', {r:11, class:'nearf'}, hg);
    this.nose = el('circle', {r:2.6, class:'nearf'}, hg);
    this.it.head = {grp:hg, z:0}; this.items.push(this.it.head);
    this.bells = []; this.order = '';
    // bands: each end is a fixed point [x, y, z], a joint name such as 'haR' or a function of the joints; a third entry moves it forward
    // fixed objects such as an anchor, a door frame or a padded bar: capsules between two 3D points;
    // with fade they turn see-through while they stand between you and the figure
    // box:[x0, x1, y0, y1, z0, z1] is a crate with shaded sides, disc:{c:[x, z], r, y0, y1} a flat plate on the floor
    const build = it => { const p = it, grp = el('g', {class:p.keep ? 'base' : 'pr'}), ol = el('path', {class:p.bar ? 'p3-ol p3-olb' : 'p3-ol'}, grp), body = el('path', {class:p.cls || (p.box ? 'box3' : p.ball ? 'ball3' : p.disc ? 'pad3' : 'anchor')}, grp);
      Object.assign(it, {grp, ol, body, z:0}); if (p.box) it.side = el('path', {class:'box3s'}, grp);
      // prism: a convex outline [[x, y], …] seen from the side, w:[z0, z1] wide; its sides and its top get their own shade
      if (p.prism){ it.side = el('path', {class:(p.cls || 'm-fr') + ' m-side'}, grp); it.topf = el('path', {class:(p.cls || 'm-fr') + ' m-top'}, grp); }
      // num(kg): a number on it, as an item of its own in front of the posts at z = ±rail (or x = ±railX) from its middle
      if (p.num && !p.cyl){ it.txt = el('text', {class:'m-num'}); it.lab = {grp:it.txt, z:0}; this.items.push(it.lab); }
      // ball: {ball:middle, r, sq:[across, high]} a soft ball, pressed flat by sq; ring: {ring:J => ({c, u, v}), half:±1} one half of a hoop
      // around c, with the half-axes u (to the pad) and v; two halves, so that a limb can pass through it
      if (p.ball) it.shine = el('path', {class:'ball3s'}, grp);
      if (p.ring){ body.setAttribute('class', p.cls || 'ring3'); it.pads = el('path', {class:'ring3p'}, grp); it.ol.setAttribute('class', 'ring3o'); }
      // cyl: a flat round plate between the two points of its axis, with a hub on the side facing you
      if (p.cyl){ if (p.tint) body.removeAttribute('class');
        it.side = el('path', p.tint ? {} : {class:(p.cls || 'm-fr') + ' m-side'}); grp.insertBefore(it.side, body); it.hub = el('path', p.tint ? {} : {class:'m-hub'}, grp); if (p.num) it.txt = el('text', {class:'d-num'}, grp); }
      this.items.push(it); };
    // parts that only appear at some weights (on) are created when they are needed for the first time
    this.build = build; this.props = (opts.props || []).map(p => { const it = Object.assign({}, p); if (!p.on) build(it); return it; });
    // loops: a closed band around two limbs, {a:'thR', b:'thL', u:how far down the limb}. Six pieces, each with its own place in the drawing order:
    // for both limbs the half you see and the half behind, and the two straight runs between them
    this.loops = (opts.loop || []).map(l => ({...l, parts:Object.fromEntries(['na', 'fa', 'nb', 'fb', 'c0', 'c1'].map(k => { const ln = el('path', {class:'band'}), it = {grp:ln, ln, z:0}; this.items.push(it); return [k, it]; }))}));
    this.bands = (opts.band || []).map(ends => { const ln = el('line', {class:'band pr'}); const it = {grp:ln, ln, ends, z:0}; this.items.push(it); return it; });
  }
  // the weight you chose for the exercise. The poses name the usual bells (w0, light to heavy); with two bells of different
  // weight the lighter chosen one replaces the lighter usual one. Without a choice the usual bells stay.
  shown(w){ const k = this.kg, u = this.w0 || []; return !k || !k.length ? w : k[u.length > 1 && w === u[0] ? 0 : k.length - 1]; }
  // radius of a bell: above 24 kg it grows more slowly, so that the handle keeps showing
  bellR(w){ return 7.2 + Math.min(w, 24)*.16 + Math.max(0, w - 24)*.07; }
  hideBells(off){ this.bells.forEach(B => SA(B.grp, 'display', off ? 'none' : 'inline')); }
  bell(i, w){
    if (!this.bells[i]){
      const grp = el('g', {}), handle = el('path', {class:'kb-h'}, grp), body = el('circle', {stroke:'rgba(0,0,0,.18)', 'stroke-width':1}, grp), txt = el('text', {class:'kb-t'}, grp);
      this.bells[i] = {grp, handle, body, txt, z:0}; this.items.push(this.bells[i]);
    }
    const Bl = this.bells[i];
    if (Bl.w !== w){ Bl.w = w; Bl.r = this.bellR(w); SA(Bl.body, 'r', Bl.r.toFixed(2)); SA(Bl.body, 'fill', KBHEX[w] || '#7E8790'); SA(Bl.txt, 'fill', KBTEXT[w] || '#fff'); Bl.txt.textContent = w; }
    return Bl;
  }
  // Bars run across the body, where the middle of a whole limb says little about what is in front. So each piece of a bar is
  // compared with every body part it crosses on screen, right at the crossing, and then placed between them. A gripping hand
  // always covers the bar.
  weave(J){
    const parts = Object.values(this.it).filter(x => x.seg), raise = [];
    const on = p => !p.on || p._on, bars = this.props.filter(p => p.bar && p.seg && !p.cyl && on(p));
    const holds = s => bars.some(p => segDist(V.lerp(J['ha'+s], J['fi'+s], .5), p.seg[4], p.seg[5]) < 5.5), held = {faR:holds('R'), faL:holds('L')};
    const place = (p, grip) => {
      const [A, Bq, za, zb, a3, b3] = p.seg, rules = [], pr0 = p.rr || p.r;
      for (const x of parts){
        const s = x === this.it.faR ? 'R' : x === this.it.faL ? 'L' : '';
        if (grip && s && held['fa'+s]){ if (segDist(V.lerp(J['ha'+s], J['fi'+s], .5), a3, b3) < 9) raise.push([x, p]); continue; }
        for (const [C, D, zc, zd, r0, r1] of x.seg){
          const [d, u, v] = near2(A, Bq, C, D); if (d > lerp(r0, r1, v) + pr0 + 1.6) continue;
          const df = lerp(za, zb, u) - lerp(zc, zd, v); if (Math.abs(df) > .5) rules.push([df, x.z]);
        }
      }
      // the clearest cases first; a rule that contradicts those is dropped
      rules.sort((m, n) => Math.abs(n[0]) - Math.abs(m[0])); let lo = -Infinity, hi = Infinity;
      for (const [df, z] of rules){ if (df > 0){ if (z < hi) lo = Math.max(lo, z); } else if (z > lo) hi = Math.min(hi, z); }
      if (p.z <= lo) p.z = hi < Infinity ? (lo + hi)/2 : lo + .1; else if (p.z >= hi) p.z = lo > -Infinity ? (lo + hi)/2 : hi - .1;
    };
    for (const p of bars) place(p, true);
    for (const [x, p] of raise) if (x.z <= p.z) x.z = p.z + .05;
    // the heads of a dumbbell: one lies in front of the hand, the other behind it
    for (const p of this.props) if (p.bar && p.seg && p.cyl && on(p)) place(p, false);
    // over: a part that wraps around a limb, such as an ankle strap
    for (const p of this.props) if (p.over) p.z = this.it[p.over].z + .04;
  }
  loop(l, J, pr, dp){
    const end = (name, u) => { const t = name.slice(0, 2), s = name.slice(2), [p, q, item, r, ax] = LIMB[t], A = J[p + s], B = J[q + s];
      return {c:V.add(V.lerp(A, B, u), l.at || [0, 0, 0]), x:l.ax || ax || V.norm(V.sub(B, A)), r:lerp(r[0], r[1], clamp(u, 0, 1)) + 1.3, it:this.it[item + s]}; };
    const a = end(l.a, l.u), b = end(l.b, l.v ?? l.u), run = V.sub(b.c, a.c);
    // out: away from the other limb, n: to the side on which the band leaves the limb; both lie across the limb
    const side = (e, d) => { let w = V.sub(d, V.scale(e.x, V.dot(d, e.x))); w = V.len(w) < 1 ? V.norm(d) : V.norm(w); return {w, n:V.norm(V.cross(e.x, w))}; };
    const sa = side(a, run), sb = side(b, run); if (V.dot(sa.n, sb.n) < 0) sb.n = V.scale(sb.n, -1);
    const wd = clamp(6.4 - V.len(run)/26, 3.6, 5.6).toFixed(2), N = 8;
    const arc = (e, o, out, near, far) => { const P = Array.from({length:N + 1}, (_, i) => { const q = i/N*Math.PI; return V.add(V.add(e.c, o.n, e.r*Math.cos(q)), o.w, out*e.r*Math.sin(q)); }), d0 = dp(e.c), d = ['', ''], last = [-2, -2];
      for (let i = 0; i < N; i++){ const k = (dp(P[i]) + dp(P[i + 1]))/2 >= d0 ? 0 : 1; d[k] += (last[k] === i - 1 ? '' : 'M' + f2(pr(P[i]))) + 'L' + f2(pr(P[i + 1])); last[k] = i; }
      [near, far].forEach((it, k) => { SA(it.ln, 'd', d[k]); SA(it.ln, 'stroke-width', wd); it.z = e.it.z + (k ? -.3 : .3); });
      return [0, N].map(i => ({p:P[i], s:Math.sign(Math.abs(dp(P[i]) - d0) < .8 ? 0 : dp(P[i]) - d0)})); };
    const A = arc(a, sa, -1, l.parts.na, l.parts.fa), B = arc(b, sb, 1, l.parts.nb, l.parts.fb), za = a.it.z, zb = b.it.z;
    [l.parts.c0, l.parts.c1].forEach((it, i) => { SA(it.ln, 'd', 'M' + f2(pr(A[i].p)) + 'L' + f2(pr(B[i].p))); SA(it.ln, 'stroke-width', wd); const k = A[i].s + B[i].s; it.z = k > 0 ? Math.max(za, zb) + .35 : k < 0 ? Math.min(za, zb) - .35 : (za + zb)/2; });
  }
  draw(P, theta){
    const c = Math.cos(theta*D2R), s = Math.sin(theta*D2R);
    // orthographic camera orbiting the vertical axis, tilted down by pitch around the floor line (y 188), picture lifted to stay in view
    const ph = this.pitch*D2R, cp = Math.cos(ph), sn = Math.sin(ph), CY = 188, OY = -70*sn;
    const dp0 = p => (p[0] - 120)*s + p[2]*c;
    const pr = p => [120 + (p[0] - 120)*c - p[2]*s, CY + OY + (p[1] - CY)*cp + dp0(p)*sn];
    const dp = p => dp0(p)*cp + (CY - p[1])*sn;
    const pv = v => [v[0]*c - v[2]*s, v[1]*cp + (v[0]*s + v[2]*c)*sn];
    const dv = v => (v[0]*s + v[2]*c)*cp - v[1]*sn;
    const dot2 = (a, b) => a[0]*b[0] + a[1]*b[1];
    const J = P.J || joints3(P, this.state), zT = dp(V.lerp(J.spine[1], J.spine[2], .5));
    // like the 2D figures: the side of the body that faces you is dark, the side turned away is light
    const facing = {R:dv(J.B.Ls), L:-dv(J.B.Ls)}, facingLeg = {R:dv(J.B.Lp), L:-dv(J.B.Lp)};
    const tone = f => mix(clamp(-f*1.15, 0, 1));
    const limb = (name, a, b, r, end, endR) => {
      const it = this.it[name], A = pr(a), Bp = pr(b), za = dp(a), zb = dp(b), side = name.slice(-1);
      const col = tone(/^(th|sh)/.test(name) ? facingLeg[side] : facing[side]);
      SA(it.ol, 'd', sides(A, Bp, r[0], r[1]));
      SA(it.fill, 'd', capsule(A, Bp, r[0], r[1]));
      const g = it.gr; SA(g.lg, 'x1', A[0].toFixed(2)); SA(g.lg, 'y1', A[1].toFixed(2)); SA(g.lg, 'x2', Bp[0].toFixed(2)); SA(g.lg, 'y2', Bp[1].toFixed(2));
      SA(g.s0, 'stop-color', col); SA(g.s1, 'stop-color', col);
      it.z = (za + zb) / 2; it.seg = [[A, Bp, za, zb, r[0], r[1]]];
      if (end){
        const E0 = pr(end[0]), E1 = pr(end[1]), dpath = capsule(E0, E1, endR[0], endR[1]);
        it.seg.push([E0, E1, dp(end[0]), dp(end[1]), endR[0], endR[1]]);
        SA(it.endO, 'd', dpath); SA(it.end, 'd', dpath); SA(it.end, 'fill', col);
      }
    };
    for (const k of ['R', 'L']){
      limb('th'+k, J['hp'+k], J['kn'+k], RAD.th);
      limb('sh'+k, J['kn'+k], J['an'+k], RAD.sh, [J['he'+k], J['to'+k]], RAD.ft);
      limb('ua'+k, J['sh'+k], J['el'+k], RAD.ua);
      limb('fa'+k, J['el'+k], J['ha'+k], RAD.fa, [J['ha'+k], J['fi'+k]], RAD.hand);
    }
    // torso: elliptical cross-sections along the spine, joined into one smooth outline
    const B = J.B, sp = J.spine.map(pr);
    const W = [[12.5, 9.5, B.Lp, B.Fp], [11, 8.5, V.norm(V.lerp(B.Lp, B.Ls, .5)), V.norm(V.lerp(B.Fp, B.Fw, .5))], [16, 10.5, B.Ls, B.Fw], [18.5, 9.5, B.Ls, B.Fw]];
    const left = [], right = [], hws = [];
    // spine direction on screen; when you look along the spine it shrinks to nothing, so fall back to the whole spine or to upright
    const whole = [sp[3][0] - sp[0][0], sp[3][1] - sp[0][1]], wl = Math.hypot(whole[0], whole[1]);
    sp.forEach((q, i) => {
      const a = sp[Math.max(0, i - 1)], b = sp[Math.min(3, i + 1)];
      let u = [b[0] - a[0], b[1] - a[1]]; let ul = Math.hypot(u[0], u[1]);
      if (ul < 3){ u = wl > 3 ? whole : [0, -1]; ul = Math.hypot(u[0], u[1]); }
      u = [u[0]/ul, u[1]/ul];
      const p = [-u[1], u[0]], [w, d, L, F] = W[i];
      const hw = Math.max(5, Math.hypot(w*dot2(pv(L), p), d*dot2(pv(F), p)));
      hws.push(hw); left.push(a2(q, p, hw)); right.push(a2(q, p, -hw));
      if (i === 0) this.uBot = u; if (i === 3) this.uTop = u;
    });
    const top = a2(sp[3], this.uTop, 3.5), bot = a2(sp[0], this.uBot, -7);
    const outline = [bot, ...left, top, ...right.slice().reverse()];
    const d = smooth(outline);
    SA(this.torso, 'd', d); SA(this.torsoO, 'd', d);
    // plus the hull of each pair of neighbouring cross-sections: from any angle, also end-on, the trunk keeps its round shape
    const rings = J.spine.map((c3, i) => { const [w, dd, L, F] = W[i];
      return Array.from({length:18}, (_, k) => { const ph = k/18*2*Math.PI; return pr(V.add(V.add(c3, L, w*Math.cos(ph)), F, dd*Math.sin(ph))); }); });
    const hull = pts => { const P = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]), cr = (o, a, b) => (a[0] - o[0])*(b[1] - o[1]) - (a[1] - o[1])*(b[0] - o[0]);
      const lo = [], up = []; for (const q of P){ while (lo.length > 1 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
      for (const q of P.reverse()){ while (up.length > 1 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
      return lo.slice(0, -1).concat(up.slice(0, -1)); };
    const hd3 = [0, 1, 2].map(i => 'M' + hull(rings[i].concat(rings[i + 1])).map(f2).join('L') + 'Z').join('');
    SA(this.torsoH, 'd', hd3); SA(this.torsoHO, 'd', hd3);
    const hd = pr(J.head), sc = sp[3];
    SA(this.neck, 'x1', sc[0].toFixed(2)); SA(this.neck, 'y1', sc[1].toFixed(2));
    SA(this.neck, 'x2', hd[0].toFixed(2)); SA(this.neck, 'y2', hd[1].toFixed(2));
    this.it.torso.z = zT - 3; { const zs = J.spine.map(dp); this.it.torso.seg = [0, 1, 2].map(i => [sp[i], sp[i + 1], zs[i], zs[i + 1], hws[i], hws[i + 1]]); this.it.torso.seg.push([sc, hd, zs[3], dp(J.head), 4.3, 4.3]); }
    for (const e of [this.head, this.headO]){ SA(e, 'cx', hd[0].toFixed(2)); SA(e, 'cy', hd[1].toFixed(2)); }
    const n3 = V.add(J.head, J.noseDir, 10.4), n2 = pr(n3);
    this.nose.style.display = dp(n3) > dp(J.head) - 5 && Math.hypot(n2[0] - hd[0], n2[1] - hd[1]) > 3 ? '' : 'none';
    SA(this.nose, 'cx', n2[0].toFixed(2)); SA(this.nose, 'cy', n2[1].toFixed(2));
    this.it.head.z = dp(J.head) + 1; this.it.head.seg = [[hd, hd, dp(J.head), dp(J.head), 12, 12]];
    P.bells.forEach((bs, i) => {
      const Bl = this.bell(i, this.shown(bs.w)), hand3 = bs.h === 'R' ? J.haR : bs.h === 'L' ? J.haL : V.lerp(J.haR, J.haL, .5);
      const c3 = V.add(hand3, bs.d, Bl.r + 5), r0 = this.bellR(bs.w), low0 = hand3[1] + bs.d[1]*(r0 + 5) + r0;
      // where the usual bell stands on the floor, a smaller or larger one stands there too instead of floating or sinking in
      c3[1] = Math.min(c3[1] + clamp((low0 - 182)/6, 0, 1)*(low0 - c3[1] - Bl.r), 188.4 - Bl.r);
      const C = pr(c3), H = pr(hand3);
      let v = [C[0] - H[0], C[1] - H[1]]; const vl = Math.hypot(v[0], v[1]);
      v = vl < 1 ? [0, -1] : [v[0]/vl, v[1]/vl];
      const q = [-v[1], v[0]], hw = Bl.r*.66;
      const A1 = a2(a2(C, v, -Bl.r*.55), q, hw), D1 = a2(a2(C, v, -Bl.r*.55), q, -hw);
      const C1 = a2(a2(H, v, -3.6), q, hw*1.15), C2 = a2(a2(H, v, -3.6), q, -hw*1.15);
      SA(Bl.handle, 'd', `M${f2(A1)}C${f2(C1)} ${f2(C2)} ${f2(D1)}`);
      SA(Bl.body, 'cx', C[0].toFixed(2)); SA(Bl.body, 'cy', C[1].toFixed(2));
      SA(Bl.txt, 'x', C[0].toFixed(2)); SA(Bl.txt, 'y', (C[1] + .4).toFixed(2));
      Bl.z = dp(c3) + .5;
    });
    // ends and outlines of an object can be functions of the joints: machine parts then follow the hands or feet
    // … and of the weight in kg: plates on a bar, the lifted part of a weight stack; on(kg) says whether a part is there at all
    const load = this.kg && this.kg.length ? this.kg[this.kg.length - 1] : 60, of = e => typeof e === 'function' ? e(load) : e;
    const at = e => typeof e === 'function' ? e(J, load) : typeof e === 'string' ? J[e] : e;
    const veil = p => SA(p.grp, 'opacity', p.fade && (p.ref ? dp0(p.ref) : p.z) > (p.fade === true ? 45 : p.fade) ? '.22' : '1');   // ref: one point that decides for all parts of a group
    for (const p of this.props){
      if (p.on){ const v = p.on(load); if (v && !p.grp) this.build(p); if (p.grp) SA(p.grp, 'display', v ? 'inline' : 'none'); p._on = v; if (!v) continue; }
      if (p.ball){
        const c3 = at(p.ball), m = pr(c3), R = typeof p.r === 'function' ? p.r(J, load) : p.r, [q0, q1] = p.sq || [1, 1], a = R*q0, h = R*Math.hypot(q1*cp, q0*sn), oval = (x, y, k) => `M${(x - a*k).toFixed(2)} ${y.toFixed(2)}a${(a*k).toFixed(2)} ${(h*k).toFixed(2)} 0 1 0 ${(2*a*k).toFixed(2)} 0a${(a*k).toFixed(2)} ${(h*k).toFixed(2)} 0 1 0 ${(-2*a*k).toFixed(2)} 0Z`;
        SA(p.body, 'd', oval(m[0], m[1], 1)); SA(p.ol, 'd', oval(m[0], m[1], 1)); SA(p.shine, 'd', oval(m[0] - a*.3, m[1] - h*.34, .3)); p.z = dp(c3) + (p.dz || 0); continue;
      }
      if (p.ring){
        const {c:c3, u, v} = p.ring(J, load), pt = q => V.add(V.add(c3, u, Math.cos(q)), v, Math.sin(q)*p.half), arc = Array.from({length:19}, (_, i) => pr(pt(i/18*Math.PI))), d = 'M' + arc.map(f2).join('L');
        SA(p.body, 'd', d); SA(p.ol, 'd', d); SA(p.pads, 'd', [[0, .17], [Math.PI - .17, Math.PI]].map(([q0, q1]) => 'M' + [0, .5, 1].map(k => f2(pr(pt(lerp(q0, q1, k))))).join('L')).join('')); p.z = dp(pt(Math.PI/2)) + (p.dz || 0); continue;
      }
      if (p.zig){
        // a coil spring between two points: a zigzag line whose turns move apart when it is stretched
        const a = at(p.zig[0]), b = at(p.zig[1]), n = 22, d = 'M' + Array.from({length:n + 1}, (_, i) => f2(pr(V.add(V.lerp(a, b, i/n), [0, 0, 1], i === 0 || i === n ? 0 : (i % 2 ? 2 : -2))))).join('L');
        SA(p.body, 'd', d); p.z = dp(V.lerp(a, b, .5)) + (p.dz || 0); continue;
      }
      if (p.cyl){
        const a = at(p.cyl[0]), b = at(p.cyl[1]), ax = V.norm(V.sub(b, a)), u = V.norm(V.cross(ax, Math.abs(ax[1]) < .9 ? [0, 1, 0] : [1, 0, 0])), v = V.cross(ax, u), face = dv(ax);
        const ring = (c3, r) => Array.from({length:24}, (_, i) => { const q = i/12*Math.PI; return pr(V.add(V.add(c3, u, r*Math.cos(q)), v, r*Math.sin(q))); });
        const path = P2 => 'M' + P2.map(f2).join('L') + 'Z', R = of(p.r), rim = path(hull(ring(a, R).concat(ring(b, R)))), near = face > 0 ? b : a, show = Math.abs(face) > .02;
        if (p.tint){ const t = p.tint(load); SA(p.body, 'fill', t[0]); SA(p.side, 'fill', t[1]); SA(p.hub, 'fill', t[2]); }
        SA(p.side, 'd', rim); SA(p.ol, 'd', rim); SA(p.body, 'd', show ? path(ring(near, R)) : ''); SA(p.hub, 'd', show ? path(ring(near, p.num ? R*.78 : Math.min(R*.45, 5.5))) : '');
        // num on a round plate: written on the face at b, while that face is turned toward you
        if (p.num){ const on = face > .5, m = pr(b), t = on ? p.num(load) : ''; if (p.txt.textContent !== t) p.txt.textContent = t; if (on){ SA(p.txt, 'x', m[0].toFixed(2)); SA(p.txt, 'y', (m[1] + .3).toFixed(2)); SA(p.txt, 'font-size', Math.min(8.5, R*(t.length > 2 ? .8 : 1.1)).toFixed(1)); } }
        if (p.bar){ p.rr = R; p.seg = [pr(a), pr(b), dp(a), dp(b), a, b]; }
        p.z = dp(V.lerp(a, b, .5)) + (p.dz || 0); veil(p);
        continue;
      }
      if (p.prism){
        const Q = at(p.prism), [w0, w1] = p.w, n = Q.length, face = v => 'M' + v.map(q => f2(pr(q))).join('L') + 'Z';
        const cx = Q.reduce((a, q) => a + q[0], 0)/n, cy = Q.reduce((a, q) => a + q[1], 0)/n, zn = c >= 0 ? w1 : w0;
        let sd = '', tp = '';
        for (let i = 0; i < n; i++){
          const a = Q[i], b = Q[(i + 1) % n]; let nx = b[1] - a[1], ny = a[0] - b[0]; const ln = Math.hypot(nx, ny) || 1; nx /= ln; ny /= ln;
          if (nx*((a[0] + b[0])/2 - cx) + ny*((a[1] + b[1])/2 - cy) < 0){ nx = -nx; ny = -ny; }
          if (dv([nx, ny, 0]) < .01) continue;
          const d = face([[a[0], a[1], w0], [b[0], b[1], w0], [b[0], b[1], w1], [a[0], a[1], w1]]);
          if (ny < -.6) tp += d; else sd += d;
        }
        const cap = Math.abs(c*cp) > .02 ? face(Q.map(q => [q[0], q[1], zn])) : '';
        SA(p.body, 'd', cap); SA(p.side, 'd', sd); SA(p.topf, 'd', tp);
        SA(p.ol, 'd', 'M' + hull(Q.flatMap(q => [pr([q[0], q[1], w0]), pr([q[0], q[1], w1])])).map(f2).join('L') + 'Z');
        p.z = dp([cx, cy, (w0 + w1)/2]) + (p.dz || 0); veil(p);
        if (p.num){   // centred on the part that the nearer post leaves free
          const cz = (w0 + w1)/2, m = pr([cx, cy, cz]), H = Math.max(...Q.flatMap(q => [w0, w1].map(z => Math.abs(pr([q[0], q[1], z])[0] - m[0])))), n = p.railX ? [cx + (s >= 0 ? p.railX : -p.railX), cy, cz] : [cx, cy, cz + (c >= 0 ? p.rail : -p.rail)], dx = pr(n)[0] - m[0], k = dx > 0 ? -1 : 1, t = p.num(load);
          SA(p.txt, 'x', (m[0] + (Math.abs(dx) < H + 2.2 ? (dx + k*2.2 + k*H)/2 : 0)).toFixed(2)); SA(p.txt, 'y', (m[1] + .3).toFixed(2)); if (p.txt.textContent !== t) p.txt.textContent = t;
          p.lab.z = dp(n) + (p.dz || 0) + .5; SA(p.txt, 'opacity', p.grp.getAttribute('opacity') || '1');
        }
        continue;
      }
      if (p.box){
        // the two upright faces turned toward the camera; the camera is level, so the top is seen edge-on
        const [x0, x1, y0, y1, z0, z1] = p.box, zf = c >= 0 ? z1 : z0, xf = s >= 0 ? x1 : x0;
        const face = (a, b) => 'M' + [[a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]]].map(v => f2(pr(v))).join('L') + 'Z';
        const front = face([x0, zf], [x1, zf]), side = face([xf, z0], [xf, z1]);
        SA(p.body, 'd', front); SA(p.side, 'd', side); SA(p.ol, 'd', front + side);
        p.z = dp([(x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2]) + (p.dz || 0);
        continue;
      }
      if (p.disc){
        const D = p.disc, m = pr([D.c[0], D.y0, D.c[1]]), h = D.y1 - D.y0, rr = Math.min(2, h/2), l = m[0] - D.r, w = 2*D.r;
        const d = `M${(l + rr).toFixed(1)} ${D.y0}h${w - 2*rr}q${rr} 0 ${rr} ${rr}v${h - 2*rr}q0 ${rr} ${-rr} ${rr}h${2*rr - w}q${-rr} 0 ${-rr} ${-rr}v${2*rr - h}q0 ${-rr} ${rr} ${-rr}Z`;
        SA(p.body, 'd', d); SA(p.ol, 'd', d);
        p.z = dp([D.c[0], D.y0, D.c[1]]) + (p.dz || 0);
        continue;
      }
      const a3 = at(p.a), b3 = at(p.b), A = pr(a3), Bq = pr(b3), pR = of(p.r), dpath = capsule(A, Bq, pR, pR);
      SA(p.body, 'd', dpath); SA(p.ol, 'd', p.bar ? edges(A, Bq, pR) : sides(A, Bq, pR, pR));
      p.z = (dp(a3) + dp(b3))/2 + (p.dz || 0); veil(p); if (p.bar) p.seg = [A, Bq, dp(a3), dp(b3), a3, b3];
    }
    // zf: a part that says itself how near it is, for example a carriage that has to stay under everything that lies on it
    for (const p of this.props) if (p.zf && p.grp) p.z = p.zf(J, dp);
    this.weave(J);
    for (const b of this.bands){
      const [A, Bq] = b.ends.slice(0, 2).map(e => typeof e === 'function' ? e(J) : typeof e === 'string' ? J[e] : e), a = pr(A), q = pr(Bq);
      SA(b.ln, 'x1', a[0].toFixed(2)); SA(b.ln, 'y1', a[1].toFixed(2)); SA(b.ln, 'x2', q[0].toFixed(2)); SA(b.ln, 'y2', q[1].toFixed(2));
      SA(b.ln, 'stroke-width', clamp(6 - Math.hypot(q[0] - a[0], q[1] - a[1])/30, 2.4, 5).toFixed(2));
      b.z = (dp(A) + dp(Bq))/2 + .3 + (b.ends[2] || 0);
    }
    for (const l of this.loops) this.loop(l, J, pr, dp);
    if (this.mat && this.pitch){
      const m = this.matR, q = [[m.x0, -m.w], [m.x1, -m.w], [m.x1, m.w], [m.x0, m.w]].map(([x, z]) => pr([x, 182.5, z]));
      SA(this.mat, 'd', 'M' + q.map(f2).join('L') + 'Z');
    } else if (this.mat){
      const m = this.matR, xs2 = [[m.x0, -m.w], [m.x0, m.w], [m.x1, -m.w], [m.x1, m.w]].map(([x, z]) => 120 + (x - 120)*c - z*s);
      const lo2 = Math.min(...xs2), hi2 = Math.max(...xs2);
      SA(this.mat, 'x', lo2.toFixed(1)); SA(this.mat, 'width', (hi2 - lo2).toFixed(1));
    }
    // wide: [x0, x1, half width] of something big that throws the shadow instead of the body
    const xs = this.wide ? [0, 1].flatMap(i => [-1, 1].map(k => pr([this.wide[i], 187, k*this.wide[2]])[0])) : ['hip', 'anR', 'anL', 'toR', 'toL', 'heR', 'heL', 'head'].map(k => pr(J[k])[0]);
    const lo = Math.min(...xs), hi = Math.max(...xs);
    SA(this.shadow, 'cx', ((lo + hi)/2).toFixed(1)); SA(this.shadow, 'rx', Math.max(26, (hi - lo)/2 + 8).toFixed(1));
    if (this.pitch){ const sc0 = pr(this.wide ? [120, 187, 0] : [J.hip[0], 187, J.hip[2]]); SA(this.shadow, 'cy', sc0[1].toFixed(1)); SA(this.shadow, 'ry', (3.2 + 30*sn).toFixed(1)); }
    const sorted = this.items.slice().sort((a, b) => a.z - b.z);
    const key = sorted.map(x => this.items.indexOf(x)).join(',');
    if (key !== this.order){ this.order = key; sorted.forEach(x => this.layer.appendChild(x.grp)); }
  }
}

/* ---------- exercises ---------- */
const foot = (side, x = 121, z = 16, fy = 12) => ({ik:[x, G, z*side], k:[Math.cos(fy*D2R), 0, side*Math.sin(fy*D2R)], ft:FT, fy});
const goblet = (hip, t) => {
  const d = [Math.sin(t*D2R), -Math.cos(t*D2R), 0], fw = [Math.cos(t*D2R), Math.sin(t*D2R), 0];
  const sc = V.add(hip, d, LEN.lum + LEN.tho1 + LEN.tho2), c = V.add(V.add(sc, fw, 15), d, -15);
  return {aR:{ik:[c[0], c[1], 4], k:[0, 1, .45]}, aL:{ik:[c[0], c[1], -4], k:[0, 1, -.45]}};
};
// halo, keyed every 45 degrees of the bell's way around the head (0 = in front, 90 = right side, 180 = behind).
// Right hand and right elbow are authored; the left side mirrors them (left at angle a = right at -a).
// Hands are interpolated in cylinder coordinates around the head axis, so they travel around the head, never through it.
// Elbow keys follow the technique: low in front, out to the side, pointing up behind the head, and the far
// elbow rises past the ear so its forearm passes over the top of the head.
const HAXIS = [122, 0];
const HK = {
  hR:[[139, 36, 4.5], [135, 29, 15], [123, 11, 19], [112, 11, 16], [105, 16, 4.5], [110, 8, -7], [122, 4, -12], [133, 20, -11]],
  eR:[[130, 60, 24], [136, 48, 32], [138, 26, 34], [128, 6, 30], [122, 2, 17], [122, 2, 16], [123, 2, 16], [142, 16, 12]]
};
const mirK = keys => keys.map((_, i) => { const q = keys[(keys.length - i) % keys.length]; return [q[0], q[1], -q[2]]; });
const toCyl = keys => { let last = -Infinity;
  return keys.map(([x, y, z]) => { let az = Math.atan2(z, x - HAXIS[0]) / D2R; while (az < last) az += 360; last = az; return [Math.hypot(x - HAXIS[0], z - HAXIS[1]), az, y]; }); };
HK.hL = mirK(HK.hR); HK.eL = mirK(HK.eR);
const HC = {R:toCyl(HK.hR), L:toCyl(HK.hL)};
const ringV = (keys, a, unwrap) => { const n = keys.length, x = (a / (2*Math.PI)) * n, i = Math.floor(x), u = x - i, w = crw(u);
  return [0, 1, 2].map(c => [-1, 0, 1, 2].reduce((acc, o, j) => { const k = i + o, q = ((k % n) + n) % n; let v = keys[q][c];
    if (unwrap && c === 1) v += 360*Math.floor(k / n); return acc + v*w[j]; }, 0)); };
const cyl = ([r, az, y]) => [HAXIS[0] + r*Math.cos(az*D2R), y, HAXIS[1] + r*Math.sin(az*D2R)];
const HALO = {tilt:12, roll:7};
const haloPose = phase => {
  const a = phase*2*Math.PI;
  const hR = cyl(ringV(HC.R, a, true)), hL = cyl(ringV(HC.L, a, true));
  const eR = ringV(HK.eR, a), eL = ringV(HK.eL, a), sh = side => [120, 35, (SHW - 1)*side];
  // the bell continues the forearms: bottom up while the forearms point up in front, hanging while they point down behind
  const d = V.norm(V.add(V.norm(V.sub(hR, eR)), V.norm(V.sub(hL, eL))));
  return makePose({hip:[120, 94.6, 0], lR:foot(1, 121, 13), lL:foot(-1, 121, 13),
    h:HALO.tilt*(1 - Math.cos(a))/2, hl:-HALO.roll*Math.sin(a),
    aR:{ik:hR, k:V.sub(eR, sh(1))}, aL:{ik:hL, k:V.sub(eL, sh(-1))},
    bells:[{h:'B', w:8, d}]});
};
const haloLabel = phase => { const g = phase*360;
  return g < 35 || g >= 325 ? 'Die Glocke mit dem Boden nach oben vor dem Gesicht' : g < 140 ? 'Rechts am Kopf vorbei: der linke Oberarm geht ans linke Ohr, der Unterarm über den Kopf'
    : g < 220 ? 'Hinter dem Kopf hängt die Glocke umgedreht, beide Ellbogen zeigen nach oben' : 'Links am Kopf vorbei: der rechte Unterarm geht über den Kopf, dann zurück nach vorn'; };


/* ---------- joint-angle report, used by the tests ---------- */
function romReport(J){
  const deg = x => x / D2R, ang = (a, b) => deg(Math.acos(clamp(V.dot(V.norm(a), V.norm(b)), -1, 1)));
  const B = J.B, downT = V.scale(B.d, -1), downP = V.scale(V.norm(V.sub(J.spine[1], J.spine[0])), -1), o = {};
  for (const [s, side] of [['R', 1], ['L', -1]]){
    const ua = V.sub(J['el'+s], J['sh'+s]), fa = V.sub(J['ha'+s], J['el'+s]), th = V.sub(J['kn'+s], J['hp'+s]), sh = V.sub(J['an'+s], J['kn'+s]);
    const ft = V.sub(J['to'+s], J['an'+s]), u = V.norm(ua), t = V.norm(th);
    o['elbow'+s] = ang(ua, fa); o['knee'+s] = ang(th, sh);
    const out = V.dot(u, V.scale(B.Ls, side)), fw = V.dot(u, B.Fw), dn = V.dot(u, downT);
    // backward angles count only while the arm swings mostly forward and back, not when it is lifted out to the side
    const sag = Math.hypot(fw, dn) > .5;
    o['shExt'+s] = sag && fw < 0 && dn > 0 ? deg(Math.atan2(-fw, dn)) : 0;
    o['shCross'+s] = out < 0 && Math.abs(fw) > .2 ? deg(Math.asin(-out)) : 0;
    o['shOver'+s] = sag && dn < 0 && fw < 0 ? deg(Math.atan2(-fw, -dn)) : 0;
    o['handHead'+s] = -V.len(V.sub(J['ha'+s], J.head));
    const Lp = V.scale(B.Lp, side), Fp = B.Fp;
    o['hipFlex'+s] = deg(Math.atan2(V.dot(t, Fp), V.dot(t, V.scale(downP, 1))));
    // sideways in the frontal plane; with the thigh well forward (sitting, kneeling) the hip rotates instead, so it is not counted
    o['hipAbd'+s] = Math.abs(V.dot(t, Fp)) < .5 && V.dot(t, downP) > .5 ? deg(Math.atan2(V.dot(t, Lp), V.dot(t, downP))) : 0;
    o['dorsi'+s] = 90 - ang(ft, V.scale(sh, -1));
    const tn = V.norm(th), perp = v => V.sub(v, V.scale(tn, V.dot(v, tn)));
    // a knee only bends backward: the shin moves to the side of the leg opposite the toes
    // the toes point to the front of the shin: a foot on the back side means the knee bends the wrong way (or the foot is turned)
    const hn = V.cross(th, sh), front = V.len(hn) > 1e-3 ? V.cross(V.norm(sh), V.norm(hn)) : null;
    o['kneeRev'+s] = o['knee'+s] > 10 && front && V.dot(front, ft) < 0 ? o['knee'+s] : 0;
    // hands must stay outside the trunk
    o['handTorso'+s] = 8 - Math.min(...[0, 1, 2].map(i => segDist(J['ha'+s], J.spine[i], J.spine[i + 1])));
    const n = V.cross(th, sh);
    o['kneeAlign'+s] = o['knee'+s] > 20 && J['he'+s][1] > G + 1 && J['to'+s][1] > G + 1 ? deg(Math.asin(clamp(Math.abs(V.dot(V.norm(n), V.norm([ft[0], 0, ft[2]]))), 0, 1))) : 0;
  }
  return o;
}
