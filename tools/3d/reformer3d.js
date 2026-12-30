/* ---------- Pilates reformer ---------- */
// A frame with a carriage on rails. The top of the carriage is at y 150. The foot bar is on the right, the pulleys are on the left; with
// flip the whole machine is turned round, for exercises that face the pulleys. `car` in a pose is the head end of the carriage: 72 with
// the springs closed, smaller the further it is pushed out. Everything on the carriage is written relative to it.
const RFT = 150, FBAR = [214, 122], PULL = [12, 126, 22], CLOSED = 72, ALLON = ['head', 'hip', 'shR', 'shL', 'knR', 'knL', 'anR', 'anL', 'toR', 'toL'];
const reformer = ({flip = false, bar = true, box = false, on = ALLON, held = null} = {}) => {
  const X = flip ? x => 240 - x : x => x, rect = (x0, x1, y0, y1) => [[X(x0), y0], [X(x1), y0], [X(x1), y1], [X(x0), y1]], P = (x, y, z) => [X(x), y, z];
  // the carriage stays under everything that lies on it; the rail on your side is in front of it, the other one behind
  const under = (J, dp) => Math.min(...on.map(k => dp(J[k]))) - 6, lay = k => ({zf:(J, dp) => under(J, dp) + k}), rail = (z, k = 0) => ({zf:(J, dp) => under(J, dp) + (dp([120, 160, z]) > dp([120, 160, 0]) ? .6 : -2) + k});
  const parts = [];
  for (const z of [28, -28]) parts.push(slab(rect(5, 235, 160, 167), [z - 2.5, z + 2.5], 'm-fr', rail(z)), rod(P(18, 168, z), P(18, 186, z), 2.6, 'm-st', rail(z, -.2)), rod(P(222, 168, z), P(222, 186, z), 2.6, 'm-st', rail(z, -.2)),
    rod(P(12, 160, z*.8), P(12, 126, z*.8), 2, 'm-fr', rail(z, .1)), rod(P(12, 126, z*.8 - 2.5), P(12, 126, z*.8 + 2.5), 3.6, 'm-st', rail(z, .2)));
  parts.push(slab(rect(5, 11, 158, 166), 25, 'm-fr', lay(-1.6)), slab(rect(203, 235, 151, 158), 30, 'm-fr', lay(-.1)));
  for (const z of [-15, -5, 5, 15]) parts.push({zig:[J => P(J.car + 95, 161, z), P(203, 161, z)], cls:'spring3', ...lay(-1)});
  parts.push(slab(J => rect(J.car, J.car + 96, RFT, 158), 25, 'm-pa', lay(0)));
  for (const k of [1, -1]) parts.push(slab(J => rect(J.car + 17, J.car + 24, 135, RFT), k > 0 ? [9, 24] : [-24, -9], 'm-st', {zf:(J, dp) => Math.max(under(J, dp) + 1, dp([X(J.car + 20), 142, 16.5*k]))}));
  if (box) parts.push(slab(J => rect(J.car + 26, J.car + 96, 122, RFT), 18, 'm-pa', {...lay(.4), hold:0}));
  if (bar) parts.push(...[28, -28].map(z => rod(P(207, 158, z), P(...FBAR, z), 2.4, 'm-st')), ...bars(5, () => P(...FBAR, -28), () => P(...FBAR, 28), {r:2.6, cls:'m-st'}));
  // ropes: from the shoulder rest over the pulley to the hand or foot; without a loop in use they rest on the shoulder rest
  for (const [s, k] of [['R', 1], ['L', -1]]){ const w = PULL[2]*k;
    parts.push(rod(P(12, 126, w), J => P(J.car + 18, 141, 15*k), .8, 'm-cab', {zf:(J, dp) => dp([X(40), 134, w])}));
    if (held === 'hand') parts.push(rod(P(12, 126, w), J => J['ha' + s], .8, 'm-cab', {hold:1}), rod(J => V.add(J['ha' + s], [0, 0, 1], -4), J => V.add(J['ha' + s], [0, 0, 1], 4), 2.3, 'm-mv', {hold:1}));
    if (held === 'foot') parts.push(rod(P(12, 126, w), J => V.lerp(J['an' + s], J['to' + s], .45), .8, 'm-cab', {hold:1}), rod(J => V.lerp(J['an' + s], J['to' + s], .32), J => V.lerp(J['an' + s], J['to' + s], .58), 4.4, 'm-mv', {over:'sh' + s, hold:1})); }
  // the machine stays in the picture while the figure moves on, only what is held in the hands comes and goes
  return parts.map(p => p.hold ? p : {...p, keep:true});
};
// with the hands or feet in the loops the rope decides where the carriage is: what the hand pulls out has to come from the carriage
const ropeAt = (f, k, flip) => { const J = joints3(makePose(f), null), X = flip ? x => 240 - x : x => x, p = [X(12), 126, PULL[2]], h = [J[k + 'R'], J[k + 'L']].map(q => V.len(V.sub([q[0], q[1], Math.abs(q[2])], p))); return f.car - 12 + (h[0] + h[1])/2; };
const tied = (make, len, k = 'ha', flip = false) => { let a = 6, b = CLOSED; for (let i = 0; i < 30; i++){ const m = (a + b)/2; if (ropeAt(make(m), k, flip) > len) b = m; else a = m; } return make((a + b)/2); };

