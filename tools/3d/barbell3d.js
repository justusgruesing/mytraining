/* ---------- barbell ---------- */
// The bar always runs from left to right; at(J) gives its middle. The near plate turns see-through in the side view,
// where it would hide the figure.
// The weight includes the 20 kg bar, the rest sits on both sides as real plates. bumper: from 5 kg up all plates have the
// full height, as for a deadlift from the floor.
const perSide = kg => (kg - 20)/2;
const barbell = (at, bumper = 0) => [
  rod(J => off(at(J), 0, 0, -15), J => off(at(J), 0, 0, 15), 1.9, 'm-mv'),
  ...[-1, 1].map(k => rod(J => off(at(J), 0, 0, 15*k), (J, kg) => off(at(J), 0, 0, k*Math.max(76, 64 + platesFor(perSide(kg)).end)), 1.9, 'm-mv')),
  ...[-1, 1].flatMap(k => plateParts(perSide, (J, kg, d) => off(at(J), 0, 0, (58 + d)*k), p => bumper && p.w >= 5 ? bumper/p.r : 1, {fade:56, ref:[120, 0, 63*k]}))];
const inHands = (dx, dy) => J => off(mid(J.haR, J.haL), dx, dy);
// bar on the upper back, hands beside the shoulders
const onBack = (hip, t) => { const b = tor(hip, t, -12, 47); return two([b[0], b[1], 35], [-.35, 1, .3]); };
const hang = (x, y, z = 25) => two([x, y, z], [-.3, 0, 1]);

A3.bbsquat = {theta:35, props:barbell(inHands(0, 0)), note:'Dreh auf „Seite“: Dann siehst du, dass die Stange über der Mitte der Füße auf und ab geht.', frames:[
  {hip:[118, 94.6, 0], t:5, h:3, ...stand(120, 17, 14), ...onBack([118, 94.6, 0], 5), bells:[], hold:.35, dur:1.4, label:'Aufrecht, die Stange liegt auf dem oberen Rücken'},
  {hip:[91, 140, 0], t:37, h:15, ...stand(120, 17, 16), ...onBack([91, 140, 0], 37), bells:[], hold:.25, dur:1, label:'Tief absitzen, der Rücken bleibt gerade, die Knie zeigen über die Zehen'}
]};

A3.bbdeadlift = {theta:35, pingpong:true, props:barbell(inHands(0, 6), 24), note:'Die Stange bleibt den ganzen Weg dicht an den Beinen.', frames:[
  {hip:[90, 122, 0], t:63, h:48, ...stand(121, 12, 8), ...hang(131, 157.5), bells:[], hold:.35, dur:.7, label:'Die Stange über der Fußmitte, Rücken gerade, Spannung aufbauen'},
  {hip:[98, 110, 0], t:46, h:34, ...stand(121, 12, 8), ...hang(131, 130), bells:[], hold:0, dur:.6, label:'Den Boden wegdrücken, die Stange gleitet an den Schienbeinen hoch'},
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(121, 12, 8), ...hang(131, 99.5), bells:[], hold:.5, dur:.8, label:'Hüfte strecken und aufrecht stehen'}
]};

A3.bbrdl = {theta:35, props:barbell(inHands(0, 3.5)), frames:[
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(121, 12, 8), ...hang(131, 99.5), bells:[], hold:.3, dur:1.4, label:'Aufrecht, die Stange vor den Oberschenkeln'},
  {hip:[93, 103, 0], t:70, h:58, ...stand(121, 12, 8), ...hang(130, 142), bells:[], hold:.3, dur:1, label:'Hüfte weit nach hinten schieben, bis es hinten im Oberschenkel zieht'}
]};

