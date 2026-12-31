/* ================= the big figure of the guided workout ================= */
// Between two exercises the figure does not jump: it moves from its last pose to the first pose of the next exercise, if necessary by way
// of a few resting poses (lying, sitting, on the side, on all fours …). For that every pose is taken apart into directions seen from the
// pelvis and the chest, which can be turned into each other whatever way the pose was written down.
const Q4 = {
  // rotation given by three axes (columns) as a quaternion, and back
  of:([x, y, z]) => { const t = x[0] + y[1] + z[2]; let q;
    if (t > 0){ const s = Math.sqrt(t + 1)*2; q = [s/4, (y[2] - z[1])/s, (z[0] - x[2])/s, (x[1] - y[0])/s]; }
    else if (x[0] > y[1] && x[0] > z[2]){ const s = Math.sqrt(1 + x[0] - y[1] - z[2])*2; q = [(y[2] - z[1])/s, s/4, (y[0] + x[1])/s, (z[0] + x[2])/s]; }
    else if (y[1] > z[2]){ const s = Math.sqrt(1 + y[1] - x[0] - z[2])*2; q = [(z[0] - x[2])/s, (y[0] + x[1])/s, s/4, (z[1] + y[2])/s]; }
    else { const s = Math.sqrt(1 + z[2] - x[0] - y[1])*2; q = [(x[1] - y[0])/s, (z[0] + x[2])/s, (z[1] + y[2])/s, s/4]; }
    return q; },
  axes:([w, x, y, z]) => [[1 - 2*(y*y + z*z), 2*(x*y + w*z), 2*(x*z - w*y)], [2*(x*y - w*z), 1 - 2*(x*x + z*z), 2*(y*z + w*x)], [2*(x*z + w*y), 2*(y*z - w*x), 1 - 2*(x*x + y*y)]],
  mix:(a, b, u) => { let d = a.reduce((s, v, i) => s + v*b[i], 0); const g = d < 0 ? -1 : 1; d = Math.min(1, d*g); const w = Math.acos(d), s = Math.sin(w), p = s < 1e-4 ? 1 - u : Math.sin((1 - u)*w)/s, q = s < 1e-4 ? u : Math.sin(u*w)/s;
    const o = a.map((v, i) => v*p + b[i]*q*g), l = Math.hypot(...o); return o.map(v => v/l); }
};
// from one direction to another along the shortest arc; two opposite directions go by way of `via`
const arc = (a, b, u, via) => { const d = clamp(V.dot(a, b), -1, 1);
  if (d < -.985){ let n = V.sub(via, V.scale(a, V.dot(via, a))); if (V.len(n) < .2) n = V.cross(a, Math.abs(a[0]) < .8 ? [1, 0, 0] : [0, 1, 0]); n = V.norm(n); return u < .5 ? arc(a, n, u*2, via) : arc(n, b, u*2 - 1, via); }
  const w = Math.acos(d), s = Math.sin(w); return s < 1e-4 ? b : V.add(V.scale(a, Math.sin((1 - u)*w)/s), b, Math.sin(u*w)/s); };
