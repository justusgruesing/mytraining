/* ---------- gym machines ---------- */
// Colours: grey frame, blue pads, dark weight stack, orange for the part you move.
// Parts given as functions of the joints (J => …) follow the hands or feet.
const mid = (a, b) => V.lerp(a, b, .5);
const off = (p, x = 0, y = 0, z = 0) => [p[0] + x, p[1] + y, p[2] + z];
const rod = (a, b, r = 2.4, cls = 'm-fr', o = {}) => Object.assign({a, b, r, cls}, o);
// a straight bar in n short pieces (bar), so that each can pass in front of one body part and behind the next
const bars = (n, a, b, o = {}) => Array.from({length:n}, (_, i) => rod((J, kg) => V.lerp(a(J, kg), b(J, kg), i/n), (J, kg) => V.lerp(a(J, kg), b(J, kg), (i + 1)/n), 1.9, 'm-mv', {bar:true, ...o}));
const slab = (prism, w, cls = 'm-pa', o = {}) => Object.assign({prism, w:Array.isArray(w) ? w : [-w, w], cls}, o);
// Plates for a weight, largest first: [kg, radius, thickness, face, edge, hub] in the usual competition colours.
const PLATES = [[20, 20, 5.2, '#2D6CD2', '#2556A6', '#DCE6F6'], [15, 18.5, 4.8, '#F0B400', '#C39200', '#FFF3CC'], [10, 16, 4.4, '#2E9A55', '#247A43', '#D3EEDD'],
  [5, 12, 3.6, '#C9CED3', '#A3AAB1', '#7E8790'], [2.5, 9.5, 3, '#D5392B', '#AB2D22', '#F8D9D5'], [1.25, 7.5, 2.6, '#8B939C', '#6B727A', '#D5D9DD']];
const plateMemo = {};
// the plates that make up kg on one side, each with its place a…b along the bar; rest is what no plate covers
const platesFor = kg => {
  if (plateMemo[kg]) return plateMemo[kg];
  const list = []; let left = Math.max(0, kg), pos = 0;
  for (const [w, r, th, ...tint] of PLATES) while (left >= w - 1e-6){ list.push({w, r, tint, a:pos, b:pos + th}); pos += th + .5; left -= w; }
  const k = Math.min(1, 48/(pos || 1)); for (const p of list){ p.a *= k; p.b *= k; }   // very heavy: thinner plates, so that the bar stays in the picture
  return (plateMemo[kg] = {list, rest:left, end:pos*k});
};
const MAXP = 15;
// one side's plates as parts: side(kg) is the weight on that side, place(J, kg, d) the point d along the bar outside the grip
const plateParts = (side, place, scale = () => 1, o = {}) => Array.from({length:MAXP}, (_, i) => {
  const pl = kg => platesFor(side(kg)).list[i];
  return Object.assign({on:kg => !!pl(kg), cyl:[(J, kg) => place(J, kg, pl(kg).a), (J, kg) => place(J, kg, pl(kg).b)], r:kg => pl(kg).r*scale(pl(kg)), tint:kg => pl(kg).tint}, o); });