// lying: the shoulders touch the shoulder rests
const lie = (car, o = {}) => ({car, hip:[car + 85, 140.5, 0], t:270, h:272, bells:[], ...o});
// the ball of the foot on the bar; a: direction of the foot, 0 = toes straight up
const onBar = (a, s, z = 9) => { const f = sdir(a), n = sdir(a + 90); return {ik:[FBAR[0] - 12*f[0] - 5.2*n[0], FBAR[1] - 12*f[1] - 5.2*n[1], z*s], k:[0, -1, .12*s], ft:a}; };
const feetOn = (a, z = 9) => ({lR:onBar(a, 1, z), lL:onBar(a, -1, z)}), along = {aR:{a:[94, 94], b:[7, 7]}, aL:{a:[94, 94], b:[7, 7]}};
const RF = {pitch:17, theta:28, wide:[8, 232, 28]};
A3.pirffoot = {...RF, props:reformer(), note:'Dreh auf „Seite“: Dann siehst du, wie weit der Schlitten fährt.', frames:[
  {...lie(72), ...feetOn(20), ...along, hold:.3, dur:1.2, label:'Rückenlage, die Fußballen auf der Stange, die Knie gebeugt'},
  {...lie(35.5), ...feetOn(20), ...along, hold:.35, dur:1.4, label:'Die Beine strecken und den Schlitten hinausschieben, langsam zurück'}
]};
A3.pirfrun = {...RF, props:reformer(), note:'Der Schlitten bleibt fast stehen, nur die Fersen wechseln sich ab.', frames:[
  {...lie(38), lR:onBar(3, 1), lL:onBar(52, -1), ...along, hold:.2, dur:.55, label:'Eine Ferse tief unter die Stange senken, das andere Knie beugen'},
  {...lie(34), lR:onBar(27, 1), lL:onBar(27, -1), ...along, hold:0, dur:.45, label:'Beide Beine lang, auf den Fußballen'},
  {...lie(38), lR:onBar(52, 1), lL:onBar(3, -1), ...along, hold:.2, dur:.55, label:'Fließend wechseln, das Becken bleibt ruhig'},
  {...lie(34), lR:onBar(27, 1), lL:onBar(27, -1), ...along, hold:0, dur:.45, label:'Beide Beine lang, auf den Fußballen'}
]};
// the shoulders stay where they are on the carriage, the pelvis is rolled up in front of them
const rolled = (car, t, bend = 0) => { const lo = sdir(t - bend/2), up = sdir(t + bend/2), sc = [car + 31, 140.5, 0]; return {car, hip:V.sub(V.sub(sc, V.scale(up, LEN.tho1 + LEN.tho2)), V.scale(lo, LEN.lum)), t, bend, h:273, bells:[]}; };
const pressArm = {aR:{a:[104, 98], b:[8, 6]}, aL:{a:[104, 98], b:[8, 6]}};
A3.pirfbridge = {...RF, props:reformer(), pingpong:true, note:'Dreh auf „Seite“: Das Becken bleibt auf einer Höhe, während der Schlitten fährt.', frames:[
  {...lie(70), ...feetOn(22, 10), ...along, hold:.3, dur:.9, label:'Rückenlage, die Füße auf der Stange'},
  {...rolled(68, 248, 6), ...feetOn(24, 10), ...pressArm, hold:.3, dur:1, label:'Das Becken Wirbel für Wirbel hochrollen'},
  {...rolled(43, 253, 2), ...feetOn(18, 10), ...pressArm, hold:.35, dur:1, label:'Die Beine strecken, das Becken bleibt oben, dann zurück'}
]};
const HLEN = ropeAt({...lie(70), ...legsAt(6), ...armsAt(4, 6)}, 'ha'), hundredAt = a => tied(car => ({...lie(car), ...curl(270, 312), h:336, ...legsAt(52), ...armsAt(a, 5)}), HLEN);
A3.pirfhundred = {...RF, props:reformer({held:'hand'}), angles:true, note:'Die Schlaufen ziehen die Arme nach oben, du hältst dagegen.', frames:[
  {...hundredAt(99), hold:0, dur:.32, label:'Kopf und Schultern aufgerollt, die Beine lang: Die Arme pumpen gegen den Zug der Seile'},
  {...hundredAt(88), hold:0, dur:.32, label:'Fünf Schläge lang einatmen, fünf Schläge lang ausatmen'}
]};
// feet in the loops
const strapFeet = (car, dx, dy, z, k, fa) => ({lR:{ik:[car + 85 + dx, 140.5 + dy, z], k:[k[0], k[1], k[2]], fa}, lL:{ik:[car + 85 + dx, 140.5 + dy, -z], k:[k[0], k[1], -k[2]], fa}});
const frogIn = car => ({...lie(car), ...strapFeet(car, 25, -36, 5, [-.1, -.25, 1], 6), ...along}), FLEN = ropeAt(frogIn(66), 'an');
A3.pirffrog = {...RF, theta:40, pingpong:true, props:reformer({held:'foot'}), note:'Von schräg oder vorn siehst du, wie sich die Knie öffnen und schließen.', frames:[
  {...tied(frogIn, FLEN, 'an'), hold:.3, dur:.7, label:'Die Füße in den Schlaufen, die Fersen zusammen, die Knie offen wie ein Frosch'},
  {...tied(car => ({...lie(car), ...strapFeet(car, 44, -48, 4, [-.1, -.35, 1], 12), ...along}), FLEN, 'an'), hold:0, dur:.7, label:'Aus der Hüfte strecken, die Fersen bleiben zusammen'},
  {...tied(car => ({...lie(car), ...strapFeet(car, 60.5, -60.5, 3, [-.1, -.6, .8], 18), ...along}), FLEN, 'an'), hold:.35, dur:.8, label:'Die Beine schräg nach vorn strecken und schließen, langsam zurück'}
]};
const circ = (a, b) => tied(car => ({...lie(car), ...bothL({a:[a - 2, a + 2], b:[b, b], fa:20}), ...along}), FLEN + 14, 'an');
A3.pirfcircle = {...RF, theta:45, pitch:22, props:reformer({held:'foot'}), note:'Diese Figur ist etwas mehr von oben gezeigt, damit du die Kreise siehst.', frames:[
  {...circ(12, 2), hold:.15, dur:.6, label:'Beide Beine lang nach oben, die Füße in den Schlaufen'},
  {...circ(28, 24), hold:0, dur:.6, label:'Die Beine öffnen und nach unten kreisen'},
  {...circ(50, 8), hold:0, dur:.6, label:'Unten zusammenführen, das Becken bleibt schwer liegen'},
  {...circ(34, 1), hold:0, dur:.6, label:'Geschlossen über die Mitte wieder nach oben'}
]};
// kneeling: facing the pulleys (the machine is turned round) or the foot bar
const knB = (car, o) => ({car, hip:[240 - car - 48, 100.5, 0], t:0, h:0, ...kneel(180), bells:[], ...o}), knA = (car, o) => ({car, hip:[car + 72, 100.5, 0], t:0, h:0, ...kneel(180), bells:[], ...o});
const CLEN = ropeAt(knB(66, armsAt(112, 3)), 'ha', true), chestAt = (a, b = 4) => tied(car => knB(car, armsAt(a, b)), CLEN, 'ha', true);
A3.pirfchest = {...RF, theta:30, pingpong:true, props:reformer({flip:true, held:'hand'}), angles:true, note:'Hier schaust du zu den Seilrollen. Dreh auf „Seite“: Dann siehst du, wie der Schlitten den Armen folgt.', frames:[
  {...chestAt(112, 3), hold:.3, dur:.7, label:'Aufrecht knien mit Blick zu den Seilen, die Arme lang nach vorn'},
  {...chestAt(156, 5), hold:0, dur:.7, label:'Die gestreckten Arme nach unten und hinten ziehen'},
  {...chestAt(196, 4), hold:.5, dur:.8, label:'Die Hände neben dem Becken, die Brust wird weit, dann langsam nach vorn'}
]};
const GLEN = ropeAt(knA(70, armsAt(86, 74, 88, 56)), 'ha');
A3.pirfhug = {...RF, theta:52, props:reformer({held:'hand'}), angles:true, note:'Hier schaust du zur Fußstange, die Seile kommen von hinten.', frames:[
  {...tied(car => knA(car, armsAt(86, 74, 88, 56)), GLEN), hold:.3, dur:1.2, label:'Aufrecht knien, die Schlaufen in den Händen, die Arme weit und rund'},
  {...tied(car => knA(car, armsAt(86, 24, 88, -22)), GLEN), hold:.35, dur:1.4, label:'Die Arme vor der Brust schließen, als würdest du einen Baum umarmen'}
]};
// hands on the foot bar, shoulder width
const grip = (z = 17, k = [-.3, 1, .4]) => ({aR:{ik:[FBAR[0] - 2, FBAR[1] - 4.5, z], k}, aL:{ik:[FBAR[0] - 2, FBAR[1] - 4.5, -z], k:[k[0], k[1], -k[2]]}});
const kneeLegs = (car, hip) => { const kn = [car + 74, 144.1], an = [car + 32.4, 138], d1 = V.norm([kn[0] - hip[0], kn[1] - hip[1], 0]), d2 = V.norm([an[0] - kn[0], an[1] - kn[1], 0]); return bothL({D1:d1, D2:d2, ft:196, fs:.7}); };
const kst = (car, dx, low, up, h) => { const kn = [car + 74, 144.1], hip = [kn[0] + dx, kn[1] - Math.sqrt(LEN.th*LEN.th - dx*dx), 0]; return {car, hip, ...curl(low, up), h, ...kneeLegs(car, hip), ...grip(), bells:[]}; };
A3.pirfknee = {...RF, props:reformer(), note:'Dreh auf „Seite“: Oberkörper und Arme bleiben still, nur die Hüfte öffnet sich.', frames:[
  {...kst(70, -33, 34, 84, 112), hold:.25, dur:.8, label:'Knien, die Hände auf der Stange, der Rücken rund, die Füße an den Schulterstützen'},
  {...kst(47, -5, 32, 80, 108), hold:.3, dur:.9, label:'Den Schlitten mit den Beinen nach hinten schieben, der Rücken bleibt rund'}
]};
// standing on the carriage: heels at the shoulder rests, straight legs, the hips high
const eleph = (car, hx, hy, low, up, h) => ({car, hip:[car + hx, hy, 0], ...curl(low, up), h, ...bothL({ik:[car + 33, 145.6, 9], k:[1, 0, 0], ft:97}), ...grip(16, [-.2, 1, .3]), bells:[]});
A3.pirfelephant = {...RF, props:reformer(), note:'Dreh auf „Seite“: Die Schultern bleiben über den Händen fast an einem Fleck, die Beine schieben.', frames:[
  {...eleph(72, 55, 61.5, 74, 140, 166), hold:.3, dur:1, label:'Auf dem Schlitten stehen, die Fersen an den Schulterstützen, das Becken hoch, der Rücken rund'},
  {...eleph(47, 60, 63.2, 78, 126, 152), hold:.35, dur:1.2, label:'Mit den Beinen nach hinten schieben, mit dem Bauch zurückziehen'}
]};
// plank between foot bar and shoulder rests: d is how far the shoulders are behind the hands
const longS = (car, sx, sy) => { const sc = [sx, sy, 0], an = [car + 36, 137, 0], u = V.norm(V.sub(sc, an)), t = Math.atan2(u[0], -u[1])/D2R, hip = V.sub(sc, V.scale(u, 54)), a = 180 + t; return {car, hip, t, h:t + 6, ...bothL({a:[a, a], b:[1, 1], ft:141}), ...grip(18, [-1, .2, .3]), bells:[]}; };
const longAt = (car, sx) => { const x = car + 36, sy = 137 - Math.sqrt(Math.max(0, 141*141 - (sx - x)*(sx - x))); return longS(car, sx, sy); };
A3.pirflong = {...RF, props:reformer(), note:'Der ganze Körper bewegt sich als eine Linie, nur der Schulterwinkel ändert sich.', frames:[
  {...longAt(58, 205), hold:.35, dur:1.1, label:'Stütz auf der Fußstange, die Füße an den Schulterstützen, eine Linie von Kopf bis Ferse'},
  {...longAt(38, 187), hold:.35, dur:1.2, label:'Den Schlitten mit den Armen nach hinten schieben und wieder über die Hände kommen'}
]};
// beside the machine: the right foot on the floor, the left one on the carriage
const beside = {on:['knL', 'anL', 'toL', 'heL']}, floorR = x => ({ik:[x, G, 43], k:[1, 0, .05], ft:FT, fy:0}), gripS = (k = [-.3, 1, .3]) => ({aR:{ik:[FBAR[0] - 2, FBAR[1] - 4.5, 27], k}, aL:{ik:[FBAR[0] - 2, FBAR[1] - 4.5, -1], k:[k[0], k[1], -k[2]]}});
const scoot = (car, x, y, t) => ({car, hip:[x, y, 31], t, h:t + 8, lR:floorR(157), lL:{ik:[car + 33, 135.8, 17], k:[1, .7, -.1], ft:155}, ...gripS(), bells:[]});
A3.pirfscooter = {...RF, theta:30, props:reformer(beside), note:'Das Standbein und der Oberkörper bleiben still, nur das Bein auf dem Schlitten arbeitet.', frames:[
  {...scoot(70, 146, 102.5, 55), hold:.3, dur:.9, label:'Ein Fuß am Boden, der andere an der Schulterstütze, der Rücken lang'},
  {...scoot(41, 146, 102.5, 55), hold:.35, dur:1.1, label:'Den Schlitten mit dem Bein nach hinten schieben und langsam zurückholen'}
]};
const lung = (car, x, y, t, kx) => { const kn = [kx, 144.1, 19], an = [car + 32.5, 140, 18], hp = [x, y, 23]; return {car, hip:[x, y, 31], t, h:t - 8, lR:floorR(178), lL:{D1:V.norm(V.sub(kn, hp)), D2:V.norm(V.sub(an, kn)), ft:212, fs:.6}, ...gripS([-.6, 1, .3]), bells:[]}; };
A3.pirflunge = {...RF, theta:30, props:reformer(beside), note:'Du spürst die Dehnung vorn an der Hüfte des hinteren Beins.', frames:[
  {...lung(62, 150, 102, 53, 137.5), hold:.4, dur:1.4, label:'Ein Fuß neben dem Reformer, das andere Knie auf dem Schlitten, die Hände auf der Stange'},
  {...lung(33, 141, 122, 39, 107.5), hold:.8, dur:1.5, label:'Das Becken sinkt nach vorn und unten, der Schlitten fährt zurück'}
]};
// sitting sideways: chest to the viewer, the left hand on the foot bar
// the head turns with the shoulders by half, hy adds the rest; hl then tilts it to the foot bar
const SIDEW = {tw:90, ptw:90}, toV = (a, b) => V.norm(V.sub(b, a));
const merm = (car, t, bend, hx, arm, hl = 0) => { const hip = [car + hx, 140, 0], hR = V.add(hip, [-1, 0, 0], 8), hL = V.add(hip, [1, 0, 0], 8), kR = [hip[0] - 34, 144, 34], kL = [hip[0] + 22, 144, 38];
  return {car, hip, ...SIDEW, t, bend, h:0, hl:-(t + bend*.6) + hl, hy:36, lR:{D1:toV(hR, kR), D2:V.norm([-.35, 0, -1]), fa:35, fs:.8}, lL:{D1:toV(hL, kL), D2:V.norm([-1, 0, -.12]), fa:35, fs:.8}, aL:{ik:[FBAR[0] - 2, FBAR[1] - 4.5, 4], k:[.3, 1, .6]}, aR:arm, bells:[]}; };