const into = (M, v) => M.map(a => V.dot(a, v)), out = (M, v) => V.add(V.add(V.scale(M[0], v[0]), M[1], v[1]), M[2], v[2]);
const SIDES = ['R', 'L'], JOINTS = ['head', 'sc', 'hip', ...['sh', 'el', 'ha', 'fi', 'hp', 'kn', 'an', 'to', 'he'].flatMap(k => SIDES.map(s => k + s))];
// the same joints seen in another way: map(point) for places, dir(vector) for directions
const mapJ = (J, map, dir) => { const o = {spine:J.spine.map(map), noseDir:dir(J.noseDir), B:{}, car:J.car}; for (const k of JOINTS) o[k] = map(J[k]); for (const k in J.B) o.B[k] = dir(J.B[k]); return o; };
const mirrorJ = J => mapJ(J, p => [p[0], p[1], -p[2]], v => [v[0], v[1], -v[2]]);                      // the other side of the body works
const turnJ = J => mapJ(J, p => [240 - p[0], p[1], -p[2]], v => [-v[0], v[1], -v[2]]);                  // half a turn on the floor
// a mirrored figure calls its left arm "R"; for moving on the names are put right again
const renameJ = J => { const o = {...J, B:{...J.B, Ls:V.scale(J.B.Ls, -1), Lp:V.scale(J.B.Lp, -1)}}; for (const k of JOINTS) if (/[RL]$/.test(k)) o[k] = J[k.slice(0, -1) + (k.slice(-1) === 'R' ? 'L' : 'R')]; return o; };
const RADJ = {head:11, kn:5.9, an:3.9, to:2.6, he:3.8}, ARMR = {el:4.2, ha:3.2, fi:3};
const lowest = (J, trunk) => { let m = -1e9; for (const k of trunk ? ['head'] : JOINTS){ const r = RADJ[k] ?? RADJ[k.slice(0, -1)]; if (r) m = Math.max(m, J[k][1] + r); } [9.5, 8.5, 9.5, 9].forEach((r, i) => m = Math.max(m, J.spine[i][1] + r)); return m; };
function rigOf(J){
  const dir = (a, b) => V.norm(V.sub(b, a)), Mp = [J.B.Lp, dir(J.spine[0], J.spine[1]), J.B.Fp], Mt = [J.B.Ls, dir(J.spine[1], J.spine[2]), J.B.Fw];
  const r = {car:J.car, hip:J.hip, qp:Q4.of(Mp), qt:Q4.of(Mt), hd:into(Mt, dir(J.sc, J.head)), nd:into(Mt, J.noseDir), low:lowest(J), lowT:lowest(J, true)}; for (const k in ARMR) for (const s of SIDES) r['y' + k + s] = J[k + s][1];
  for (const s of SIDES){
    r['a' + s] = {o:into(Mt, V.sub(J['sh' + s], J.sc)), u:into(Mt, dir(J['sh' + s], J['el' + s])), f:into(Mt, dir(J['el' + s], J['ha' + s])), lu:V.len(V.sub(J['el' + s], J['sh' + s])), lf:V.len(V.sub(J['ha' + s], J['el' + s]))};
    r['l' + s] = {u:into(Mp, dir(J['hp' + s], J['kn' + s])), f:into(Mp, dir(J['kn' + s], J['an' + s])), t:into(Mp, dir(J['an' + s], J['to' + s])), lt:V.len(V.sub(J['to' + s], J['an' + s])), lu:V.len(V.sub(J['kn' + s], J['hp' + s])), lf:V.len(V.sub(J['an' + s], J['kn' + s]))};
  }
  return r;
}
function mixRig(a, b, u){
  const Mp = Q4.axes(Q4.mix(a.qp, b.qp, u)), Mt = Q4.axes(Q4.mix(a.qt, b.qt, u)), hip = V.lerp(a.hip, b.hip, u), dL = Mp[1], dT = Mt[1], FWD = [0, 0, 1], num = (k, m) => lerp(a[k][m], b[k][m], u);
  const J = {car:lerp(a.car, b.car, u), hip, spine:[hip], B:{d:dT, Ls:Mt[0], Lp:Mp[0], Fw:Mt[2], Fp:Mp[2]}}, S = J.spine; S.push(V.add(hip, dL, LEN.lum)); S.push(V.add(S[1], dT, LEN.tho1)); S.push(V.add(S[2], dT, LEN.tho2)); J.sc = S[3];
  J.head = V.add(J.sc, out(Mt, arc(a.hd, b.hd, u, FWD)), LEN.neck); J.noseDir = out(Mt, arc(a.nd, b.nd, u, [0, 1, 0]));
  for (const s of SIDES){
    const A = 'a' + s, L = 'l' + s, side = s === 'R' ? 1 : -1;
    // arms swing past the front of the body, legs past the front or, for a shin, past the back
    J['sh' + s] = V.add(J.sc, out(Mt, V.lerp(a[A].o, b[A].o, u))); J['el' + s] = V.add(J['sh' + s], out(Mt, arc(a[A].u, b[A].u, u, V.norm([.5*side, 0, 1]))), num(A, 'lu'));
    const fd = out(Mt, arc(a[A].f, b[A].f, u, V.norm([.3*side, 0, 1]))); J['ha' + s] = V.add(J['el' + s], fd, num(A, 'lf')); J['fi' + s] = V.add(J['ha' + s], fd, LEN.hand);
    J['hp' + s] = V.add(hip, Mp[0], 8*side); J['kn' + s] = V.add(J['hp' + s], out(Mp, arc(a[L].u, b[L].u, u, FWD)), num(L, 'lu')); J['an' + s] = V.add(J['kn' + s], out(Mp, arc(a[L].f, b[L].f, u, [0, 0, -1])), num(L, 'lf'));
    const t = out(Mp, arc(a[L].t, b[L].t, u, FWD)), lt = num(L, 'lt'); J['to' + s] = V.add(J['an' + s], t, lt); J['he' + s] = V.add(J['an' + s], t, -4.5*lt/LEN.ft);
  }
  // the lowest point stays on the mat all the way
  // … that is the trunk while lying or sitting: then the feet are put on the mat, instead of pushing the body up
  const flat = a.hip[1] > 162 && b.hip[1] > 162, up = flat ? lerp(a.lowT, b.lowT, u) - lowest(J, true) : lerp(a.low, b.low, u) - lowest(J), o = mapJ(J, p => [p[0], p[1] + up, p[2]], v => v);
  // an arm that would dip into the mat on its way is laid on top of it
  for (const k in ARMR) for (const s of SIDES) o[k + s][1] = Math.min(o[k + s][1], Math.max(MATY - ARMR[k], a['y' + k + s], b['y' + k + s]));
  if (flat) for (const s of SIDES){
    const an = o['an' + s], kn = o['kn' + s], hp = o['hp' + s]; if (kn[1] > MATY - RADJ.kn) kn[1] = MATY - RADJ.kn;
    if (an[1] > MATY - 3.9){ const d = V.sub(o['to' + s], an), q = ik3(hp, [an[0], MATY - 3.9, an[2]], LEN.th, LEN.sh, V.add(V.sub(kn, hp), [0, -1, 0]), ROM.knee), m = V.sub(q.end, an); o['kn' + s] = q.mid; o['an' + s] = q.end; o['to' + s] = V.add(q.end, d); o['he' + s] = V.add(o['he' + s], m); }
    for (const k of ['kn', 'to', 'he']) o[k + s][1] = Math.min(o[k + s][1], MATY - RADJ[k]);
  }
  return o;
}