// weight stack at x in a tall frame; up(J) says how far the picked plates are lifted. The heavier the weight, the more
// plates come along; the number rides on them.
const stack = (x, up, top = 34) => {
  const lift = J => clamp(up(J), 0, 118 - top), picked = kg => 9 + 46*clamp(kg/130, 0, 1), o = {fade:58, ref:[x, 0, 0]};   // see-through only when it stands right between you and the figure
  return [rod([x, 187, -14], [x, top, -14], 2.2, 'm-fr', o), rod([x, 187, 14], [x, top, 14], 2.2, 'm-fr', o), rod([x, top, -14], [x, top, 14], 2.6, 'm-fr', o),
    slab((J, kg) => { const y = 131.5 + picked(kg); return [[x - 9, y], [x + 9, y], [x + 9, 187], [x - 9, 187]]; }, 10, 'm-st', {...o, on:kg => picked(kg) < 53}),
    slab((J, kg) => { const y = 130 - lift(J), h = picked(kg); return [[x - 9, y], [x + 9, y], [x + 9, y + h], [x - 9, y + h]]; }, 10, 'm-st', {...o, rail:14, num:kg => String(kg).replace('.', ',')}),
    rod(J => [x, 128 - lift(J), 0], [x, top, 0], .9, 'm-cab', o)];
};
// seat with a post, and a backrest that follows the lean of the trunk
const seat = (x0, x1, y = 146, w = 15) => [slab([[x0, y], [x1, y], [x1, y + 7], [x0, y + 7]], w), rod([(x0 + x1)/2, y + 9, 0], [(x0 + x1)/2, 186, 0], 3.4, 'm-fr', {dz:-4})];
const backrest = (hip, t, u0 = 4, u1 = 58, w = 14) => {
  const u = torsoDir(t, 0), f = [Math.cos(t*D2R), Math.sin(t*D2R), 0], P = (a, b) => { const q = V.add(V.add(hip, u, a), f, -b); return [q[0], q[1]]; };
  return slab([P(u0, 11.5), P(u1, 11.5), P(u1, 18), P(u0, 18)], w, 'm-pa', {dz:-3, fade:20});
};
const base = (x0, x1) => rod([x0, 186, 0], [x1, 186, 0], 2.4, 'm-fr', {dz:-6});
// legs of a seated person, feet flat on the floor
const sitLegs = (x, z = 12) => ({lR:{ik:[x, G, z], k:[1, -1, .1], ft:FT, fy:8}, lL:{ik:[x, G, -z], k:[1, -1, -.1], ft:FT, fy:8}});
const two = (f, k) => ({aR:{ik:[f[0], f[1], f[2]], k:[k[0], k[1], k[2]]}, aL:{ik:[f[0], f[1], -f[2]], k:[k[0], k[1], -k[2]]}});
const grips = (dx, dy, dz, r = 2.6) => ['R', 'L'].map(s => rod(J => off(J['ha' + s], -dx, -dy, -dz), J => off(J['ha' + s], dx, dy, dz), r, 'm-mv'));
const levers = (px, py, pz, r = 2.4) => [['R', 1], ['L', -1]].map(([s, k]) => rod([px, py, pz*k], J => J['ha' + s], r, 'm-mv', {dz:-5}));

// lat pulldown: thighs under the roller, the bar comes down in front of the face to the upper chest
const LATH = [102, 138, 0];
A3.latpull = {theta:35, props:[...seat(84, 118), ...stack(202, J => (mid(J.haR, J.haL)[1] - 28)*.95, -34),
    rod([202, -34, 0], [110, -34, 0], 2.6, 'm-fr', {fade:60}), rod([110, -34, -1], [110, -34, 1], 4.2, 'm-st'),
    rod([110, -30, 0], J => off(mid(J.haR, J.haL), 1, -3), .9, 'm-cab'),
    rod(J => off(J.haR, 1, -2, 9), J => off(J.haL, 1, -2, -9), 2.1, 'm-mv'),
    rod([131, 125, -17], [131, 125, 17], 5.2, 'm-pa'), rod([146, 128, 0], [131, 125, 0], 2.2), rod([146, 128, 0], [146, 186, 0], 2.4, 'm-fr', {dz:-4}), base(100, 202)],
  note:'Dreh auf „Vorn“ oder „Hinten“: Dann siehst du, wie die Ellbogen nach unten zu den Rippen ziehen.', frames:[
  {hip:LATH, t:-5, h:0, ...sitLegs(145), ...two([108, 28, 33], [.3, .4, 1]), bells:[], hold:.35, dur:1, label:'Oben: die Arme lang, die Oberschenkel fest unter dem Polster'},
  {hip:LATH, t:-14, h:-6, ...sitLegs(145), ...two([106, 92, 34], [-.35, 1, .45]), bells:[], hold:.45, dur:1.6, label:'Die Stange vor dem Gesicht zur oberen Brust ziehen, Ellbogen Richtung Rippen'}
]};

// seated row with a chest pad
const ROWH = [96, 138, 0];
A3.rowmachine = {theta:35, props:[...seat(78, 112), slab([[112.5, 82], [118.5, 82], [118.5, 112], [112.5, 112]], 9, 'm-pa', {fade:40}), rod([119, 98, 0], [160, 98, 0], 2.2, 'm-fr', {fade:40}), rod([160, 98, 0], [160, 186, 0], 2.4, 'm-fr', {fade:40}),
    ...levers(176, 184, 20), ...grips(0, 7, 0), ...stack(206, J => (156 - J.haR[0])*1.1), base(94, 206)], frames:[
  {hip:ROWH, t:4, h:2, ...sitLegs(139), ...two([156, 93, 17], [-.2, 1, .3]), bells:[], hold:.3, dur:.9, label:'Brust am Polster, die Arme lang nach vorn'},
  {hip:ROWH, t:2, h:0, ...sitLegs(139), ...two([111, 106, 25], [-1, .35, .35]), bells:[], hold:.5, dur:1.5, label:'Griffe zu den Rippen ziehen, die Schulterblätter zusammen'}
]};