const bbStep = (hip, t, leg) => ({hip, t, h:t*.6, lR:foot(1, 130, 11, 8), lL:leg, ...onBack(hip, t), bells:[]});
A3.bblunge = {theta:35, props:barbell(inHands(0, 0)), frames:[
  {...bbStep([128, 94.6, 0], 2, foot(-1, 127, 11, 8)), hold:.35, dur:.55, label:'Aufrecht, die Stange auf dem oberen Rücken'},
  {...bbStep([116, 108, 0], 5, {ik:[86, 166, -11], k:[0, 1, 0], ft:150}), hold:0, dur:.55, label:'Mit einem Bein nach hinten steigen'},
  {...bbStep([98, 133, 0], 8, {ik:[52, 169, -11], k:[0, 1, 0], ft:165}), hold:.3, dur:.55, label:'Das hintere Knie knapp über den Boden'},
  {...bbStep([116, 108, 0], 5, {ik:[86, 166, -11], k:[0, 1, 0], ft:150}), hold:0, dur:.55, label:'Über das vordere Bein hochdrücken'}
]};

A3.bbrow = {theta:35, props:barbell(inHands(0, 3.5)), frames:[
  {hip:[99, 106, 0], t:60, h:50, ...stand(121, 14, 8), ...two([143, 136, 27], [-.4, .2, 1]), bells:[], hold:.3, dur:.8, label:'Oberkörper weit vorgebeugt, die Arme hängen lang'},
  {hip:[99, 106, 0], t:58, h:48, ...stand(121, 14, 8), ...two([124, 111, 27], [-1, -.2, .5]), bells:[], hold:.4, dur:1.2, label:'Die Stange zum Bauchnabel ziehen, die Ellbogen nach hinten'}
]};

const BPH = [96, 136, 0], bpLegs = {lR:{ik:[146, G, 17], k:[1, -1, .15], ft:FT, fy:10}, lL:{ik:[146, G, -17], k:[1, -1, -.15], ft:FT, fy:10}};
A3.bbbench = {theta:35, props:[slab([[24, 147], [106, 147], [106, 153], [24, 153]], 12), rod([38, 155, 0], [38, 186, 0], 3, 'm-fr', {dz:-4}), rod([96, 155, 0], [96, 186, 0], 3, 'm-fr', {dz:-4}),
    ...[-48, 48].flatMap(z => [rod([27, 186, z], [27, 72, z], 2.4), rod([27, 86, z], [36, 86, z], 2)]), rod([27, 186, -48], [27, 186, 48], 2.4), ...barbell(inHands(0, -3))], frames:[
  {hip:BPH, t:270, h:270, ...bpLegs, ...two([46, 76, 31], [.3, 1, 1]), bells:[], hold:.3, dur:1.2, label:'Die Arme gestreckt über den Schultern, Schulterblätter zusammen'},
  {hip:BPH, t:270, h:270, ...bpLegs, ...two([58, 121, 36], [.25, 1, .7]), bells:[], hold:.25, dur:.9, label:'Kontrolliert zur unteren Brust, die Ellbogen schräg am Körper'}
]};

A3.bbpress = {theta:35, pingpong:true, props:barbell(inHands(0, -3)), frames:[
  {hip:[120, 94.6, 0], t:-2, h:-2, ...stand(120, 14, 10), ...two([135, 47, 27], [.25, 1, .25]), bells:[], hold:.35, dur:.45, label:'Die Stange auf Höhe der Schlüsselbeine, die Ellbogen leicht davor'},
  {hip:[122, 94.8, 0], t:-6, h:-14, ...stand(120, 14, 10), ...two([136, 18, 26], [.3, 1, .6]), bells:[], hold:0, dur:.5, label:'Dicht am Gesicht vorbei nach oben drücken, das Kinn zurücknehmen'},
  {hip:[120, 94.6, 0], t:2, h:2, ...stand(120, 14, 10), ...two([123, -15, 25], [.2, .3, 1]), bells:[], hold:.4, dur:.6, label:'Oben ist der Kopf zwischen den Armen, die Stange über der Fußmitte'}
]};