/* resting poses; the first two lie with the head to the left, the others with the head to the right: in between the figure is turned by half a turn
   and the camera with it, which looks the same */
const armsBy = {aR:{ik:[139, 179, 25], k:[0, -1, .4]}, aL:{ik:[139, 179, -25], k:[0, -1, -.4]}}, breath = (a, b) => [{...a, bells:[], hold:.3, dur:2, label:''}, {...a, ...b, bells:[], hold:.5, dur:2.6, label:''}];
const REST = {
  S:{theta:28, frames:breath({hip:[137, 173, 0], t:270, h:272, lR:planted([137, 173, 0], 1), lL:planted([137, 173, 0], -1), ...armsBy}, {bend:-3})},
  T:{theta:30, frames:breath({hip:[104, 173, 0], t:358, h:2, ...bothL({a:[84, 98], b:[8, 4], ft:8}), aR:{ik:[116, 173, 22], k:[-1, 0, .3]}, aL:{ik:[116, 173, -22], k:[-1, 0, -.3]}}, {t:360, bend:-4, h:0})},
  L:{theta:30, frames:breath({...CLB, ...clamAt(0)}, {bend:-2})},
  P:{theta:28, frames:breath({...PRN, ...curl(90, 90), h:92, aR:swH(25), aL:swH(-25)}, {...curl(89.5, 88), h:91})},
  Q:{theta:28, frames:breath({...QP, h:92}, {bend:3, h:95})},
  K:{theta:35, frames:breath({...KNL, ...armsAt(178, 8, 170, 6)}, {bend:-3, h:-2})},
  // for the mobility exercises: on one knee with the right foot in front, and standing
  H:{theta:25, frames:breath({hip:[104, 134, 0], t:0, h:0, lR:{ik:[146, GM, 12], k:[1, 0, .1], ft:FT}, lL:{a:[185.3, 278], b:[0, 0], ft:228, fs:.6}, ...armsAt(178, 8, 170, 6)}, {bend:-3, h:-2})},
  U:{theta:35, frames:breath({hip:[120, 94.6, 0], t:0, h:0, ...stand(121, 12, 8), ...armsAt(180, 8, 174, 5)}, {bend:-3, h:-2})},
  // on the reformer: lying, hands on the foot bar, kneeling to the bar and to the pulleys, on the box, beside it, standing on it, sitting sideways
  RL:{...RF, props:reformer(), frames:breath({...lie(72), ...feetOn(20), ...along}, {bend:-3})},
  RH:{...RF, props:reformer(), frames:breath({...kst(71, -30, 50, 72, 92)}, {h:96})},
  RK:{...RF, theta:40, props:reformer(), frames:breath(knA(72, armsAt(178, 8, 170, 6)), {bend:-3, h:-2})},
  RP:{...RF, theta:30, props:reformer({flip:true}), frames:breath(knB(72, armsAt(178, 8, 170, 6)), {bend:-3, h:-2})},
  RB:{...RF, props:reformer({flip:true, box:true}), frames:breath(pullB(72, 90, 90, 92, armsAt(150, 10, 175, 5)), {h:90})},
  RF:{...RF, theta:30, props:reformer(beside), frames:breath(scoot(71, 146, 102.5, 40), {h:52})},
  RX:{...RF, theta:15, props:reformer({bar:false, on:['anR', 'toR', 'heR']}), frames:breath(splitS(72), {bend:-2})},
  RS:{...RF, theta:12, props:reformer(), frames:breath(merm(72, 1, 0, 78, {D1:V.norm([-.35, 1, .1]), D2:V.norm([.1, 1, .5])}), {bend:3})}
};
const REST_TOP = {S:110, T:80, L:95, P:115, Q:100, K:34, H:34, U:-2, RL:60, RH:55, RK:-2, RP:-2, RB:50, RF:15, RX:-40, RS:15}, FAM = {sup:'S', sit:'T', side:'L', prone:'P', quad:'Q', kneel:'K', half:'H', stand:'U', rl:'RL', rh:'RH', rk:'RK', rp:'RP', rb:'RB', rf:'RF', rx:'RX', rs:'RS'}, onRf = f => f[0] === 'R', NEXT = {T:['S', 'U'], S:['T', 'L'], L:['Q', 'P', 'S'], P:['Q', 'L'], Q:['K', 'H', 'P', 'L'], K:['Q', 'H'], H:['K', 'Q', 'U'], U:['H', 'T']}, HEADL = 'TS';
const restJ = n => { const J = joints3(prepare(REST[n]).frames[0], null); return n === 'U' ? onMat(J) : J; };
const wayTo = (a, b) => { const q = [[a]]; while (q.length){ const w = q.shift(), n = w[w.length - 1]; if (n === b) return w; for (const m of NEXT[n]) if (!w.includes(m) && (n + m !== 'UT' && n + m !== 'TU' || a === 'U' || b === 'U')) q.push([...w, m]); } return [a, b]; };      // straight from standing to sitting only from or to standing