// chest press
const CPH = [100, 138, 0];
A3.chestpress = {theta:35, props:[...seat(80, 114), backrest(CPH, -6), ...levers(138, 184, 31), ...grips(0, 0, 6), ...stack(46, J => (J.haR[0] - 122)*1.2), rod([46, 120, 0], [78, 120, 0], 2.4, 'm-fr', {dz:-6, fade:58}), base(46, 138)], frames:[
  {hip:CPH, t:-6, h:-2, ...sitLegs(143), ...two([122, 95, 33], [-.45, .5, 1]), bells:[], hold:.3, dur:.9, label:'Griffe auf Brusthöhe, der Rücken am Polster'},
  {hip:CPH, t:-6, h:-2, ...sitLegs(143), ...two([151, 90, 23], [-.1, .5, 1]), bells:[], hold:.35, dur:1.5, label:'Nach vorn drücken, die Ellbogen nicht ganz durchstrecken'}
]};

// butterfly: each lever turns around an upright axis above the shoulder, so the hands travel on an arc of radius BFR; o is
// the opening angle (90 = straight out to the side, 0 = straight ahead), the elbows keep the same slight bend all the way
const BFS = tor(CPH, -6, 0, 54), BFR = 56, BFY = 38;
const fly = o => { const c = Math.cos(o*D2R), s = Math.sin(o*D2R); return two([BFS[0] + BFR*c, 91, 18 + BFR*s], [-s, .45, c]); };
const flyArms = ['R', 'L'].flatMap((s, i) => { const k = i ? -1 : 1, axis = () => [BFS[0], BFY, 18*k], top = J => [J['ha' + s][0], BFY, J['ha' + s][2]];
  return [...bars(3, axis, top, {r:2.4}), ...bars(3, top, J => off(J['ha' + s], 0, 8), {r:2.4}), rod([BFS[0], BFY - 3, 18*k], [BFS[0], BFY + 3, 18*k], 4, 'm-fr')]; });
A3.butterfly = {theta:50, pingpong:true, props:[...seat(80, 114), backrest(CPH, -6), ...flyArms, rod([BFS[0], BFY, -18], [BFS[0], BFY, 18], 2.6), rod([46, BFY, 0], [BFS[0], BFY, 0], 2.6, 'm-fr', {dz:-6}),
    ...stack(46, J => (J.haR[0] - BFS[0] - 2)*.95, BFY), rod([46, 120, 0], [78, 120, 0], 2.4, 'm-fr', {dz:-6, fade:58}), base(46, 112)], note:'Von vorn siehst du den Bogen der Arme am besten.', frames:[
  {hip:CPH, t:-6, h:-3, ...sitLegs(143), ...fly(88), bells:[], hold:.3, dur:.75, label:'Die Arme offen auf Brusthöhe, die Ellbogen leicht gebeugt'},
  {hip:CPH, t:-6, h:-3, ...sitLegs(143), ...fly(40), bells:[], hold:0, dur:.75, label:'In einem weiten Bogen nach vorn führen, der Ellbogenwinkel bleibt gleich'},
  {hip:CPH, t:-6, h:-3, ...sitLegs(143), ...fly(-14), bells:[], hold:.5, dur:.9, label:'Vor der Brust zusammenführen und kurz anspannen'}
]};

// shoulder press
A3.shoulderpress = {theta:35, props:[...seat(80, 114), backrest(CPH, -5), ...levers(56, 66, 36), ...grips(0, 0, 6), rod([56, 66, -36], [56, 66, 36], 2.4, 'm-fr', {fade:58}), ...stack(44, J => (72 - J.haR[1])*1.3, 26), base(44, 112)], frames:[
  {hip:CPH, t:-5, h:-2, ...sitLegs(143), ...two([110, 73, 37], [.25, 1, .3]), bells:[], hold:.3, dur:.9, label:'Griffe neben den Schultern, die Ellbogen unter den Händen'},
  {hip:CPH, t:-5, h:-4, ...sitLegs(143), ...two([103, 29, 28], [.3, .5, 1]), bells:[], hold:.35, dur:1.5, label:'Nach oben drücken, ohne ins Hohlkreuz zu gehen'}
]};