/* ---------- landmine ---------- */
// One end of the bar turns in an anchor on the floor at P, so your end moves on an arc around it. at(J) is the end in your
// hands; the hand positions below keep the same distance from P. The plates sit between your hands and P, or beyond your
// hands if outer is set.
const landmine = (P, at, outer = false) => {
  const along = d => (J, kg) => { const e = at(J); return V.add(e, V.norm(V.sub(e, P)), typeof d === 'function' ? d(kg) : d); };
  const onBar = kg => kg - 20, core = kg => (outer ? 1 : -1)*(9 + platesFor(onBar(kg)).end/2);   // the weight includes the 20 kg bar
  return [slab([[P[0] - 9, 182], [P[0] + 9, 182], [P[0] + 9, 188], [P[0] - 9, 188]], 10, 'm-fr', {dz:-6}), rod([P[0], 182, 0], [P[0], 180, 0], 4.4, 'm-fr', {dz:-4}),
    rod(P, along(-48), 1.9, 'm-mv'), rod(along(-48), along(core), 1.9, 'm-mv'),
    rod(along(core), along(kg => outer ? 14 + platesFor(onBar(kg)).end : 5), 1.9, 'm-mv'),   // in two pieces, so that the plates cover the part behind them
    ...plateParts(onBar, (J, kg, d) => along(outer ? 9 + d : -9 - d)(J, kg), () => .78)];
};
const both3 = J => mid(J.haR, J.haL);
const atChest = (x, y) => two([x, y, 3.5], [.1, 1, .5]);
const KNEELR = {lL:{ik:[136, GM, -12], k:[1, 0, -.1], ft:FT}, lR:{a:[180, 278], b:[0, 0], ft:228, fs:.6}};
A3.lmpress = {theta:35, mat:{x0:30, x1:168, w:30}, props:landmine([230, 183, 0], J => J.haR), frames:[
  {hip:[92, 134, 0], t:4, h:2, ...KNEELR, aR:{ik:[112, 77, 20], k:[-.1, 1, .35]}, aL:{ik:tor([92, 134, 0], 4, 2, 6, -15), k:[-.3, 0, -1]}, bells:[], hold:.35, dur:.9, label:'Halbkniend, das Ende der Stange vor der Schulter'},
  {hip:[93, 134, 0], t:11, h:4, ...KNEELR, aR:{ik:[148, 47, 11], k:[0, 1, .5]}, aL:{ik:tor([93, 134, 0], 11, 2, 6, -15), k:[-.3, 0, -1]}, bells:[], hold:.35, dur:1.3, label:'Schräg nach vorn oben drücken und leicht in die Stange lehnen'}
]};

const LRH = [110, 106, 0];
A3.lmrow = {theta:35, props:[...landmine([14, 184, 0], both3, true), rod(J => off(both3(J), 0, 0, -8), J => off(both3(J), 0, 0, 8), 2.4, 'm-mv')], note:'Die Stange läuft zwischen den Beinen nach hinten zum Gelenk. Am besten geht es mit einem engen V-Griff um die Stange.', frames:[
  {hip:LRH, t:60, h:50, ...stand(131, 22, 10), ...two([152, 136, 5], [-.6, .2, 1]), bells:[], hold:.3, dur:.8, label:'Über der Stange stehen, vorgebeugt, die Arme lang'},
  {hip:LRH, t:58, h:48, ...stand(131, 22, 10), ...two([138, 107, 5], [-1, -.1, .5]), bells:[], hold:.4, dur:1.2, label:'Den Griff zum Bauch ziehen, die Ellbogen eng am Körper'}
]};

A3.lmsquat = {theta:35, props:landmine([228, 182, 0], both3), note:'Die Stange zieht dich beim Absenken ein Stück nach hinten. Das macht es leichter, aufrecht zu bleiben.', frames:[
  {hip:[70, 94.6, 0], t:8, h:4, ...stand(71, 17, 14), ...atChest(90, 64), bells:[], hold:.35, dur:1.3, label:'Das Ende der Stange mit beiden Händen vor der Brust'},
  {hip:[35, 142, 0], t:24, h:12, ...stand(71, 17, 16), ...atChest(64, 109), bells:[], hold:.3, dur:1, label:'Nach hinten unten absitzen, die Brust bleibt oben'}
]};