A3.pirfmermaid = {...RF, theta:12, props:reformer(), note:'Auf dieser Seite schaut dich die Figur an. Danach setzt du dich andersherum hin.', frames:[
  {...merm(68, 2, 2, 78, {D1:V.norm([-.93, .3, .15]), D2:V.norm([-.95, .22, .2])}), hold:.35, dur:1.3, label:'Seitlich sitzen, eine Hand auf der Stange, der andere Arm lang zur Seite'},
  {...merm(40, 16, 34, 78, {D1:V.norm([-.1, -1, .15]), D2:V.norm([.78, -.62, .12])}), hold:.6, dur:1.5, label:'Den Schlitten hinausschieben, den freien Arm über den Kopf führen und die Seite lang machen'}
]};
// one foot on the platform, the other on the carriage, without the foot bar
const splitS = (car) => { const a = [car + 84, 145.6, 0], b = [213, 145.6, 0], w = 85.6, hl = Math.hypot((b[0] - a[0])/2 - 8, 0), y = 145.6 - Math.sqrt(w*w - hl*hl), m = (a[0] + b[0])/2; return {car, hip:[m, y, 0], ...SIDEW, t:0, h:0, hy:36, lR:{ik:a, k:[-.1, 0, 1], ft:FT, fy:90}, lL:{ik:b, k:[.1, 0, 1], ft:FT, fy:-90}, aR:{ik:[m - 17, y - 9, 2], k:[-1, .1, -.35]}, aL:{ik:[m + 17, y - 9, 2], k:[1, .1, -.35]}, bells:[]}; };
A3.pirfsplits = {...RF, theta:15, props:reformer({bar:false, on:['anR', 'toR', 'heR']}), note:'Die Fußstange ist abgesenkt und hier nicht gezeichnet. Dreh die Figur, um sie von vorn zu sehen.', frames:[
  {...splitS(68), hold:.35, dur:1.2, label:'Ein Fuß auf der festen Plattform, der andere auf dem Schlitten, die Hände an den Hüften'},
  {...splitS(36), hold:.4, dur:1.5, label:'Beide Beine öffnen, dann mit den Innenschenkeln langsam zurückziehen'}
]};
// face down on the long box, head to the pulleys
const pullB = (car, low, up, h, arm) => ({car, hip:[240 - car - 78, 111.5, 0], ...curl(low, up), h, ...bothL({a:[270, 270], b:[3, 3], ft:229, fs:.8}), ...arm, bells:[]});
const PLEN = ropeAt(pullB(66, 90, 88, 86, armsAt(118, 8)), 'ha', true), pullAt = (low, up, h, a, b) => tied(car => pullB(car, low, up, h, armsAt(a, b)), PLEN, 'ha', true);
A3.pirfpull = {...RF, pingpong:true, props:reformer({flip:true, box:true, held:'hand'}), angles:true, note:'Hier liegst du auf der Box und schaust zu den Seilrollen.', frames:[
  {...pullAt(90, 88, 86, 118, 8), hold:.35, dur:.6, label:'Bauchlage auf der Box, die Hände an den Seilen, die Arme lang nach vorn unten'},
  {...pullAt(89, 80, 77, 170, 17), hold:0, dur:.6, label:'Die Arme an den Seiten der Box vorbei nach hinten ziehen'},
  {...pullAt(87, 72, 68, 220, 13), hold:0, dur:.6, label:'Weiter eng am Körper, die Brust hebt sich'},
  {...pullAt(86, 66, 62, 258, 6), hold:.5, dur:.7, label:'Die Hände an den Hüften, der Nacken bleibt lang, dann langsam zurück'}
]};

// the picture starts just above the highest point the figure reaches, from whatever side you look at it
for (const id in A3) if (/^pi(?!stol)/.test(id)){
  const def = A3[id], ph = (def.pitch || 0)*D2R, cp = Math.cos(ph), sn = Math.sin(ph); let hi = 60;
  for (const f of def.proc ? def.proc.steps.map(def.proc.pose) : prepare(def).frames){ const J = joints3(f, null); for (const k of ['head', 'knR', 'knL', 'toR', 'toL', 'fiR', 'fiL', 'elR', 'elL', 'shR', 'shL']) if (J[k]) hi = Math.min(hi, 188 - 70*sn + (J[k][1] - 188)*cp - Math.hypot(J[k][0] - 120, J[k][2])*sn - (k === 'head' ? 14 : 8)); }
  def.top = Math.max(-42, Math.floor(hi) - 6);
}