// leg press, 45 degrees: the sled runs along d, the toes point along LPU
const LPH = [92, 150, 0], LPD = [Math.SQRT1_2, -Math.SQRT1_2, 0], LPU = [-Math.SQRT1_2, -Math.SQRT1_2, 0], LPT = -55;
const lpLegs = q => { const a = V.add(LPH, LPD, q), leg = s => ({ik:[a[0], a[1], 13*s], k:[-1, -1, .22*s], ft:-28, fy:8}); return {lR:leg(1), lL:leg(-1)}; };
const sled = (along, up) => J => { const a = mid(J.anR, J.anL); return V.add(V.add(a, LPD, along), LPU, up); };
const sledPlate = J => [[7.6, 27], [7.6, -15], [13, -15], [13, 27]].map(([p, q]) => { const v = sled(p, q)(J); return [v[0], v[1]]; });
// who(J) says which ankles push the sled: both, or only one for the exercise on one leg
const pressProps = (who = J => J) => [backrest(LPH, LPT, -2, 78, 16), slab([[86, 160], [112, 155], [114, 162], [88, 168]], 16), rod([48, 138, 0], [48, 186, 0], 3, 'm-fr', {dz:-6}), rod([98, 168, 0], [98, 186, 0], 3, 'm-fr', {dz:-6}),
    ...[-26, 26].flatMap(z => [rod([110, 164, z], [204, 70, z], 2.4), rod([110, 164, z], [110, 186, z], 2.4), rod([204, 70, z], [204, 186, z], 2.4, 'm-fr', {fade:58, ref:[204, 0, 0]})]), rod([204, 70, -26], [204, 70, 26], 2.4, 'm-fr', {fade:58, ref:[204, 0, 0]}),
    slab(J => sledPlate(who(J)), 24, 'm-mv', {fade:37, ref:[160, 0, 0]}), ...[-1, 1].flatMap(k => plateParts(kg => kg/2, (J, kg, d) => off(sled(24, -2)(who(J)), 0, 0, (28 + d)*k), () => .68)),
    rod((J, kg) => off(sled(24, -2)(who(J)), 0, 0, -32 - platesFor(kg/2).end), (J, kg) => off(sled(24, -2)(who(J)), 0, 0, 32 + platesFor(kg/2).end), 2.2, 'm-mv', {dz:-8}),
    ...[-1, 1].map(k => rod([80, 152, 25*k], [92, 152, 25*k], 2.4))];
A3.legpress = {theta:35, props:pressProps(),
  note:'Dreh auf „Seite“: Dann siehst du, wie weit du die Knie beugst. Das Becken bleibt dabei am Polster.', frames:[
  {hip:LPH, t:LPT, h:-38, ...lpLegs(81), ...two([86, 153, 25], [-.6, .5, 1]), bells:[], hold:.3, dur:1.5, label:'Die Beine fast gestreckt, die Füße hüftbreit auf der Platte'},
  {hip:LPH, t:LPT, h:-38, ...lpLegs(62.5), ...two([86, 153, 25], [-.6, .5, 1]), bells:[], hold:.3, dur:1, label:'Langsam absenken, bis die Knie etwa 90 Grad gebeugt sind'}
]};

// leg extension and leg curl: the roller sits on the shin, given by its distance along and in front of the shin
const roller = (along, front, z) => J => { const kn = mid(J.knR, J.knL), an = mid(J.anR, J.anL), s = V.norm(V.sub(an, kn)), f = [s[1], -s[0], 0]; return off(V.add(V.add(an, s, along), f, front), 0, 0, z); };
const kneeAxis = z => J => off(mid(J.knR, J.knL), 0, 0, z);
const shinLever = (along, front) => [rod(roller(along, front, -18), roller(along, front, 18), 5, 'm-mv'), rod(kneeAxis(20), roller(along, front, 20), 2.4, 'm-mv'), rod(kneeAxis(19), kneeAxis(23), 4.4, 'm-fr')];
const LEH = [90, 131, 0], sideHands = (hip) => two([hip[0] + 4, hip[1] + 10, 24], [-1, .2, .5]);
A3.legext = {theta:35, angles:true, props:[...seat(72, 122, 139.5), backrest(LEH, -10), ...shinLever(-5, 9.6), rod([88, 141, -24], [100, 141, -24], 2.4), rod([88, 141, 24], [100, 141, 24], 2.4), ...stack(36, J => (174 - J.anR[1])*1.1), rod([36, 160, 0], [97, 160, 0], 2.4, 'm-fr', {dz:-8, fade:58}), base(36, 112)], frames:[
  {hip:LEH, t:-10, h:-4, lR:{a:[91, 184], b:[3, 0], fa:14}, lL:{a:[91, 184], b:[3, 0], fa:14}, ...sideHands(LEH), bells:[], hold:.3, dur:1, label:'Knie an der Sitzkante, das Polster knapp über dem Fuß'},
  {hip:LEH, t:-10, h:-4, lR:{a:[89, 98], b:[3, 0], fa:10}, lL:{a:[89, 98], b:[3, 0], fa:10}, ...sideHands(LEH), bells:[], hold:.5, dur:1.7, label:'Die Beine strecken, oben kurz halten'}
]};
const LCH = [84, 131, 0];
A3.legcurl = {theta:35, angles:true, props:[...seat(66, 112, 139.5), backrest(LCH, -10), ...shinLever(-6, -9), rod([118, 118.5, -17], [118, 118.5, 17], 5, 'm-pa'), rod([118, 118.5, 21], [100, 138, 21], 2.2), rod([82, 141, -24], [94, 141, -24], 2.4), rod([82, 141, 24], [94, 141, 24], 2.4),
    ...stack(30, J => (J.anR[1] - 138)*1.4), rod([30, 160, 0], [89, 160, 0], 2.4, 'm-fr', {dz:-8, fade:58}), base(30, 104)], frames:[
  {hip:LCH, t:-10, h:-4, lR:{a:[90, 99], b:[3, 0], fa:6}, lL:{a:[90, 99], b:[3, 0], fa:6}, ...sideHands(LCH), bells:[], hold:.3, dur:1, label:'Die Beine fast gestreckt, die Oberschenkel unter dem Polster fixiert'},
  {hip:LCH, t:-10, h:-4, lR:{a:[91, 192], b:[3, 0], fa:6}, lL:{a:[91, 192], b:[3, 0], fa:6}, ...sideHands(LCH), bells:[], hold:.5, dur:1.7, label:'Die Fersen nach unten und hinten ziehen, kurz halten'}
]};