const lmStep = (hip, t, leg, x, y) => ({hip, t, h:t*.5, lR:foot(1, 82, 11, 8), lL:leg, ...atChest(x, y), bells:[]});
A3.lmlunge = {theta:35, props:landmine([230, 182, 0], both3), frames:[
  {...lmStep([79, 94.6, 0], 8, foot(-1, 79, 11, 8), 98, 64), hold:.35, dur:.55, label:'Das Ende der Stange mit beiden Händen vor der Brust'},
  {...lmStep([68, 108, 0], 7, {ik:[38, 166, -11], k:[0, 1, 0], ft:150}, 81.5, 85), hold:0, dur:.55, label:'Mit einem Bein nach hinten steigen'},
  {...lmStep([52, 132, 0], 7, {ik:[9, 169, -11], k:[0, 1, 0], ft:165}, 72, 101), hold:.3, dur:.55, label:'Das hintere Knie knapp über den Boden'},
  {...lmStep([68, 108, 0], 7, {ik:[38, 166, -11], k:[0, 1, 0], ft:150}, 81.5, 85), hold:0, dur:.55, label:'Über das vordere Bein hochdrücken'}
]};

const lmTurn = (k, tw, x, y, z, hip) => ({hip:[hip, 95.5, 3*k], t:6, h:4, tw:tw*k, ptw:tw*.45*k, hy:tw*.4*k, ...stand(62, 22, 10),
  aR:{ik:[x, y, z*k + 3.2], k:[0, 1, .5]}, aL:{ik:[x, y, z*k - 3.2], k:[0, 1, -.5]}, bells:[]});
A3.lmrotation = {theta:60, pingpong:true, props:landmine([232, 182, 0], both3), note:'Von vorn siehst du den Bogen am besten: von der einen Hüfte über Kopfhöhe zur anderen.', frames:[
  {...lmTurn(1, 48, 73, 88, 27, 58), hold:.3, dur:.4, label:'Das Ende der Stange neben der rechten Hüfte, der Oberkörper dreht mit'},
  {...lmTurn(1, 24, 94, 58, 22, 60), hold:0, dur:.35, label:'Mit fast gestreckten Armen im Bogen nach oben'},
  {...lmTurn(1, 0, 116, 35, 0, 62), hold:0, dur:.35, label:'Über die Mitte, der Rumpf bleibt fest'},
  {...lmTurn(-1, 24, 94, 58, 22, 60), hold:0, dur:.4, label:'Auf der anderen Seite kontrolliert ablassen'},
  {...lmTurn(-1, 48, 73, 88, 27, 58), hold:.3, dur:.4, label:'Neben der linken Hüfte abbremsen und zurück'}
]};

/* ---------- mobility: prone swimmer ---------- */
const SWIM = (t, h, x, y, z, k) => ({...PRONE3, t, h, aR:{ik:[x, y, z], k:[k[0], k[1], k[2]]}, aL:{ik:[x, y, -z], k:[k[0], k[1], -k[2]]}, bells:[]});
A3.swimmer = {theta:35, pitch:24, mat:{x0:6, x1:224, w:44}, pingpong:true, allow:{shOver:90, shExt:90},
  note:'Diese Figur ist leicht von oben gezeigt, damit du den Halbkreis der Arme siehst.', frames:[
  {...SWIM(85, 94, 212, 159, 14, [0, -.2, 1]), hold:.5, dur:.6, label:'Bauchlage, die Arme lang über dem Kopf, die Hände schweben über dem Boden'},
  {...SWIM(84, 92, 194, 157, 60, [0, -.2, 1]), hold:0, dur:.5, label:'Die gestreckten Arme in einem weiten Bogen zur Seite führen'},
  {...SWIM(83, 91, 151, 157, 78, [0, -.2, 1]), hold:0, dur:.5, label:'Auf Schulterhöhe, die Hände bleiben in der Luft'},
  {...SWIM(83, 91, 111, 158, 62, [0, -.2, 1]), hold:0, dur:.55, label:'Weiter Richtung Hüfte, die Handflächen drehen nach oben'},
  {...SWIM(83, 91, 118, 154, 9, [0, -.15, 1]), hold:.6, dur:.6, label:'Die Hände auf den unteren Rücken legen, dann den gleichen Weg zurück'}
]};
