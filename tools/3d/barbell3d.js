/* ---------- barbell ---------- */
// The bar always runs from left to right; at(J) gives its middle. The near plate turns see-through in the side view,
// where it would hide the figure.
// The weight includes the 20 kg bar, the rest sits on both sides as real plates. bumper: from 5 kg up all plates have the
// full height, as for a deadlift from the floor.
const perSide = kg => (kg - 20)/2;
const barbell = (at, bumper = 0) => [
  ...bars(8, J => off(at(J), 0, 0, -58), J => off(at(J), 0, 0, 58)),
  ...[-1, 1].map(k => rod((J, kg) => off(at(J), 0, 0, k*(58 + platesFor(perSide(kg)).end)), (J, kg) => off(at(J), 0, 0, k*Math.max(76, 64 + platesFor(perSide(kg)).end)), 1.9, 'm-mv', {fade:56, ref:[120, 0, 63*k]})),
  ...[-1, 1].flatMap(k => plateParts(perSide, (J, kg, d) => off(at(J), 0, 0, (58 + d)*k), p => bumper && p.w >= 5 ? bumper/p.r : 1, {fade:56, ref:[120, 0, 63*k]}))];
const inHands = (dx, dy) => J => off(mid(J.haR, J.haL), dx, dy);
// Bar on the upper back, right below the neck. Bar and hands keep their place on the trunk, however it moves.
const onTraps = J => V.add(J.sc, inTrunk(J.B, [-11.6, -3, 0]));
const rack = {aR:{ik:[-11.8, -7, 38], k:[-.05, -1, .35], tr:true}, aL:{ik:[-11.8, -7, -38], k:[-.05, -1, -.35], tr:true}};
// arms hanging long; the bar's height follows from the shoulders
const hang = (x, z = 25) => ({aR:{ik:[x, 0, z], k:[-.3, 0, 1], st:true}, aL:{ik:[x, 0, -z], k:[-.3, 0, -1], st:true}});

// the trunk leans just far enough forward that the bar stays above the middle of the feet, at the top and at the bottom
A3.bbsquat = {theta:35, props:barbell(onTraps), note:'Dreh auf „Seite“: Dann siehst du, dass die Stange über der Mitte der Füße auf und ab geht.', frames:[
  {hip:[123, 95.4, 0], t:13, h:5, ...stand(121, 17, 14), ...rack, bells:[], hold:.35, dur:1.4, label:'Aufrecht, die Stange liegt auf dem oberen Rücken'},
  {hip:[101, 141.5, 0], t:40, h:16, ...stand(121, 17, 16), ...rack, bells:[], hold:.25, dur:1, label:'Tief absitzen, der Rücken bleibt gerade, die Knie zeigen über die Zehen'}
]};

// The bar goes straight up over the middle of the feet. The knees move back before it passes them, then the hips come forward.
A3.bbdeadlift = {theta:35, pingpong:true, props:barbell(inHands(0, 6), 24), note:'Die Stange bleibt den ganzen Weg dicht an den Beinen.', frames:[
  {hip:[88.6, 121.5, 0], t:62.5, h:49, ...stand(121, 12, 8), ...hang(131), bells:[], hold:.35, dur:.5, label:'Die Stange über der Fußmitte, Rücken gerade, Spannung aufbauen'},
  {hip:[89.8, 110.4, 0], t:57, h:43, ...stand(121, 12, 8), ...hang(131), bells:[], hold:0, dur:.4, label:'Den Boden wegdrücken, die Knie gehen zurück und machen der Stange Platz'},
  {hip:[97.1, 102.8, 0], t:42.4, h:31, ...stand(121, 12, 8), ...hang(131), bells:[], hold:0, dur:.5, label:'Über den Knien die Hüfte nach vorn bringen'},
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(121, 12, 8), ...hang(131), bells:[], hold:.5, dur:.8, label:'Hüfte strecken und aufrecht stehen'}
]};