// adductor and abductor machine: the thighs open by the angle o to each side, the pads sit inside or outside the knees
const ADH = [100, 138, 0];
const openLegs = o => { const c = Math.cos(o*D2R), s = Math.sin(o*D2R), leg = k => ({ik:[ADH[0] + 44*c, G, k*(8 + 44*s)], k:[c, -1, k*s], ft:FT, fy:o*.7}); return {lR:leg(1), lL:leg(-1)}; };
const kneePads = (side) => [['R', 1], ['L', -1]].flatMap(([s, k]) => {
  const at = (y, extra = 0) => J => { const kn = J['kn' + s], hp = J['hp' + s], d = V.norm([kn[0] - hp[0], 0, kn[2] - hp[2]]), n = [d[2]*k, 0, -d[0]*k]; return off(V.add(V.add(kn, d, -7), n, side*(11 + extra)), 0, y, 0); };
  return [rod(at(-9), at(8), 4.4, 'm-mv'), rod([ADH[0] + 6, 164, 7*k], at(20, 0), 2.4, 'm-mv', {dz:-4}), rod(at(20, 0), at(8), 2.2, 'm-mv', {dz:-3})];
});
const ADSEAT = [...seat(80, 110, 146, 14), backrest(ADH, -8), rod([98, 148, -25], [110, 148, -25], 2.4), rod([98, 148, 25], [110, 148, 25], 2.4), base(22, 110), rod([22, 120, 0], [78, 120, 0], 2.4, 'm-fr', {dz:-6, fade:58})];
const spread = J => Math.asin(clamp((J.knR[2] - 8)/44, -1, 1))/D2R;
const adHands = two([104, 146, 25], [-1, .2, .5]);
A3.adductor = {theta:60, props:[...ADSEAT, ...kneePads(1), ...stack(22, J => (42 - spread(J))*1.2)], note:'Von vorn siehst du die Bewegung am besten.', frames:[
  {hip:ADH, t:-8, h:-3, ...openLegs(42), ...adHands, bells:[], hold:.3, dur:1, label:'Die Beine geöffnet, die Polster innen an den Knien'},
  {hip:ADH, t:-8, h:-3, ...openLegs(8), ...adHands, bells:[], hold:.5, dur:1.7, label:'Die Knie zusammendrücken und kurz halten'}
]};
A3.abductor = {theta:60, props:[...ADSEAT, ...kneePads(-1), ...stack(22, J => (spread(J) - 4)*1.2)], note:'Von vorn siehst du die Bewegung am besten.', frames:[
  {hip:ADH, t:-8, h:-3, ...openLegs(4), ...adHands, bells:[], hold:.3, dur:1, label:'Die Knie zusammen, die Polster außen an den Knien'},
  {hip:ADH, t:-8, h:-3, ...openLegs(38), ...adHands, bells:[], hold:.5, dur:1.7, label:'Die Knie nach außen drücken und kurz halten'}
]};

