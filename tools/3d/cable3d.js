/* ---------- cable tower ---------- */
// A tower with a weight stack and a pulley at height py; the cable runs from the pulley to at(J). The tower stands in front
// of the figure at x (side 0) or beside it at z = side*zd, then turned by a quarter. The picked plates rise with the cable
// that is pulled out, counted from the key pose of exercise id where it is shortest.
const midHand = s => J => V.lerp(J['ha' + s], J['fi' + s], .5);
const midHands = J => mid(midHand('R')(J), midHand('L')(J));
const cable = (a, b, n = 6) => bars(n, a, b, {r:.8, cls:'m-cab'});
const tower = (id, x, py, at, {side = 0, zd = 86, top = -30, ratio = .62} = {}) => {
  const z = side*zd, u = side ? [1, 0, 0] : [0, 0, 1], v = side ? [0, 0, -side] : [-1, 0, 0];   // u: along the front of the tower, v: toward the figure
  const P = (a, y, b = 0) => [x + u[0]*a + v[0]*b, y, z + u[2]*a + v[2]*b], pul = P(0, py, 14), o = {fade:58, ref:[x, 0, z]};
  const len = J => V.len(V.sub(at(J), pul)); let l0;
  const lift = J => { if (l0 === undefined) l0 = Math.min(...prepare(A3[id]).frames.map(p => len(joints3(p, null)))); return clamp((len(J) - l0)*ratio, 0, 118 - top); };
  const picked = kg => 9 + 46*clamp(kg/100, 0, 1), hx = side ? 10 : 8, hz = side ? 8 : 10;
  const block = (y0, y1, more) => slab(typeof y0 === 'function' || typeof y1 === 'function' ? (J, kg) => { const a = y0(J, kg), b = y1(J, kg); return [[x - hx, a], [x + hx, a], [x + hx, b], [x - hx, b]]; } : [], [z - hz, z + hz], 'm-st', {...o, ...more});
  return [rod(P(-14, 187), P(-14, top), 2.2, 'm-fr', o), rod(P(14, 187), P(14, top), 2.2, 'm-fr', o), rod(P(-14, top), P(14, top), 2.6, 'm-fr', o), rod(P(-14, 186, 9), P(14, 186, 9), 2.4, 'm-fr', o),
    block((J, kg) => 131.5 + picked(kg), () => 187, {on:kg => picked(kg) < 53}),
    block(J => 130 - lift(J), (J, kg) => 130 - lift(J) + picked(kg), {...(side ? {railX:14} : {rail:14}), num:kg => String(kg).replace('.', ',')}),
    rod(J => P(0, 128 - lift(J)), P(0, top), .8, 'm-cab', o),
    rod(P(-14, py), P(14, py), 2.4, 'm-fr', o), rod(P(0, py), P(0, py, 11), 2.2, 'm-fr', o), {cyl:[V.add(pul, u, -1.6), V.add(pul, u, 1.6)], r:4.6, cls:'m-st', ...o},
    ...cable(() => pul, at)];
};
// handles: a straight bar in both hands, a rope with two ends, or one stirrup in one hand
const barGrip = (over = 7) => bars(4, J => { const a = midHand('R')(J), b = midHand('L')(J); return V.add(a, V.norm(V.sub(a, b)), over); }, J => { const a = midHand('R')(J), b = midHand('L')(J); return V.add(b, V.norm(V.sub(b, a)), over); });
const ropeTo = (pul, l) => J => { const a = midHand('R')(J), b = midHand('L')(J), m = mid(a, b), h = V.len(V.sub(a, b))/2; return V.add(m, V.norm(V.sub(pul, m)), Math.sqrt(Math.max(16, l*l - h*h))); };
const rope = knot => ['R', 'L'].flatMap(s => bars(2, knot, J => V.add(midHand(s)(J), V.norm(V.sub(midHand(s)(J), knot(J))), 3), {r:1.5}));
const stirrup = (s, ref) => bars(1, J => V.add(midHand(s)(J), ref, -5.5), J => V.add(midHand(s)(J), ref, 5.5), {r:1.8});
// both arms by angles [upper arm, forearm] and how far they point outward
const arms = (ua, fa, bu = 2, bf = bu) => ({aR:{a:[ua, fa], b:[bu, bf]}, aL:{a:[ua, fa], b:[bu, bf]}});
const split = (xf, xb, zf = 10, zb = 10) => ({lR:{ik:[xb, 177, zb], k:[1, 0, .1], ft:122, fy:8}, lL:{ik:[xf, G, -zf], k:[1, 0, -.1], ft:FT, fy:8}});