// the standing poses belong to the floor, here the feet are on the mat, which is a little higher
const onMat = J => mapJ(J, p => [p[0], p[1] - (G - GM), p[2]], v => v), onFeet = (id, pos) => id === 'U' || pos === 'stand';
// how far up an exercise reaches, for those that do not say it themselves
const topOf = def => Math.floor(Math.min(...(def.proc ? new Move3(def).frames : prepare(def).frames).map(P => { const J = joints3(P, null); return Math.min(J.head[1] - 12, J.haR[1] - 5, J.haL[1] - 5); })) - 4);

class Stage3 {
  // host: the box for the pictures. Every exercise draws in a picture of its own, only one of them is shown
  constructor(host){ this.host = host; this.figs = {}; this.cur = null; this.trip = null; this.time = 0; this.theta = 30; this.pitch = 14; this.dir = 1; }
  fig(id, pos){
    if (this.figs[id]) return this.figs[id];
    const def = REST[id] || A3[id], rf = !!def.wide, svg = el('svg', {class:'fig f3 gfig off', 'aria-hidden':'true'}, this.host);
    const f = new Fig3(svg, {mat:rf ? null : {x0:8, x1:232, w:44}, band:def.band, props:def.props, pitch:14, wide:def.wide}); if (f.mat) f.mat.classList.add('gmat');
    const top = def.top ?? REST_TOP[id] ?? topOf(def), zm = Math.max(1, (200 - top)/170);
    f.w0 = []; return this.figs[id] = {zm, id, svg, f, def, up:onFeet(id, pos), move:new Move3(def), theta:def.theta ?? 30, pitch:Math.max(12, def.pitch || 0), y0:(top + (rf ? 200 : 196))/2 - 85*zm};
  }
  // drop pictures that are no longer needed
  keep(ids){ for (const k in this.figs) if (!ids.includes(k) && this.figs[k] !== this.cur){ this.figs[k].svg.remove(); delete this.figs[k]; } }
  poseJ(g, t, flip, state){ const P = g.move.poseAt(t).P, J0 = joints3(P, state), J = g.up ? onMat(J0) : J0; g.bells = P.bells || []; return flip ? mirrorJ(J) : J; }
  draw(g, J){ g.f.pitch = this.pitch; SA(g.svg, 'viewBox', `${(120 - 120*this.zm).toFixed(1)} ${this.y0.toFixed(1)} ${(240*this.zm).toFixed(1)} ${(170*this.zm).toFixed(1)}`); g.f.draw({J, bells:g.bells || []}, this.theta); this.J = J; if (g.f.bells.length && !g.bell){ g.bell = true; g.f.bells.forEach(b => b.grp.classList.add('pr')); } }
  reveal(g, bare){ if (this.shown !== g){ if (this.shown) this.shown.svg.classList.add('off'); g.svg.classList.remove('off'); this.shown = g; } g.svg.classList.toggle('bare', bare); }
  // id: an exercise or a resting pose (S, T, L, P, Q, K); pos: its starting position; flip: the other side works
  go(id, pos, flip, kg, {jump = false, wait = 0} = {}){
    const g = this.fig(id, pos), fam = FAM[pos] || pos; if (kg) g.f.kg = kg;
    const end = {g, fam, flip:!!flip}, th = flip ? 180 - g.theta : g.theta;
    if (jump || !this.cur){ this.cur = g; this.at = end; this.trip = null; this.time = 0; this.theta = th; this.pitch = g.pitch; this.y0 = g.y0; this.zm = g.zm; g.f.state = {}; this.reveal(g, false); this.draw(g, this.poseJ(g, 0, end.flip, g.f.state)); return; }
    // on and around the reformer the figure cannot move through the machine: between two positions the picture fades over instead
    if ((onRf(fam) || onRf(this.at.fam)) && (this.at.fam !== fam || this.at.flip !== end.flip || this.trip)){ this.trip = {g, fade:true, t:-wait, dur:.9, end, legs:[{to:fam}], i:0, old:this.shown}; this.shown.svg.classList.add('bare'); return; }
    // on the way every pose has its arms and legs named properly; the leg of a trip that is cut short says where the figure is
    const T = this.trip, J = !T && this.at.flip ? renameJ(this.J) : this.J, from = T ? T.legs[T.i].to : this.at.fam, side = T ? T.end.flip : this.at.flip, goal = this.poseJ(g, 0, end.flip, null);
    // from one side to the other over the back; a second exercise on the same side goes there directly
    const way = from === 'L' && fam === 'L' && side !== end.flip ? ['S', 'L'] : from === fam ? [fam] : wayTo(from, fam).slice(1), legs = [];
    let a = rigOf(J), prev = from, turns = 0;
    // from standing to sitting it needs no turn
    way.forEach((n, i) => {
      if (HEADL.includes(prev) !== HEADL.includes(n) && ![prev, n].includes('U')){ a = rigOf(turnJ(mixRig(a, a, 1))); turns++; }
      const b = rigOf(i === way.length - 1 ? end.flip ? renameJ(goal) : goal : restJ(n));
      const turn = Math.max(...['qp', 'qt'].map(k => 2*Math.acos(Math.min(1, Math.abs(a[k].reduce((s, v, m) => s + v*b[k][m], 0))))));
      const reach = Math.max(...SIDES.flatMap(s => [['a' + s, 'u'], ['l' + s, 'u'], ['l' + s, 'f']]).map(([k, m]) => Math.acos(clamp(V.dot(a[k][m], b[k][m]), -1, 1))));
      legs.push({a, b, to:n, th:180*turns, dur:clamp(.6 + .6*Math.max(turn, reach*.85), .8, 2)}); a = b; prev = n;
    });
    // th: the camera angle that belongs to the half turns so far; the camera itself takes the shorter way round
    let th1 = th - 180*turns; const th0 = this.theta; while (th1 - th0 > 180) th1 -= 360; while (th1 - th0 < -180) th1 += 360;
    // … and does not swing faster than 80 degrees a second
    const need = Math.abs(th1 - th0)/80, sum = legs.reduce((s, l) => s + l.dur, 0); if (sum < need) for (const l of legs) l.dur *= need/sum;
    this.trip = {g, legs, i:0, t:-wait, dur:Math.max(sum, need), th0, th1, p0:this.pitch, y0:this.y0, zm:this.zm, end};
    this.shown.svg.classList.add('bare');
  }
  get moving(){ return !!this.trip; }
  tick(dt){
    const T = this.trip;
    if (!T){ this.time += dt*this.dir; const g = this.cur; this.draw(g, this.poseJ(g, this.time, this.at.flip, g.f.state)); return; }
    T.t += dt; if (T.t < 0) return;                         // the equipment fades out before the figure sets off
    if (T.fade){
      const h = T.dur/2, g = T.g; if (T.t < h){ T.old.svg.style.opacity = (1 - T.t/h).toFixed(2); return; }
      if (this.shown !== g || !T.set){ T.set = true; T.old.svg.style.opacity = ''; this.cur = g; this.at = T.end; this.time = 0; this.theta = T.end.flip ? 180 - g.theta : g.theta; this.pitch = g.pitch; this.y0 = g.y0; this.zm = g.zm; g.f.state = {}; this.reveal(g, false); this.draw(g, this.poseJ(g, 0, T.end.flip, g.f.state)); }
      g.svg.style.opacity = T.t < T.dur ? ((T.t - h)/h).toFixed(2) : ''; if (T.t >= T.dur) this.trip = null; return;
    }
    this.cur = T.g; this.reveal(T.g, true);
    const k = clamp(T.t/T.dur, 0, 1), e = k*k*(3 - 2*k); let t = T.t; T.i = 0; while (T.i < T.legs.length - 1 && t >= T.legs[T.i].dur) t -= T.legs[T.i++].dur;
    const l = T.legs[T.i], u = clamp(t/l.dur, 0, 1); this.pitch = lerp(T.p0, T.g.pitch, e); this.y0 = lerp(T.y0, T.g.y0, e); this.zm = lerp(T.zm, T.g.zm, e); this.theta = lerp(T.th0, T.th1, e) + l.th;
    if (T.t >= T.dur){
      this.trip = null; this.at = T.end; this.time = 0; this.theta = ((T.end.flip ? 180 - T.g.theta : T.g.theta) % 360 + 360) % 360; this.pitch = T.g.pitch; this.y0 = T.g.y0; this.zm = T.g.zm; T.g.f.state = {};
      this.reveal(T.g, false); this.draw(T.g, this.poseJ(T.g, 0, this.at.flip, T.g.f.state)); return;
    }
    this.draw(T.g, mixRig(l.a, l.b, u*u*(3 - 2*u)));
  }
  finish(){ if (this.trip){ const T = this.trip; T.t = T.dur; this.tick(0); } }
}