A3.bbrdl = {theta:35, pingpong:true, props:barbell(inHands(0, 3.5)), frames:[
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(121, 12, 8), ...hang(131), bells:[], hold:.3, dur:.8, label:'Aufrecht, die Stange vor den Oberschenkeln'},
  {hip:[100.2, 101.5, 0], t:38.7, h:31, ...stand(121, 12, 8), ...hang(131), bells:[], hold:0, dur:.7, label:'Die Hüfte nach hinten schieben, die Stange gleitet an den Oberschenkeln entlang'},
  {hip:[91.5, 107.6, 0], t:66, h:55, ...stand(121, 12, 8), ...hang(131.5), bells:[], hold:.3, dur:.7, label:'Bis kurz unter die Knie, bis es hinten im Oberschenkel zieht'}
]};

const bbStep = (hip, t, leg) => ({hip, t, h:t*.4, lR:foot(1, 130, 11, 8), lL:leg, ...rack, bells:[]});
A3.bblunge = {theta:35, props:barbell(onTraps), frames:[
  {...bbStep([129, 94.8, 0], 11, foot(-1, 127, 11, 8)), hold:.35, dur:.55, label:'Aufrecht, die Stange auf dem oberen Rücken'},
  {...bbStep([117, 108, 0], 12, {ik:[86, 166, -11], k:[0, 1, 0], ft:150}), hold:0, dur:.55, label:'Mit einem Bein nach hinten steigen'},
  {...bbStep([99, 133, 0], 13, {ik:[52, 169, -11], k:[0, 1, 0], ft:165}), hold:.3, dur:.55, label:'Das hintere Knie knapp über den Boden'},
  {...bbStep([117, 108, 0], 12, {ik:[86, 166, -11], k:[0, 1, 0], ft:150}), hold:0, dur:.55, label:'Über das vordere Bein hochdrücken'}
]};

A3.bbrow = {theta:35, props:barbell(inHands(0, 3.5)), frames:[
  {hip:[99, 106, 0], t:60, h:50, ...stand(121, 14, 8), ...two([143, 138, 27], [-.4, .2, 1]), bells:[], hold:.3, dur:.8, label:'Oberkörper weit vorgebeugt, die Arme hängen lang'},
  {hip:[99, 106, 0], t:58, h:48, ...stand(121, 14, 8), ...two([121, 106.5, 27], [-1, -.2, .5]), bells:[], hold:.4, dur:1.2, label:'Die Stange zum Bauchnabel ziehen, die Ellbogen nach hinten'}
]};