A3.cablepush = {theta:35, angles:true, props:[...tower('cablepush', 204, -16, midHands), ...barGrip()], note:'Dreh auf „Seite“: Nur die Unterarme bewegen sich, die Ellbogen bleiben an ihrem Platz.', frames:[
  {hip:[124, 95.2, 0], t:12, h:9, ...stand(123, 13, 8), ...arms(188, 48, 2, -8), bells:[], hold:.3, dur:.9, label:'Ellbogen eng am Körper, die Unterarme zeigen nach vorn oben'},
  {hip:[124, 95.2, 0], t:12, h:9, ...stand(123, 13, 8), ...arms(188, 168, 2, -5), bells:[], hold:.4, dur:1.3, label:'Nach unten drücken, bis die Arme gestreckt sind'}
]};
A3.cablecurl = {theta:35, angles:true, props:[...tower('cablecurl', 200, 170, midHands), ...barGrip()], frames:[
  {hip:[108, 94.6, 0], t:0, h:0, ...stand(109, 13, 8), ...arms(180, 154, 4, 2), bells:[], hold:.3, dur:.9, label:'Aufrecht, die Arme fast gestreckt, die Ellbogen an den Rippen'},
  {hip:[108, 94.6, 0], t:0, h:0, ...stand(109, 13, 8), ...arms(174, 38, 4, 0), bells:[], hold:.35, dur:1.3, label:'Zu den Schultern beugen, die Oberarme bleiben ruhig'}
]};
const FPK = ropeTo([192, 26, 0], 30);
A3.cableface = {theta:35, props:[...tower('cableface', 206, 26, FPK), ...rope(FPK)], note:'Dreh auf „Hinten“: Dann siehst du, wie die Ellbogen auf Schulterhöhe nach außen gehen.', frames:[
  {hip:[104, 95.4, 0], t:-4, h:-2, ...split(118, 92), ...two([152, 38, 8], [-.1, 1, .6]), bells:[], hold:.3, dur:.9, label:'Die Arme lang nach vorn, das Seil auf Gesichtshöhe'},
  {hip:[104, 95.4, 0], t:-6, h:-4, ...split(118, 92), ...two([112, 23, 25], [-.6, .25, 1]), bells:[], hold:.5, dur:1.5, label:'Zum Gesicht ziehen, die Hände enden neben den Ohren'}
]};
// crossover: the hands travel on an arc around the shoulders, o is the opening angle as for the butterfly
const CXS = tor([118, 95.6, 0], 13, 0, 54), cross = (o, y, r) => { const c = Math.cos(o*D2R), s = Math.sin(o*D2R); return two([CXS[0] + r*c, y, 18 + r*s], [-s, .35, c]); };
A3.cablefly = {theta:65, pingpong:true, props:[...tower('cablefly', 108, -8, midHand('R'), {side:1, zd:92}), ...tower('cablefly', 108, -8, midHand('L'), {side:-1, zd:92}), rod([108, -30, -92], [108, -30, 92], 2.6, 'm-fr', {dz:-30}), ...stirrup('R', [0, 1, 0]), ...stirrup('L', [0, 1, 0])],
  note:'Von vorn siehst du den Bogen der Arme am besten.', frames:[
  {hip:[118, 95.6, 0], t:13, h:8, ...split(134, 102), ...cross(82, 52, 55), bells:[], hold:.3, dur:.75, label:'Leichter Ausfallschritt, die Arme offen, die Ellbogen leicht gebeugt'},
  {hip:[118, 95.6, 0], t:13, h:8, ...split(134, 102), ...cross(38, 64, 51), bells:[], hold:0, dur:.75, label:'In einem weiten Bogen nach vorn unten führen'},
  {hip:[118, 95.6, 0], t:13, h:8, ...split(134, 102), ...cross(-13, 76, 48), bells:[], hold:.5, dur:.9, label:'Vor dem Bauch zusammenführen und die Brust kurz anspannen'}
]};
const CRL = {lR:{ik:[156, 155, 10], k:[.2, -1, .15], ft:18}, lL:{ik:[156, 155, -10], k:[.2, -1, -.15], ft:18}};
A3.cablerow = {theta:35, props:[...tower('cablerow', 212, 112, midHands), slab([[58, 158], [104, 158], [104, 165], [58, 165]], 14), rod([70, 167, 0], [70, 186, 0], 3, 'm-fr', {dz:-4}), rod([70, 184, 0], [198, 184, 0], 2.4, 'm-fr', {dz:-6}),
    slab([[163, 134], [167.5, 134], [167.5, 170], [163, 170]], 18, 'm-fr', {fade:34}), rod([165, 172, 0], [165, 184, 0], 2.6, 'm-fr', {dz:-4}), ...stirrup('R', [0, 1, 0]), ...stirrup('L', [0, 1, 0]), ...bars(1, midHand('R'), midHand('L'), {r:1.6})], frames:[
  {hip:[80, 149, 0], t:14, h:8, ...CRL, ...two([148, 113, 6], [-.2, 1, .5]), bells:[], hold:.3, dur:.9, label:'Die Füße an der Platte, die Knie leicht gebeugt, die Arme lang'},
  {hip:[80, 149, 0], t:-4, h:-2, ...CRL, ...two([102, 118, 6], [-1, .35, .4]), bells:[], hold:.45, dur:1.4, label:'Aufrichten und zum Bauch ziehen, die Ellbogen eng nach hinten'}
]};
A3.cablepullover = {theta:35, angles:true, props:[...tower('cablepullover', 212, -20, midHands), ...barGrip()], note:'Dreh auf „Seite“: Dann siehst du den Bogen der gestreckten Arme.', frames:[
  {hip:[101, 98, 0], t:28, h:20, ...stand(108, 14, 8), ...arms(48, 58, 1), bells:[], hold:.3, dur:1, label:'Leicht vorgebeugt, die Arme fast gestreckt schräg nach oben'},
  {hip:[101, 98, 0], t:26, h:18, ...stand(108, 14, 8), ...arms(182, 174, 2), bells:[], hold:.45, dur:1.5, label:'Mit langen Armen im Bogen zu den Oberschenkeln ziehen'}
]};
const onHip = (hip, t, k) => ({ik:tor(hip, t, 3, 5, 16*k), k:[-.3, 0, k]});
A3.cablelateral = {theta:60, angles:true, props:[...tower('cablelateral', 136, 170, midHand('R'), {side:-1}), ...stirrup('R', [1, 0, 0])], note:'Von vorn siehst du die Bewegung am besten. Der Arm auf der Seite des Turms hat Pause.', frames:[
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(120, 14, 10), aR:{a:[172, 158], b:[3, -4]}, aL:onHip([120, 94.6, 0], 0, -1), bells:[], hold:.3, dur:1, label:'Seitlich zum Turm, das Kabel läuft vor dem Körper'},
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(120, 14, 10), aR:{a:[166, 142], b:[80, 74]}, aL:onHip([120, 94.6, 0], 0, -1), bells:[], hold:.4, dur:1.5, label:'Den Arm seitlich bis auf Schulterhöhe heben'}
]};
const chop = (hip, t, tw, x, y, z) => ({hip:[hip[0], hip[1], 0], t, h:t*.6, tw, ptw:tw*.4, hy:tw*.35, ...stand(113, 19, 12), aR:{ik:[x, y, z + 3], k:[0, 1, .6]}, aL:{ik:[x, y, z - 3], k:[0, 1, -.6]}, bells:[]});
A3.cablechop = {theta:60, pingpong:true, props:[...tower('cablechop', 148, -14, midHands, {side:-1}), ...stirrup('R', [0, 0, 1])], note:'Von vorn siehst du die Diagonale am besten: von oben auf der Seite des Turms zur gegenüberliegenden Hüfte.', frames:[
  {...chop([112, 95], 2, -42, 131, 24, -36), hold:.3, dur:.55, label:'Beide Hände am Griff über der Schulter auf der Seite des Turms'},
  {...chop([112, 96], 7, 0, 164, 60, -4), hold:0, dur:.5, label:'Mit fast gestreckten Armen diagonal vor dem Körper nach unten'},
  {...chop([110, 99], 14, 40, 137, 92, 23), hold:.35, dur:1, label:'Bis neben die andere Hüfte, der Oberkörper dreht mit'}
]};
A3.pallof = {theta:60, props:[...tower('pallof', 138, 62, midHands, {side:-1}), ...stirrup('R', [0, 1, 0])], note:'Das Kabel will dich zum Turm drehen. Die Übung ist, das nicht zuzulassen.', frames:[
  {hip:[110, 97, 0], t:5, h:3, ...stand(112, 18, 12), ...two([137, 66, 3], [-.1, 1, .45]), bells:[], hold:.4, dur:1, label:'Seitlich zum Turm, den Griff mit beiden Händen vor der Brust'},
  {hip:[110, 97, 0], t:5, h:3, ...stand(112, 18, 12), ...two([166, 60, 3], [0, 1, .5]), bells:[], hold:.9, dur:1, label:'Gerade nach vorn strecken und halten, der Körper dreht nicht mit'}
]};
const KBH = [142, 96.4, 0], kick = (a, b) => ({hip:KBH, t:30, h:20, lL:foot(-1, 142, 9, 6), lR:{a:[a, b], b:[1, 1], fa:4}, ...two([201, 86, 14], [-.2, 1, .3]), bells:[]});
// front of the strap around the right ankle
const ankleAt = J => { const s = V.norm(V.sub(J.anR, J.knR)); return V.add(V.lerp(J.knR, J.anR, .89), [-s[1]*-1, s[0]*-1, 0], 6.2); };
A3.cablekick = {theta:35, angles:true, props:[...tower('cablekick', 206, 168, ankleAt), rod(J => V.lerp(J.knR, J.anR, .84), J => V.lerp(J.knR, J.anR, .94), 5, 'm-mv', {over:'shR'})], frames:[
  {...kick(152, 200), hold:.3, dur:.9, label:'Die Hände am Turm, leicht vorgebeugt, die Schlaufe am Fußgelenk'},
  {...kick(212, 216), hold:.45, dur:1.4, label:'Das Bein nach hinten oben führen, bis das Gesäß fest ist'}
]};
// reverse butterfly: each hand holds the cable of the other side, so the cables cross in front of the chest; the arc is the one of the crossover
const RBH = [110, 95.6, 0], RBS = tor(RBH, 6, 0, 54), wide = (o, y, r) => { const c = Math.cos(o*D2R), q = Math.sin(o*D2R); return two([RBS[0] + r*c, y, 18 + r*q], [-q, .45, c]); }, rbF = (o, y, r) => ({hip:RBH, t:6, h:4, ...split(124, 96), ...wide(o, y, r), bells:[]});
A3.cablereverse = {theta:65, pingpong:true, props:[...tower('cablereverse', 186, 40, midHand('L'), {side:1, zd:88}), ...tower('cablereverse', 186, 40, midHand('R'), {side:-1, zd:88}), rod([186, -30, -88], [186, -30, 88], 2.6, 'm-fr', {dz:30, fade:20}), ...stirrup('R', [0, 1, 0]), ...stirrup('L', [0, 1, 0])],
  note:'Die Seile sind über Kreuz: Die rechte Hand hält den Griff vom linken Turm und umgekehrt. Dreh auf „Hinten“, um die Schulterblätter zu sehen.', frames:[
  {...rbF(-10, 43, 57), hold:.3, dur:.7, label:'Die Arme fast gestreckt vor der Brust, die Seile über Kreuz'},
  {...rbF(40, 43, 57), hold:0, dur:.7, label:'In einem weiten Bogen auf Schulterhöhe nach außen ziehen'},
  {...rbF(88, 43, 57), hold:.45, dur:1, label:'Bis die Arme seitlich stehen, die Schulterblätter kurz zusammenziehen'}
]};
