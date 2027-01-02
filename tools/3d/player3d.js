/* ================= player for the app's cards ================= */
const VIEWS3 = [['Seite', 0], ['Schräg', 35], ['Vorn', 90], ['Hinten', 180]];
const ease3 = t => .5 - .5*Math.cos(Math.PI*t);
// the movement of one exercise: which pose the figure has at a given time
class Move3 {
  constructor(def){
    this.def = def;
    if (def.proc){
      this.total = def.proc.period;
      this.frames = def.proc.steps.map(ph => Object.assign(def.proc.pose(ph), {label:def.proc.label(ph), ph}));
    } else {
      this.poses = {plain:prepare(def), loaded:def.loaded ? prepare({...def, frames:def.loaded}) : null};
      this.frames = this.poses.plain.frames; this.modes = this.poses.plain.modes;
      const n = this.frames.length;
      this.seq = def.pingpong ? [...Array(n).keys(), ...Array.from({length:Math.max(0, n - 2)}, (_, i) => n - 2 - i)] : [...Array(n).keys()];
      this.total = this.seq.reduce((a, i) => a + this.frames[i].hold + this.frames[i].dur, 0);
    }
  }
  poseAt(time){
    let t = ((time % this.total) + this.total) % this.total;
    if (this.def.proc){
      const ph = t / this.total, st = this.def.proc.steps;
      let idx = 0, best = 9; st.forEach((s, i) => { const d = Math.min(Math.abs(ph - s), 1 - Math.abs(ph - s)); if (d < best){ best = d; idx = i; } });
      return {P:this.def.proc.pose(ph), label:this.def.proc.label(ph), idx};
    }
    const S = this.seq, K = this.frames, n = S.length;
    for (let j = 0; j < n; j++){
      const f = K[S[j]];
      if (t < f.hold) return {P:f, label:f.label, idx:S[j]};
      t -= f.hold;
      if (t < f.dur){
        const nx = K[S[(j + 1) % n]], u = warp(t / f.dur, f.hold > 0, nx.hold > 0);
        const Q = [K[S[(j - 1 + n) % n]], f, nx, K[S[(j + 2) % n]]];
        const idx = t / f.dur < .15 ? S[j] : S[(j + 1) % n];
        return {P:blend(Q, crw(u), this.modes), label:K[idx].label, idx};
      }
      t -= f.dur;
    }
    return {P:K[0], label:K[0].label, idx:0};
  }
}
class Player3D extends Move3 {
  constructor(ex, root){
    const def = A3[ex.id]; super(def); this.ex = ex; this.root = root;
    const svg = root.querySelector('svg.fig'); svg.classList.add('f3');
    this.fig3 = new Fig3(svg, {mat:def.mat, band:def.band, loop:def.loop, props:def.props, walk:def.walk, pitch:def.pitch, top:def.top, wide:def.wide}); this.tick = 0; this.tickT = 0;
    this.theta = def.theta ?? 35; this.tween = null;
    this.fig3.w0 = [...new Set([...this.frames, ...(def.loaded || [])].flatMap(f => (f.bells || []).map(b => b.w)))].sort((a, b) => a - b);
    // the app draws a still frame through fig.draw; a jump resets the elbow memory so the pose is shown exactly
    this.fig = {draw:P => { this.fig3.state = {}; this.lastP = P; this.fig3.draw(P, this.theta); }};
    this.labelEl = root.querySelector('.phase'); this.btn = root.querySelector('.play');
    this.stepBtns = [...root.querySelectorAll('.step')]; this.viewBtns = [...root.querySelectorAll('.vw')];
    this.time = 0; this.playing = false; this.visible = false; this.cur = -1; this.curLabel = '';
    this.btn.addEventListener('click', () => this.playing ? this.pause() : this.play());
    this.stepBtns.forEach((bt, i) => bt.addEventListener('click', () => this.show(i)));
    this.viewBtns.forEach(bt => bt.addEventListener('click', () => {
      if (bt.dataset.th === 'spin') this.turnTo(this.theta + 360, 4); else this.turnTo(this.nearest(+bt.dataset.th), .5);
    }));
    let drag = null;
    svg.addEventListener('pointerdown', e => { drag = {x:e.clientX, th:this.theta}; this.tween = null; try { svg.setPointerCapture(e.pointerId); } catch (err) {} svg.classList.add('dragging'); });
    // while dragging, redraw at most once per screen frame
    let pend = false;
    svg.addEventListener('pointermove', e => { if (!drag) return; this.theta = drag.th - (e.clientX - drag.x)*.8;
      if (!pend){ pend = true; requestAnimationFrame(() => { pend = false; this.redraw(); this.updViews(); }); } });
    const end = () => { if (!drag) return; drag = null; svg.classList.remove('dragging'); this.theta = ((this.theta % 360) + 360) % 360; this.updViews(); };
    svg.addEventListener('pointerup', end); svg.addEventListener('pointercancel', end);
    this.updViews();
  }
  nearest(target){ let t = target; while (t - this.theta > 180) t -= 360; while (this.theta - t > 180) t += 360; return t; }
  turnTo(target, dur){
    const w = this.tween = {from:this.theta, to:target, t:0, dur}; let last = performance.now();
    const tick = now => {
      if (this.tween !== w) return;
      w.t = Math.min(1, w.t + Math.min(.05, (now - last)/1000) / w.dur); last = now;
      this.theta = lerp(w.from, w.to, ease3(w.t)); this.redraw(); this.updViews();
      if (w.t < 1) requestAnimationFrame(tick); else { this.tween = null; this.theta = ((this.theta % 360) + 360) % 360; this.updViews(); }
    };
    requestAnimationFrame(tick);
  }
  // show the weight chosen in the app: bells change colour, size and number, bars their plates, machines their stack.
  // Some mat exercises are held differently with a weight (def.loaded, same timing). An empty list keeps the last weight.
  setKg(list){
    const L = (list || []).slice().sort((a, b) => a - b), key = L.join(','); if (key === this.kgKey) return; this.kgKey = key;
    const look = () => this.fig3.w0.map(w => this.fig3.shown(w)).join(), before = look(); let same = !this.ex.mach;
    if (L.length) this.fig3.kg = L; else if (this.def.bodyKg) this.fig3.kg = [0];   // bodyKg: also done without a weight, then nothing is held
    if (this.poses && this.poses.loaded){
      const p = L.length ? this.poses.loaded : this.poses.plain;
      if (p.frames !== this.frames){ const i = this.frames.indexOf(this.lastP); same = false; this.frames = p.frames; this.modes = p.modes; this.fig3.state = {}; this.lastP = this.frames[i] || null; this.fig3.hideBells(!L.length); this.curLabel = ''; if (this.cur >= 0) this.setIdx(this.cur); }
    }
    if (same && look() === before) return;
    this.same = 0; this.redraw();
  }
  redraw(){ this.fig3.draw(this.lastP || this.poseAt(this.time).P, this.theta); }
  updViews(){ const a = ((this.theta % 360) + 360) % 360; this.viewBtns.forEach(b => { if (b.dataset.th !== 'spin') b.setAttribute('aria-pressed', String(Math.abs(a - +b.dataset.th) < 1.5)); }); }
  render(){
    const r = this.poseAt(this.time);
    // while a position is held the pose does not change: after a few frames (the elbows settle) there is nothing to redraw
    if (r.P === this.lastP && this.theta === this.lastTh && !this.fig3.ticks){ if (++this.same > 4) return; } else this.same = 0;
    this.lastP = r.P; this.lastTh = this.theta; this.fig3.draw(r.P, this.theta); this.setIdx(r.idx, r.label);
    if (this.fig3.ticks){
      // the ground slides by at walking speed, as seen from the current angle (still when walking toward you)
      const dt = this.time - this.tickT; this.tickT = this.time;
      if (dt > 0 && dt < .2) this.tick += dt*48*Math.cos(this.theta*D2R);
      this.fig3.ticks.setAttribute('stroke-dashoffset', this.tick.toFixed(1));
    }
  }
  setIdx(idx, label){
    label = label ?? this.frames[idx].label;
    if (idx === this.cur && label === this.curLabel) return;
    this.cur = idx; this.curLabel = label; this.labelEl.textContent = label;
    this.stepBtns.forEach((bt, i) => bt.setAttribute('aria-current', i === idx ? 'true' : 'false'));
  }
  play(){ this.playing = true; this.updBtn(); ensureLoop(); }
  pause(){ this.playing = false; this.updBtn(); }
  updBtn(){
    this.btn.innerHTML = this.playing
      ? '<svg viewBox="0 0 10 10" aria-hidden="true"><rect x="1" y="0" width="3" height="10" fill="currentColor"/><rect x="6" y="0" width="3" height="10" fill="currentColor"/></svg>Pause'
      : '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M1 0 L10 5 L1 10Z" fill="currentColor"/></svg>Abspielen';
  }
  show(i){
    this.pause();
    if (this.def.proc) this.time = this.def.proc.steps[i]*this.total;
    else { let t = 0; for (const j of this.seq){ const f = this.frames[j]; if (j === i){ this.time = t + f.hold*.5; break; } t += f.hold + f.dur; } }
    this.fig3.state = {}; this.render(); this.cur = -1; this.setIdx(i);
  }
}
const labels3 = id => { const d = A3[id]; return d.proc ? d.proc.steps.map(ph => d.proc.label(ph)) : d.frames.map(f => f.label); };
const viewsHTML3 = () => `<div class="views3" role="group" aria-label="Blickwinkel">${VIEWS3.map(([n, a]) => `<button type="button" class="vw" data-th="${a}">${n}</button>`).join('')}<button type="button" class="vw" data-th="spin">Rundum</button></div><p class="hint3">Oder waagerecht über die Figur ziehen, um sie zu drehen.</p>`;
return {has:id => !!A3[id], steps:id => A3[id].steps !== false, Player:Player3D, labels:labels3, views:viewsHTML3, note:id => A3[id] && A3[id].note, plates:platesFor, Stage:Stage3,
  test:{A3, Move3, Stage3, REST, FAM, wayTo, lowest, joints3, romReport, ROM, AVOID, V, RAD, prepare, Player3D}};