// a flat bench from x0 to x1, its top at height y
const flatBench = (x0, x1, y = 147, w = 12) => [slab([[x0, y], [x1, y], [x1, y + 6], [x0, y + 6]], w), ...[x0 + 14, x1 - 10].map(x => rod([x, y + 8, 0], [x, 186, 0], 3, 'm-fr', {dz:-4}))];
const BPH = [96, 136, 0], bpLegs = {lR:{ik:[146, G, 17], k:[1, -1, .15], ft:FT, fy:10}, lL:{ik:[146, G, -17], k:[1, -1, -.15], ft:FT, fy:10}};
A3.bbbench = {theta:35, props:[...flatBench(24, 106),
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
// hands; the hand positions below keep the same distance from P. The plates sit at the collar, a forearm away from your hands,
// or beyond your hands if outer is set.
const landmine = (P, at, outer = false) => {
  const along = d => (J, kg) => { const e = at(J); return V.add(e, V.norm(V.sub(e, P)), typeof d === 'function' ? d(kg) : d); };
  // beyond the hands there is less room: many plates move closer together, so that they stay clear of the head
  const onBar = kg => kg - 20, tight = kg => outer ? Math.min(1, 25/(platesFor(onBar(kg)).end || 1)) : 1, end = kg => platesFor(onBar(kg)).end*tight(kg), core = kg => (outer ? 9 : -24) + (outer ? 1 : -1)*end(kg)/2;   // the weight includes the 20 kg bar
  return [slab([[P[0] - 9, 182], [P[0] + 9, 182], [P[0] + 9, 188], [P[0] - 9, 188]], 10, 'm-fr', {dz:-6}), rod([P[0], 182, 0], [P[0], 180, 0], 4.4, 'm-fr', {dz:-4}),
    ...bars(6, () => P, along(-48)), ...bars(3, along(-48), along(core)),
    ...bars(outer ? 1 : 2, along(core), along(kg => outer ? 13 + end(kg) : 3)),   // split at the plates, so that they cover the part behind them
    ...plateParts(onBar, (J, kg, d) => along(outer ? 9 + d*tight(kg) : -24 - d)(J, kg), () => outer ? .66 : .78)];
};
const both3 = J => mid(J.haR, J.haL);
const atChest = (x, y) => two([x, y, 3.5], [.1, 1, .5]);
const KNEELR = {lL:{ik:[136, GM, -12], k:[1, 0, -.1], ft:FT}, lR:{a:[180, 278], b:[0, 0], ft:228, fs:.6}};
A3.lmpress = {theta:35, mat:{x0:30, x1:168, w:30}, props:landmine([230, 183, 0], J => V.lerp(J.haR, J.fiR, .5)), frames:[
  {hip:[92, 134, 0], t:4, h:2, ...KNEELR, aR:{ik:[112, 77, 20], k:[-.1, 1, .35]}, aL:{ik:tor([92, 134, 0], 4, 2, 6, -15), k:[-.3, 0, -1]}, bells:[], hold:.35, dur:.9, label:'Halbkniend, das Ende der Stange vor der Schulter'},
  {hip:[93, 134, 0], t:11, h:4, ...KNEELR, aR:{ik:[148, 47, 11], k:[0, 1, .5]}, aL:{ik:tor([93, 134, 0], 11, 2, 6, -15), k:[-.3, 0, -1]}, bells:[], hold:.35, dur:1.3, label:'Schräg nach vorn oben drücken und leicht in die Stange lehnen'}
]};

const LRH = [110, 106, 0];
A3.lmrow = {theta:35, props:[...landmine([14, 184, 0], both3, true), rod(J => off(both3(J), 0, 0, -8), J => off(both3(J), 0, 0, 8), 2.4, 'm-mv')], note:'Die Stange läuft zwischen den Beinen nach hinten zum Gelenk. Am besten geht es mit einem engen V-Griff um die Stange.', frames:[
  {hip:LRH, t:60, h:50, ...stand(131, 22, 10), ...two([152, 136, 5], [-.6, .2, 1]), bells:[], hold:.3, dur:.8, label:'Über der Stange stehen, vorgebeugt, die Arme lang'},
  {hip:LRH, t:58, h:48, ...stand(131, 22, 10), ...two([143.3, 113.8, 5], [-1, -.1, .5]), bells:[], hold:.4, dur:1.2, label:'Den Griff zum Bauch ziehen, die Ellbogen eng am Körper'}
]};

A3.lmsquat = {theta:35, props:landmine([228, 182, 0], both3), note:'Die Stange zieht dich beim Absenken ein Stück nach hinten. Das macht es leichter, aufrecht zu bleiben.', frames:[
  {hip:[70, 94.6, 0], t:8, h:4, ...stand(71, 17, 14), ...atChest(91.1, 59.2), bells:[], hold:.35, dur:1.3, label:'Das Ende der Stange mit beiden Händen vor der Brust'},
  {hip:[34, 142, 0], t:16, h:8, ...stand(71, 17, 16), ...atChest(61.7, 103.6), bells:[], hold:.3, dur:1, label:'Nach hinten unten absitzen, die Brust bleibt oben'}
]};

const lmStep = (hip, t, leg, x, y) => ({hip, t, h:t*.5, lR:foot(1, 82, 11, 8), lL:leg, ...atChest(x, y), bells:[]});
A3.lmlunge = {theta:35, props:landmine([230, 182, 0], both3), frames:[
  {...lmStep([79, 94.6, 0], 8, foot(-1, 79, 11, 8), 99.8, 61.1), hold:.35, dur:.55, label:'Das Ende der Stange mit beiden Händen vor der Brust'},
  {...lmStep([68, 108, 0], 7, {ik:[38, 166, -11], k:[0, 1, 0], ft:150}, 88.3, 74.2), hold:0, dur:.55, label:'Mit einem Bein nach hinten steigen'},
  {...lmStep([52, 132, 0], 7, {ik:[9, 169, -11], k:[0, 1, 0], ft:165}, 72.2, 99.2), hold:.3, dur:.55, label:'Das hintere Knie knapp über den Boden'},
  {...lmStep([68, 108, 0], 7, {ik:[38, 166, -11], k:[0, 1, 0], ft:150}, 88.3, 74.2), hold:0, dur:.55, label:'Über das vordere Bein hochdrücken'}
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