// pullover machine: the bar swings around the shoulders on two levers; u is its angle (0 = straight up, 90 = straight ahead), POR its radius
const POS0 = tor(CPH, -6, 0, 54), POR = 56, over = u => { const c = Math.cos(u*D2R), q = Math.sin(u*D2R); return two([POS0[0] + POR*q, POS0[1] - POR*c, 19], [c, q, .55]); };
const poBar = J => mid(midGrip(J, 'R'), midGrip(J, 'L')), midGrip = (J, k) => V.lerp(J['ha' + k], J['fi' + k], .5), poAngle = J => { const m = poBar(J); return Math.atan2(m[0] - POS0[0], POS0[1] - m[1])/D2R; };
const poF = u => ({hip:CPH, t:-6, h:-4, ...sitLegs(143), ...over(u), bells:[]});
A3.pulloverm = {theta:35, pingpong:true, props:[...seat(80, 114), backrest(CPH, -6), ...bars(6, J => off(poBar(J), 0, 0, 40), J => off(poBar(J), 0, 0, -40), {r:2.1}),
    ...[40, -40].flatMap(z => [rod([POS0[0], POS0[1], z], J => off(poBar(J), 0, 0, z), 2.4, 'm-mv', {dz:z > 0 ? 6 : -6}), rod([POS0[0], POS0[1], z - 3], [POS0[0], POS0[1], z + 3], 4.4), rod([68, POS0[1], z], [POS0[0], POS0[1], z], 2.4)]), rod([68, POS0[1], -40], [68, POS0[1], 40], 2.4),
    rod([68, POS0[1], 0], [68, 186, 0], 2.6, 'm-fr', {dz:-6}), ...stack(40, J => (poAngle(J) + 12)*.5, 26), rod([40, 120, 0], [68, 120, 0], 2.4, 'm-fr', {dz:-6, fade:58}), base(40, 112)],
  note:'Dreh auf „Seite“: Dann siehst du den Bogen der Arme. Die Ellbogen bleiben auf dem ganzen Weg fast gleich weit gebeugt.', frames:[
  {...poF(-10), hold:.3, dur:.7, label:'Die Stange über dem Kopf, der Rücken fest am Polster, eine Dehnung an der Seite'},
  {...poF(38), hold:0, dur:.6, label:'Im Bogen nach vorn, die Kraft kommt aus dem Rücken'},
  {...poF(86), hold:0, dur:.7, label:'Im Bogen nach vorn unten, die Schultern bleiben tief'},
  {...poF(130), hold:.45, dur:.9, label:'Bis vor den Bauch ziehen und kurz halten'}
]};

// back extension and crunch machine: a roller behind or in front of the upper trunk on two levers that turn beside the hip
const trunkRoll = (side, down) => z => J => off(V.add(V.add(J.sc, J.B.d, -down), J.B.Fw, side > 0 ? 15.5 : -14.5), 0, 0, z);
const trunkLever = (at, piv, w = 27) => [rod(at(-20), at(20), 5, 'm-pa'), ...[w, -w].flatMap(z => [rod(at(z > 0 ? 20 : -20), at(z), 2.2, 'm-mv'), rod([piv[0], piv[1], z], at(z), 2.4, 'm-mv', {dz:z > 0 ? 5 : -5}), rod([piv[0], piv[1], z - 3], [piv[0], piv[1], z + 3], 4.4)])];
const trunkAngle = J => Math.atan2(J.sc[0] - J.hip[0], J.hip[1] - J.sc[1])/D2R;
// a point in front of the chest of a rounded trunk: fwd out of the chest, down from the shoulders, lat to the right
const onChest = (hip, t, bend, fwd, down, lat) => { const f = frameAt(hip, t, 0, 0, 0, 0, bend); return V.add(V.add(V.add(f.sc, f.Fw, fwd), f.dT, -down), [0, 0, 1], lat); };
const BXB = trunkRoll(-1, 6), BXH = [102, 138, 0];
const bxF = (t, bend) => ({hip:BXH, t, bend, h:t + bend*.5, ...sitLegs(146), aR:{ik:onChest(BXH, t, bend, 13, 15, 3), k:[.3, 1, .5]}, aL:{ik:onChest(BXH, t, bend, 13, 15, -3), k:[.3, 1, -.5]}, bells:[]});
A3.backextm = {theta:35, props:[...seat(82, 118), ...trunkLever(BXB, [96, 134]), slab([[82, 122], [88, 122], [88, 144], [82, 144]], 13, 'm-pa', {dz:-4}), ...stack(30, J => (34 - trunkAngle(J))*1.05, 40), rod([30, 160, 0], [100, 160, 0], 2.4, 'm-fr', {dz:-8, fade:58}), base(30, 108)],
  note:'Dreh auf „Seite“: Dann siehst du, wie sich der Rücken aus der Rundung gleichmäßig aufrichtet.', frames:[
  {...bxF(32, 26), hold:.3, dur:1.1, label:'Vorgebeugt sitzen, das Polster liegt an den Schulterblättern, die Füße stehen fest'},
  {...bxF(-14, -6), hold:.5, dur:1.6, label:'Den Rücken gegen das Polster strecken, bis du leicht nach hinten geneigt bist'}
]};
const ABB = trunkRoll(1, 11), abF = (t, bend) => ({hip:CPH, t, bend, h:t + bend*.62, ...sitLegs(143), aR:{ik:onChest(CPH, t, bend, 21, 14, 14), k:[-.3, 1, .15]}, aL:{ik:onChest(CPH, t, bend, 21, 14, -14), k:[-.3, 1, -.15]}, bells:[]});
A3.abmachine = {theta:35, props:[...seat(80, 114), backrest(CPH, -6, 2, 36), ...trunkLever(ABB, [106, 128], 34), ...stack(38, J => (trunkAngle(J) + 6)*1.5, 40), rod([38, 120, 0], [80, 120, 0], 2.4, 'm-fr', {dz:-6, fade:58}), base(38, 112)],
  note:'Dreh auf „Seite“: Die Hüfte bleibt am Platz, nur die Wirbelsäule rollt sich ein.', frames:[
  {...abF(-6, -2), hold:.3, dur:1, label:'Aufrecht sitzen, das Polster liegt vor der oberen Brust, die Hände halten es'},
  {...abF(17, 44), hold:.5, dur:1.5, label:'Ausatmen und einrollen: Die Rippen kommen Richtung Becken'}
]};

// torso rotation: the pelvis stays on the seat, the arms turn a frame around an upright axis above the head
const RTH = [102, 138, 0], RTS = tor(RTH, 0, 0, 54), rtF = tw => { const c = Math.cos(tw*D2R), q = Math.sin(tw*D2R), at = (f, z) => [RTS[0] + f*c - z*q, RTS[1] + 15, f*q + z*c]; return {hip:RTH, t:0, h:0, tw, hy:tw*.55, ...sitLegs(147, 10), aR:{ik:at(29, 15), k:[-.4*c - q, .5, c - .4*q]}, aL:{ik:at(29, -15), k:[-.4*c + q, .5, -c - .4*q]}, bells:[]}; };
const rtHand = k => J => midGrip(J, k), rtTop = J => { const a = mid(J.haR, J.haL); return [a[0], 40, a[2]]; }, rtPost = k => J => off(rtHand(k)(J), 0, -9, 0);
A3.rotationm = {theta:55, pitch:24, pingpong:true, props:[...seat(84, 118, 146, 13), ...[1, -1].map(k => slab([[124, 126], [146, 126], [146, 144], [124, 144]], k > 0 ? [19, 24] : [-24, -19], 'm-pa', {dz:2})), rod([135, 144, -21], [135, 186, -21], 2.2, 'm-fr', {dz:-4}), rod([135, 144, 21], [135, 186, 21], 2.2),
    rod([60, 38, 0], [102, 38, 0], 2.8, 'm-fr', {dz:-10}), rod([60, 38, 0], [60, 186, 0], 2.8, 'm-fr', {dz:-10}), rod([102, 34, 0], [102, 42, 0], 4.4), rod([102, 40, 0], rtTop, 2.4, 'm-mv'), rod(rtTop, J => mid(rtPost('R')(J), rtPost('L')(J)), 2.4, 'm-mv'), ...bars(4, rtPost('R'), rtPost('L')),
    ...['R', 'L'].map(k => rod(rtPost(k), J => off(rtHand(k)(J), 0, 8, 0), 2.6, 'm-mv')), ...stack(36, J => (Math.atan2(J.haR[2] + J.haL[2], J.haR[0] + J.haL[0] - 2*RTS[0])/D2R + 40)*.7, 38), rod([36, 120, 0], [60, 120, 0], 2.4, 'm-fr', {dz:-10, fade:58}), base(36, 135)],
  note:'Die Figur ist leicht von oben gezeigt, damit du die Drehung siehst. Das Becken und die Knie zeigen die ganze Zeit nach vorn.', frames:[
  {...rtF(-38), hold:.3, dur:.7, label:'Der Oberkörper ist zur Startseite gedreht, die Knie zwischen den Polstern'},
  {...rtF(0), hold:0, dur:.7, label:'Aus dem Rumpf über die Mitte drehen, die Arme halten nur fest'},
  {...rtF(38), hold:.4, dur:.9, label:'Bis zur anderen Seite, kurz halten und langsam zurück'}
]};

// back extension bench at 45 degrees: the feet are held, the hips lie on the pad. Without a weight the arms are crossed on the chest,
// with one a plate is held in front of it.
const HXH = [108, 108, 0], HXL = V.norm([-1, 1, 0]), HXN = V.norm([1, 1, 0]), hx = (l, n) => { const q = V.add(V.add(HXH, HXL, l), HXN, n); return [q[0], q[1]]; }, hx3 = (l, n, z) => [...hx(l, n), z];
const hxLeg = k => ({ik:V.add(V.add(HXH, HXL, 86.5), [0, 0, 1], 9*k), k:[1, 1, .1*k], ft:135}), hxF = (t, bend, f, d, z, out) => { const q = frameAt(HXH, t, 0, 0, 0, 0, bend), k = V.add(V.scale(q.dT, -1), q.Fw, .15); return {hip:HXH, t, bend, h:t + bend*.5, lR:hxLeg(1), lL:hxLeg(-1), aR:{ik:onChest(HXH, t, bend, f, d, z), k:[k[0], k[1], out]}, aL:{ik:onChest(HXH, t, bend, f, d, -z), k:[k[0], k[1], -out]}, bells:[]}; };
const hpR = kg => Math.min(17, 10.5 + kg*.3), hpAt = d => J => V.add(V.add(J.sc, J.B.Fw, 13.5 + d), J.B.d, -19), hpTint = kg => { const q = PLATES.find(q => kg >= q[0]) || PLATES[5]; return [q[3], q[4], q[0] === 5 ? q[5] : q[4]]; };   // a dark middle, the number is white
A3.hyperext = {theta:35, top:30, bodyKg:true, props:[slab([hx(1, 9), hx(30, 9), hx(30, 16), hx(1, 16)], 17), rod(hx3(78, -9.5, -17), hx3(78, -9.5, 17), 4.6, 'm-pa'), slab([hx(92, -8), hx(92, 18), hx(95.500, 18), hx(95.500, -8)], 18, 'm-fr'),
    rod(hx3(93, 19, 0), hx3(16, 19, 0), 2.8, 'm-fr', {dz:-6}), rod(hx3(78, -9.5, 20), hx3(78, 19, 20), 2.2), rod(hx3(78, -9.5, -20), hx3(78, 19, -20), 2.2), rod(hx3(78, 19, -20), hx3(78, 19, 20), 2.2, 'm-fr', {dz:-6}),
    ...(q => [rod([q[0], q[1], 0], [q[0] + 2, 186, 0], 2.8, 'm-fr', {dz:-6})])(hx(16, 19)), rod([hx(16, 19)[0] + 2, 186, -20], [hx(16, 19)[0] + 2, 186, 20], 2.4), rod([hx(93, 19)[0], 186, 0], [hx(16, 19)[0] + 2, 186, 0], 2.4, 'm-fr', {dz:-8}), rod([hx(93, 19)[0], 186, -20], [hx(93, 19)[0], 186, 20], 2.4),
    {on:kg => kg > 0, cyl:[hpAt(0), hpAt(4.5)], r:hpR, tint:hpTint, num:kg => String(kg).replace('.', ',')}],
  note:'Dreh auf „Seite“: Oben bilden Kopf, Rücken und Beine eine Linie, weiter nach hinten gehst du nicht.', frames:[
  {...hxF(45, 0, 12.5, 13, -3, .8), hold:.35, dur:1.5, label:'Die Hüfte liegt auf dem Polster, die Füße sind eingeklemmt, der Körper ist eine Linie'},
  {...hxF(134, 22, 12.5, 13, -3, .8), hold:.25, dur:1.3, label:'Langsam nach vorn beugen, so weit der Rücken lang bleibt, dann wieder aufrichten'}
]};
A3.hyperext.loaded = [
  {...hxF(45, 0, 16, 19, 13, .7), hold:.35, dur:1.5, label:'Das Gewicht mit beiden Händen vor der Brust, der Körper ist eine Linie'},
  {...hxF(134, 22, 16, 19, 13, .7), hold:.25, dur:1.3, label:'Mit dem Gewicht an der Brust nach vorn beugen und wieder aufrichten'}
];
