/* ---------- Pilates on the mat ---------- */
// Lying and sitting figures: the spine rests on the mat with the hip joint 9.5 above it (y 173). A rounded back is written with
// curl(low, up): direction of the lower and of the upper spine, 270 lying, 360 upright, larger numbers bent forward.
const MATY = 182.5, PH = [128, 173, 0], curl = (low, up) => ({t:(low + up)/2, bend:up - low}), flat = (k = 0) => ({a:[90 - k, 90 - k], b:[1, 1], ft:22 - k}), bothL = l => ({lR:l, lL:l});
const legsAt = (a, b = 1) => bothL({a:[a, a], b:[b, b], ft:a - 42}), armsAt = (a, b = 5, a2 = a, b2 = b) => ({aR:{a:[a, a2], b:[b, b2]}, aL:{a:[a, a2], b:[b, b2]}});
const joint = (hip, side, a1, b1, a2, b2) => { const hp = V.add(hip, [0, 0, 1], 8*side), kn = V.add(hp, sdir(a1, b1, side), LEN.th), an = V.add(kn, sdir(a2, b2, side), LEN.sh); return {kn, an}; };
// both hands on the shin(s) that are drawn to the chest
const shinAt = (hip, side, u, off, a1 = -26, a2 = 108) => { const j = joint(hip, side, a1, 0, a2, 0); return V.add(V.lerp(j.kn, j.an, u), off); };
// a foot on the mat, given by directions, so that it can be mixed with a leg in the air; the foot is written relative to the shin
const planted = (hip, side, x = 172, z = 9) => { const hp = V.add(hip, [0, 0, 1], 8*side), q = ik3(hp, [x, GM, z*side], LEN.th, LEN.sh, [0, -1, .1*side], ROM.knee), D1 = V.norm(V.sub(q.mid, hp)), D2 = V.norm(V.sub(q.end, q.mid));
  return {D1, D2, fa:Math.asin(clamp(V.dot(sdir(FT), D2), -1, 1))/D2R}; };
const TUCK = {a:[-26, 108], b:[0, 0], fa:38}, UPC = {...curl(270, 312), h:336};
// fingers beside the head, elbows wide
const headHold = (hip, low, up, h, roll = 0, open = 1) => { const f = frameAt(hip, (low + up)/2, roll, 0, 0, 0, up - low), hd = V.add(f.sc, sdir(h), LEN.neck), turn = v => rotAxis(v, sdir(h), -roll*.5*D2R), back = V.scale(turn(sdir(h + 90)), -1), lat = turn([0, 0, 1]);
  const at = s => ({ik:V.add(V.add(hd, back, 7.5), lat, 13.5*s), k:V.add(V.add(V.scale(f.Ls, s*open), f.dT, .35), f.Fw, .25)}); return {aR:at(1), aL:at(-1)}; };

A3.pihundred = {theta:30, mat:true, angles:true, note:'Der Kopf bleibt oben, der untere Rücken liegt auf. Zieht es im Rücken, stell die Beine höher oder beug die Knie im rechten Winkel.', frames:[
  {hip:PH, ...UPC, ...legsAt(52), ...armsAt(99, 4), bells:[], hold:0, dur:.3, label:'Oberkörper aufgerollt, Beine lang: Die Arme pumpen in kleinen, schnellen Schlägen'},
  {hip:PH, ...UPC, ...legsAt(52), ...armsAt(87, 4), bells:[], hold:0, dur:.3, label:'Fünf Schläge lang einatmen, fünf Schläge lang ausatmen'}
]};
A3.pirollup = {theta:25, mat:true, angles:true, pingpong:true, note:'Dreh auf „Seite“: Dann siehst du, wie sich der Rücken Wirbel für Wirbel von der Matte löst.', frames:[
  {hip:PH, ...curl(270, 270), h:270, ...bothL(flat()), ...armsAt(-83, 5), bells:[], hold:.35, dur:.9, label:'Lang liegen, die Arme über dem Kopf, die Rippen bleiben unten'},
  {hip:PH, ...curl(270, 306), h:332, ...bothL(flat()), ...armsAt(30, 3), bells:[], hold:0, dur:.7, label:'Arme zur Decke, Kinn zur Brust, den Oberkörper aufrollen'},
  {hip:PH, ...curl(302, 362), h:396, ...bothL(flat()), ...armsAt(84, 2), bells:[], hold:0, dur:.7, label:'Langsam weiterrollen, die Beine bleiben liegen'},
  {hip:PH, ...curl(368, 432), h:462, ...bothL(flat()), ...armsAt(101, 2), bells:[], hold:.35, dur:.9, label:'Über die Beine nach vorn strecken, der Rücken bleibt rund, dann genauso zurück'}
]};
const CIR = {hip:PH, t:270, h:270, lL:flat(), ...armsAt(93, 14), bells:[]}, cir = (a, b) => ({a:[a, a], b:[b, b], ft:a - 42});
A3.picircle = {theta:50, pitch:24, mat:{x0:14, x1:232, w:42}, note:'Diese Figur ist leicht von oben gezeigt, damit du den Kreis siehst.', frames:[
  {...CIR, lR:cir(2, 2), hold:.1, dur:.55, label:'Ein Bein zeigt zur Decke, das andere liegt lang'},
  {...CIR, lR:cir(14, -17), hold:0, dur:.55, label:'Das Bein über die Mitte führen'},
  {...CIR, lR:cir(40, 3), hold:0, dur:.55, label:'Nach unten kreisen, nur so tief, wie das Becken still bleibt'},
  {...CIR, lR:cir(16, 27), hold:0, dur:.55, label:'Außen herum wieder nach oben'}
]};
// rolling like a ball: one rigid, round shape turns by q degrees about the point that touches the mat, so it neither slips nor sinks in
const ballLow = q => { const S = [[0, 0, 0]]; let best = 0; for (const [a, l] of [[-36 - q, LEN.lum], [34 - q, LEN.tho1], [34 - q, LEN.tho2]]) S.push(V.add(S[S.length - 1], sdir(a), l));
  const R = [9.5, 8.5, 10.5, 9.5]; for (let i = 0; i < 3; i++) for (let k = 0; k <= 10; k++) best = Math.max(best, V.lerp(S[i], S[i + 1], k/10)[1] + lerp(R[i], R[i + 1], k/10)); return best; };
const ballWay = [0]; for (let q = 0; q < 110; q++) ballWay.push(ballWay[q] + (ballLow(q) + ballLow(q + 1))/2*D2R);
const ballPose = q => {
  const low = -36 - q, up = 34 - q, n = Math.floor(q), hip = [142 - lerp(ballWay[n], ballWay[n + 1], q - n), MATY - ballLow(q), 0], th = 22 - q, sh = 160 - q;
  const on = s => { const j = joint(hip, s, th, 0, sh, 0); return {ik:V.add(V.add(V.lerp(j.kn, j.an, .52), sdir(sh - 90), 6.5), [0, 0, 1], 5*s), k:V.add(V.scale(sdir(up - 90), .4), [0, 0, 1], s)}; };
  return makePose({hip, ...curl(low, up), h:up + 40, ...bothL({a:[th, sh], b:[0, 0], fa:32}), aR:on(1), aL:on(-1), bells:[]});
};
A3.pirolling = {theta:20, mat:true, note:'Die Form bleibt die ganze Zeit gleich, nur der Körper rollt. Dreh auf „Seite“.', proc:{period:3.2, steps:[0, .25, .5, .75],
  pose:ph => ballPose(9 + 43*(1 - Math.cos(ph*2*Math.PI))), label:ph => ph < .12 || ph >= .88 ? 'Klein und rund auf dem Gesäß balancieren, die Füße schweben' : ph < .4 ? 'Einatmen und über den runden Rücken zurückrollen' : ph < .62 ? 'Nur bis auf die Schulterblätter, nie auf den Nacken' : 'Ausatmen und zurück ins Gleichgewicht rollen'}};
const SLS = {hip:PH, ...UPC, bells:[]}, OUT = {a:[60, 64], b:[1, 1], fa:48, ft:20};      // hardly bent, so that the foot follows the shin on the whole way
const slsArms = s => ({['a' + (s > 0 ? 'R' : 'L')]:{ik:shinAt(PH, s, .74, [1, -6.5, 4*s]), k:[-.2, 0, s]}, ['a' + (s > 0 ? 'L' : 'R')]:{ik:shinAt(PH, s, .16, [1, -8, -5*s]), k:[-.3, .2, -s]}});
A3.pisls = {theta:30, mat:true, frames:[
  {...SLS, lR:TUCK, lL:OUT, ...slsArms(1), hold:.25, dur:.6, label:'Ein Knie zur Brust ziehen, das andere Bein lang strecken'},
  {...SLS, lL:TUCK, lR:OUT, ...slsArms(-1), hold:.25, dur:.6, label:'Fließend wechseln, Kopf und Schultern bleiben oben'}
]};
A3.pidls = {theta:30, mat:true, note:'Dreh auf „Vorn“ oder „Schräg“: Dann siehst du, wie die Arme außen herum zurück zu den Schienbeinen kreisen.', frames:[
  {hip:PH, ...UPC, ...bothL(TUCK), aR:{ik:shinAt(PH, 1, .5, [1, -6.5, 4]), k:[-.2, 0, 1]}, aL:{ik:shinAt(PH, -1, .5, [1, -6.5, -4]), k:[-.2, 0, -1]}, bells:[], hold:.3, dur:.8, label:'Klein: Knie zur Brust, die Hände an den Schienbeinen'},
  {hip:PH, ...UPC, ...bothL({a:[52, 56], b:[1, 1], fa:48, ft:12}), ...armsAt(-46, 4), bells:[], hold:.3, dur:.55, label:'Lang: Arme und Beine in entgegengesetzte Richtungen strecken'},
  {hip:PH, ...UPC, ...bothL({a:[24, 92], b:[1, 1], fa:38}), ...armsAt(40, 76), bells:[], hold:0, dur:.55, label:'Die Arme außen herum kreisen und wieder klein werden'}
]};
const CRI = (s, r) => ({hip:PH, ...curl(270, 314), h:336, roll:r, ...headHold(PH, 270, 314, 336, r), bells:[]});
const CRM = {...CRI(1, 0), ...bothL({a:[12, 88], b:[0, 0], fa:40})};
A3.picriss = {theta:40, pitch:14, mat:{x0:14, x1:232, w:36}, note:'Die Drehung kommt aus den Rippen: Die Schulter wandert zum Knie, der Ellbogen bleibt weit.', frames:[
  {...CRI(1, 38), lL:TUCK, lR:OUT, hold:.35, dur:.5, label:'Eine Schulter dreht zum gegenüberliegenden Knie, das andere Bein ist lang'},
  {...CRM, hold:0, dur:.5, label:'Über die Mitte, der Oberkörper bleibt oben'},
  {...CRI(-1, -38), lR:TUCK, lL:OUT, hold:.35, dur:.5, label:'Zur anderen Seite drehen, ohne am Kopf zu ziehen'},
  {...CRM, hold:0, dur:.5, label:'Über die Mitte, der Oberkörper bleibt oben'}
]};
const SITL = (b = 14) => bothL({a:[90, 90], b:[b, b], ft:8}), SH0 = [98, 173, 0];
A3.pispine = {theta:35, mat:true, frames:[
  {hip:SH0, ...curl(361, 363), h:363, ...SITL(), ...armsAt(89, 3), bells:[], hold:.35, dur:1.3, label:'Aufrecht sitzen, die Beine etwas weiter als hüftbreit, die Arme nach vorn'},
  {hip:SH0, ...curl(368, 440), h:476, ...SITL(), ...armsAt(97, 3), bells:[], hold:.5, dur:1.2, label:'Ausatmen und Wirbel für Wirbel nach vorn abrollen, wie über einen großen Ball'}
]};
const SAWH = [100, 173, 0], SAWL = {hip:SAWH, ...SITL(27), bells:[]}, long = d => ({D1:V.norm(d), D2:V.norm(d)}), SAWM = {...SAWL, t:2, h:2, aR:long([0, -.04, 1]), aL:long([0, -.04, -1]), hold:.25, dur:.9};
// one arm passes the little toe, the other one points away from it, both in one line
const sawS = s => { const p = {t:28, bend:34, lean:9*s, llean:13*s, tw:52*s, h:66, hl:10*s, hy:22*s}, R = s > 0, f = frameAt(SAWH, p.t, 0, p.lean, p.llean, p.tw, p.bend);
  return {...SAWL, ...p, [R ? 'aL' : 'aR']:long(V.sub([178, 168, 49*s], R ? f.shL : f.shR)), [R ? 'aR' : 'aL']:long(V.add(V.scale(f.Ls, s), [0, -1, 0], .3)), hold:.4, dur:1, label:R ? 'Drehen, dann mit der Hand am kleinen Zeh vorbei „sägen“' : 'Aufrichten und zur anderen Seite'}; };
A3.pisaw = {theta:55, pitch:26, mat:{x0:60, x1:215, w:60}, note:'Diese Figur ist leicht von oben gezeigt. Beide Sitzknochen bleiben am Boden.', frames:[
  {...SAWM, label:'Aufrecht sitzen, die Beine weit, die Arme zur Seite'}, sawS(1), {...SAWM, label:'Über die Mitte aufrichten'}, sawS(-1)
]};
const PRN = {hip:[112, 172, 0], lR:{a:[270, 270], b:[3, 3], ft:229, fs:.8}, lL:{a:[270, 270], b:[3, 3], ft:229, fs:.8}, bells:[]}, swH = z => ({ik:[164, 178, z], k:[-1, -.5, z/60]});
A3.piswan = {theta:25, mat:{x0:8, x1:226, w:36}, frames:[
  {...PRN, ...curl(90, 90), h:92, aR:swH(25), aL:swH(-25), hold:.35, dur:1.3, label:'Auf dem Bauch, die Hände neben den Schultern, das Schambein liegt auf der Matte'},
  {...PRN, ...curl(79, 50), h:40, aR:swH(25), aL:swH(-25), hold:.5, dur:1.3, label:'Lang werden und die Brust heben, die Ellbogen bleiben leicht gebeugt'}
]};
const SWI = {hip:[112, 172, 0], ...curl(86, 72), h:78, bells:[]}, swA = a => ({a:[a, a], b:[5, 5]}), swL = a => ({a:[a, a], b:[3, 3], ft:a - 41});
A3.piswim = {theta:30, mat:{x0:8, x1:232, w:36}, angles:true, frames:[
  {...SWI, aR:swA(65), aL:swA(80), lL:swL(285), lR:swL(273), hold:0, dur:.32, label:'Arme und Beine schweben: rechter Arm und linkes Bein höher'},
  {...SWI, aR:swA(80), aL:swA(65), lL:swL(273), lR:swL(285), hold:0, dur:.32, label:'Schnell und klein wechseln wie beim Kraulen, der Bauch bleibt fest'}
]};
const bridgeA = {aR:{a:[93, 93], b:[8, 8]}, aL:{a:[93, 93], b:[8, 8]}}, UPB = {hip:[133, 151, 0], t:246, h:274}, brArm = {aR:{ik:[139, 179, 25], k:[0, -1, .4]}, aL:{ik:[139, 179, -25], k:[0, -1, -.4]}};
const brL = z => ({ik:[172, GM, z], k:[0, -1, .1*Math.sign(z)], ft:FT});
const BRL = [137, 173, 0], BRM = [135.2, 162, 0], air = (a, k = 4) => ({a:[a, a + k], b:[0, 0], fa:36});
A3.pibridge = {theta:30, mat:true, pingpong:true, note:'Dreh auf „Seite“: Das Becken bleibt oben und gerade, während sich das Bein bewegt.', frames:[
  {hip:BRL, t:270, h:272, lR:planted(BRL, 1), lL:brL(-9), ...brArm, bells:[], hold:.3, dur:.55, label:'Rückenlage, die Füße hüftbreit aufgestellt'},
  {hip:BRM, t:258, h:273, lR:planted(BRM, 1), lL:brL(-9), ...brArm, bells:[], hold:0, dur:.55, label:'Das Becken Wirbel für Wirbel nach oben rollen'},
  {...UPB, lR:planted(UPB.hip, 1), lL:brL(-9), ...brArm, bells:[], hold:.2, dur:.7, label:'Schulter, Hüfte und Knie bilden eine Linie'},
  {...UPB, lR:air(60), lL:brL(-9), ...brArm, bells:[], hold:.2, dur:.8, label:'Ein Bein auf Höhe des anderen Knies strecken'},
  {...UPB, lR:air(2), lL:brL(-9), ...brArm, bells:[], hold:.25, dur:.8, label:'Gestreckt zur Decke kicken und wieder senken, das Becken bleibt oben'}
]};
// lying on the left side, head to the right, the chest faces you in the side view
const SD = {hip:[108, 170, 0], t:85, roll:-90, proll:-90, h:78, hl:0, aL:{ik:[214, 178, 2], k:[0, 0, 1]}, bells:[]}, sdA = {ik:[146, 178, 26], k:[0, -1, .5]}, sdL = {a:[271, 271], b:[-8, -8], ft:90, fy:-98};
const sideLeg = (b, up = 0) => ({a:[270 + up, 270 + up], b:[b, b], ft:90, fy:90 - b});
A3.pisidekick = {theta:35, pitch:26, mat:{x0:10, x1:226, w:46}, note:'Diese Figur ist leicht von oben gezeigt. Dreh sie, dann siehst du, dass Becken und Oberkörper still bleiben.', frames:[
  {...SD, aR:sdA, lL:sdL, lR:sideLeg(50, 3), hold:.25, dur:.9, label:'Seitlage: das obere Bein auf Hüfthöhe nach vorn schwingen, zweimal nachfedern'},
  {...SD, aR:sdA, lL:sdL, lR:sideLeg(-16, 3), hold:.25, dur:.9, label:'Lang nach hinten ziehen, ohne dass das Becken kippt'}
]};
A3.piteaser = {theta:25, mat:true, angles:true, pingpong:true, note:'Leichter wird es mit gebeugten Knien oder wenn du nur ein Bein streckst.', frames:[
  {hip:PH, ...curl(270, 270), h:270, ...legsAt(56), ...armsAt(-80, 5), bells:[], hold:.35, dur:.9, label:'Rückenlage, die Beine schräg nach oben, die Arme über dem Kopf'},
  {hip:PH, ...curl(276, 322), h:346, ...legsAt(52), ...armsAt(48, 3), bells:[], hold:0, dur:.7, label:'Mit den Armen aufrollen, die Beine bleiben ruhig'},
  {hip:PH, ...curl(312, 324), h:330, ...legsAt(48), ...armsAt(62, 3), bells:[], hold:.6, dur:.9, label:'Zum V: Der Rücken wird lang, die Arme zeigen zu den Füßen, dann langsam abrollen'}
]};
const PLK = {hip:[112.3, 142.5, 0], t:70, h:75, aR:{ik:[158, 179, 22], k:[-1, 0, .3]}, aL:{ik:[158, 179, -22], k:[-1, 0, -.3]}, bells:[]}, plD = {a:[254, 254], b:[1, 1], ft:165}, plU = {a:[270, 270], b:[1, 1], ft:228};
A3.pilegpull = {theta:25, mat:{x0:14, x1:200, w:32}, pingpong:true, frames:[
  {...PLK, lR:plU, lL:plD, hold:.35, dur:.7, label:'Ein gestrecktes Bein eine Fußlänge heben, das Becken bleibt still'},
  {...PLK, lR:plD, lL:plD, hold:.25, dur:.7, label:'Gestreckter Stütz: Der Körper bildet eine Linie'},
  {...PLK, lR:plD, lL:plU, hold:.35, dur:.7, label:'Absetzen und die Seite wechseln'}
]};

/* ---------- Pilates with small equipment ---------- */
// Redondo ball: about 22 cm across; between the knees or ankles it is as wide as the room that is left
const between = (a, b, off = [0, 0, 0]) => J => V.add(V.lerp(J[a], J[b], .5), off), room = (a, b, ra) => J => V.len(V.sub(J[a], J[b]))/2 - ra;
const atThigh = (s, u) => J => V.lerp(J['hp' + s], J['kn' + s], u), kneeBall = {ball:J => V.lerp(atThigh('R', .9)(J), atThigh('L', .9)(J), .5), r:J => V.len(V.sub(atThigh('R', .9)(J), atThigh('L', .9)(J)))/2 - 5.2};
const brZ = (hip, z) => ({hip, lR:brL(z), lL:brL(-z)});
A3.piballbridge = {theta:40, mat:true, props:[kneeBall], pingpong:true, note:'Dreh auf „Vorn“: Der Ball bleibt die ganze Zeit fest zwischen den Knien.', frames:[
  {...brZ([137, 173, 0], 17), t:270, h:272, ...brArm, bells:[], hold:.35, dur:.6, label:'Rückenlage, der Ball zwischen den Knien, leicht zusammendrücken'},
  {...brZ([135.2, 162, 0], 16.5), t:258, h:273, ...brArm, bells:[], hold:0, dur:.6, label:'Das Becken kippen und Wirbel für Wirbel hochrollen'},
  {...brZ([133, 151, 0], 15.5), t:246, h:274, ...brArm, bells:[], hold:.6, dur:.8, label:'Oben den Ball kräftiger drücken, dann von oben nach unten abrollen'}
]};
// the ball lies on the mat and supports the lower back
const BKH = [122, 173, 0], bkLegs = {lR:{ik:[170, GM, 11], k:[0, -1, .1], ft:FT}, lL:{ik:[170, GM, -11], k:[0, -1, -.1], ft:FT}};
A3.piballcurl = {theta:25, mat:{x0:40, x1:200, w:32}, angles:true, props:[{ball:[100, 173.2, 0], r:10.4, sq:[1.06, .9], dz:-14}], note:'Dreh auf „Seite“: Der Ball stützt den unteren Rücken, der Rücken bleibt rund.', frames:[
  {hip:BKH, ...curl(343, 366), h:372, ...bkLegs, ...armsAt(84, 3), bells:[], hold:.35, dur:1.2, label:'Sitzen, die Füße aufgestellt, der Ball liegt hinter dem unteren Rücken'},
  {hip:BKH, ...curl(312, 338), h:358, ...bkLegs, ...armsAt(66, 3), bells:[], hold:.5, dur:1.1, label:'Rund in den Ball lehnen, der Bauch bleibt fest, dann wieder aufrollen'}
]};
// the ball under the sacrum tilts the trunk: the shoulders stay on the mat
const TPH = [133, 156.8, 0], tpArm = {aR:{a:[98, 98], b:[52, 52]}, aL:{a:[98, 98], b:[52, 52]}}, tpL = q => ({a:[lerp(-4, 34, q), lerp(92, 136, q)], b:[0, 0], fa:34});
A3.piballtap = {theta:30, mat:true, props:[{ball:[129, 173.6, 0], r:11, sq:[1.12, .81], dz:-6}], pingpong:true, frames:[
  {hip:TPH, t:253.5, h:274, lR:tpL(1), lL:tpL(0), ...tpArm, bells:[], hold:.2, dur:.8, label:'Der Ball liegt unter dem Kreuzbein. Einen Fuß Richtung Matte senken'},
  {hip:TPH, t:253.5, h:274, lR:tpL(0), lL:tpL(0), ...tpArm, bells:[], hold:.25, dur:.8, label:'Beide Knie über der Hüfte, das Becken bleibt ruhig auf dem Ball'},
  {hip:TPH, t:253.5, h:274, lR:tpL(0), lL:tpL(1), ...tpArm, bells:[], hold:.2, dur:.8, label:'Mit der anderen Seite wechseln'}
]};
const ankleBall = {ball:J => V.lerp(V.lerp(J.knR, J.anR, .88), V.lerp(J.knL, J.anL, .88), .5), r:J => V.len(V.sub(V.lerp(J.knR, J.anR, .88), V.lerp(J.knL, J.anL, .88)))/2 - 4};
const sbL = (up, dn) => ({lR:{a:[270 + up, 270 + up], b:[-6, -6], ft:90, fy:96}, lL:{a:[270 + dn, 270 + dn], b:[6, 6], ft:90, fy:-96}});
A3.piballside = {theta:25, pitch:14, mat:{x0:10, x1:226, w:42}, props:[ankleBall], note:'Dreh die Figur: Schultern, Hüfte und Füße bleiben in einer Linie.', frames:[
  {...SD, aR:sdA, ...sbL(9.5, 1), hold:.35, dur:1, label:'Seitlage, der Ball zwischen den Unterschenkeln, der Körper lang'},
  {...SD, aR:sdA, ...sbL(24, 15.5), hold:.45, dur:1.1, label:'Beide Beine zusammen heben, den Ball drücken, langsam senken'}
]};

/* the band runs from the hands around the soles */
const sole = (s, u = .62) => J => V.add(V.lerp(J['an' + s], J['to' + s], u), V.norm(V.sub(J['an' + s], J['kn' + s])), 3.4), soles = [[sole('R'), 'haR'], [sole('L'), 'haL'], [sole('R'), sole('L')]];
const BDH = [104, 173, 0], bdL = bothL({a:[90, 90], b:[2, 2], ft:4}), bdPull = (hip, low, up, a, l) => { const f = frameAt(hip, (low + up)/2, 0, 0, 0, 0, up - low), at = s => ({ik:V.add(V.add(s > 0 ? f.shR : f.shL, sdir(a), l), [0, 0, 1], -7*s), k:[0, 1, .5*s]}); return {aR:at(1), aL:at(-1)}; };
A3.pibandroll = {theta:25, mat:true, band:soles, pingpong:true, note:'Das Band hilft dir beim Auf- und Abrollen. Je kürzer du es fasst, desto leichter wird es.', frames:[
  {hip:BDH, ...curl(360, 363), h:364, ...bdL, ...bdPull(BDH, 360, 363, 106, 57.5), bells:[], hold:.35, dur:.9, label:'Aufrecht sitzen, das Band um die Fußsohlen, die Arme lang'},
  {hip:BDH, ...curl(318, 364), h:396, ...bdL, ...bdPull(BDH, 318, 364, 101, 58), bells:[], hold:.2, dur:.9, label:'Das Becken kippen und Wirbel für Wirbel nach hinten abrollen'},
  {hip:BDH, ...curl(274, 306), h:336, ...bdL, ...bdPull(BDH, 274, 306, 88, 58.5), bells:[], hold:.25, dur:1, label:'So weit, wie der Rücken rund bleibt, dann mit dem Band wieder aufrollen'}
]};
const LPR = [122, 173, 0], lpA = {aR:{ik:[96, 156, 19], k:[-.2, 1, .6]}, aL:{ik:[96, 156, -19], k:[-.2, 1, -.6]}};
A3.pibandpress = {theta:30, mat:true, band:soles, frames:[
  {hip:LPR, t:270, h:274, ...bothL({a:[-14, 112], b:[2, 2], fa:4}), ...lpA, bells:[], hold:.3, dur:1.2, label:'Rückenlage, das Band um die Fußsohlen, die Knie gebeugt über dem Bauch'},
  {hip:LPR, t:270, h:274, ...bothL({a:[46, 51], b:[2, 2], fa:4}), ...lpA, bells:[], hold:.35, dur:1.4, label:'Die Beine schräg nach oben ins Band strecken, langsam zurück'}
]};
const rwA = (x, y, z, k) => ({aR:{ik:[x, y, z], k:[k, .5, .35]}, aL:{ik:[x, y, -z], k:[k, .5, -.35]}});
A3.pibandrow = {theta:30, mat:true, band:soles, frames:[
  {hip:BDH, t:0, h:0, ...bdL, ...rwA(160, 134, 13, 0), bells:[], hold:.3, dur:1, label:'Aufrecht sitzen, das Band um die Fußsohlen, die Arme lang'},
  {hip:BDH, t:0, h:0, ...bdL, ...rwA(119, 141, 21, -1), bells:[], hold:.45, dur:1.3, label:'Die Ellbogen eng nach hinten ziehen, die Schulterblätter zusammen'}
]};
// side lying with bent knees: the heels stay together, the upper knee opens; the band is tied around the thighs
const CLH = [112, 170, 0], CLB = {...SD, hip:CLH, aL:{ik:[218, 178, 2], k:[0, 0, 1]}, aR:{ik:[149, 178, 26], k:[0, -1, .5]}};
const clamAt = open => { const hpL = [112, 178, 0], d = (a, y) => [-Math.cos(a*D2R)*Math.cos(y*D2R), -Math.sin(y*D2R), Math.sin(a*D2R)*Math.cos(y*D2R)], knL = V.add(hpL, d(42, 0), LEN.th), anL = V.add(knL, d(-46, 0), LEN.sh); return {lL:{ik:anL, k:d(42, 0), fa:22, fs:.9}, lR:{ik:V.add(anL, [0, -8.5, 0]), k:V.norm(V.add(d(42, 0), [0, -1, 0], open)), fa:22, fs:.9}}; };
const loopAt = u => [[J => V.add(atThigh('R', u)(J), [0, 0, 6]), J => V.add(atThigh('L', u)(J), [0, 0, 6]), 9], [J => V.add(atThigh('R', u)(J), [-5, 0, -5]), J => V.add(atThigh('L', u)(J), [-5, 0, -5]), -6]];
A3.pibandclam = {theta:30, pitch:22, mat:{x0:28, x1:228, w:48}, band:loopAt(.8), note:'Diese Figur ist leicht von oben gezeigt. Das Band liegt knapp über den Knien.', frames:[
  {...CLB, ...clamAt(0), hold:.3, dur:1, label:'Seitlage, die Knie gebeugt, das Band um die Oberschenkel, die Fersen zusammen'},
  {...CLB, ...clamAt(1.1), hold:.45, dur:1.2, label:'Das obere Knie öffnen wie eine Muschel, das Becken bleibt still'}
]};

/* Pilates ring: about 36 cm across. It gets narrower between the pads and longer the other way when it is pressed. */
const hoop = f => [1, -1].map(half => ({half, ring:J => { const {a, b, v, in:n = 3} = f(J), w = V.sub(b, a), l = V.len(w)/2 - n, u = V.scale(V.norm(w), l); return {c:V.lerp(a, b, .5), u, v:V.scale(V.norm(ortho(v, V.norm(w))), 18 + (18 - l)*.75)}; }}));
const KNH = [112, 133, 0], KNL = {hip:KNH, t:0, h:0, ...kneel(180), bells:[]}, rgA = z => ({aR:{ik:[152, 92, z], k:[-.2, .5, 1]}, aL:{ik:[152, 92, -z], k:[-.2, .5, -1]}});
A3.piringchest = {theta:55, mat:{x0:44, x1:200, w:32}, props:hoop(J => ({a:J.haL, b:J.haR, v:[.35, -1, 0], in:3.5})), note:'Von vorn siehst du, wie sich der Ring verformt.', frames:[
  {...KNL, ...rgA(21), hold:.25, dur:.7, label:'Aufrecht knien, den Ring mit den Handflächen vor der Brust halten'},
  {...KNL, ...rgA(16.5), hold:.4, dur:.8, label:'Ausatmen und drücken, die Schultern bleiben tief und die Ellbogen weich'}
]};
const thighIn = s => J => V.add(V.lerp(J['hp' + s], J['kn' + s], .86), [0, 0, s === 'R' ? -5.6 : 5.6]);
const rgK = z => ({lR:{ik:[176, GM, 15], k:[0, -1, z], ft:FT}, lL:{ik:[176, GM, -15], k:[0, -1, -z], ft:FT}});
A3.piringinner = {theta:65, mat:true, props:hoop(J => ({a:thighIn('L')(J), b:thighIn('R')(J), v:[0, 1, 0], in:-.5})), note:'Dreh auf „Vorn“: Beide Knie drücken gleichmäßig von außen gegen den Ring.', frames:[
  {hip:[137, 173, 0], t:270, h:272, ...rgK(.42), ...brArm, bells:[], hold:.25, dur:.7, label:'Rückenlage, die Füße stehen, der Ring klemmt zwischen den Knien'},
  {hip:[137, 173, 0], t:270, h:272, ...rgK(.24), ...brArm, bells:[], hold:.5, dur:.9, label:'Ausatmen und den Ring zusammendrücken, drei Sekunden halten, langsam lösen'}
]};
const shinIn = s => J => V.add(V.lerp(J['kn' + s], J['an' + s], .86), [0, 0, s === 'R' ? -3.6 : 3.6]);
A3.piringlower = {theta:45, mat:true, props:hoop(J => ({a:shinIn('L')(J), b:shinIn('R')(J), v:V.sub(J.anR, J.knR), in:-.5})), frames:[
  {hip:PH, ...UPC, lR:{a:[4, 4], b:[8, 8], ft:-38}, lL:{a:[4, 4], b:[8, 8], ft:-38}, ...headHold(PH, 270, 312, 336), bells:[], hold:.3, dur:1.3, label:'Rückenlage, die Beine zur Decke, der Ring zwischen den Knöcheln'},
  {hip:PH, ...UPC, lR:{a:[46, 46], b:[6.5, 6.5], ft:4}, lL:{a:[46, 46], b:[6.5, 6.5], ft:4}, ...headHold(PH, 270, 312, 336), bells:[], hold:.25, dur:1.1, label:'Den Ring drücken und die Beine senken, nur so tief, wie der Rücken liegen bleibt'}
]};

/* small dumbbells: the same as in the gym section, only light */
const upright = () => [0, -1, 0];
A3.pihug = {theta:60, angles:true, mat:{x0:44, x1:200, w:32}, props:pairDB(upright), note:'Von vorn oder schräg siehst du den Bogen am besten.', frames:[
  {...KNL, ...armsAt(86, 74, 88, 56), hold:.3, dur:1.2, label:'Aufrecht knien, die Arme weit und rund geöffnet, die Schultern tief'},
  {...KNL, ...armsAt(86, 24, 88, -24), hold:.35, dur:1.3, label:'Die Arme vor der Brust schließen, als würdest du einen Baum umarmen'}
]};
A3.piarcs = {theta:30, angles:true, mat:true, props:pairDB(neutral), frames:[
  {hip:PH, t:270, h:274, ...bothL({a:[0, 92], b:[1, 1], fa:34}), ...armsAt(2, 2), bells:[], hold:.25, dur:1.2, label:'Rückenlage, die Knie über der Hüfte, die Arme senkrecht über den Schultern'},
  {hip:PH, t:270, h:274, ...bothL({a:[0, 92], b:[1, 1], fa:34}), ...armsAt(-62, 4), bells:[], hold:.35, dur:1.2, label:'Die Arme hinter den Kopf senken, die Rippen bleiben unten, dann zurück'}
]};
A3.piserve = {theta:50, angles:true, mat:{x0:44, x1:200, w:32}, props:pairDB(alongZ), pingpong:true, frames:[
  {...KNL, ...armsAt(182, 6, 92, 0), hold:.3, dur:1, label:'Aufrecht knien, die Ellbogen an den Rippen, die Handflächen nach oben'},
  {...KNL, ...armsAt(106, 3, 88, 1), hold:.2, dur:.9, label:'Die Arme nach vorn strecken, als würdest du ein Tablett reichen'},
  {...KNL, ...armsAt(98, 62, 90, 58), hold:.3, dur:1, label:'Auf Schulterhöhe zur Seite öffnen, dann denselben Weg zurück'}
]};

/* ankle weights */
const cuff = s => rod(J => V.lerp(J['kn' + s], J['an' + s], .8), J => V.lerp(J['kn' + s], J['an' + s], .95), kg => Math.min(8, 5.6 + kg*.5), 'm-mv', {over:'sh' + s});
A3.picuffside = {theta:25, pitch:14, mat:{x0:10, x1:226, w:42}, props:[cuff('R')], frames:[
  {...SD, aR:sdA, lL:sdL, lR:{a:[272, 272], b:[-6, -6], ft:90, fy:96}, hold:.3, dur:1, label:'Seitlage, die Manschette am oberen Bein, das Becken steht senkrecht'},
  {...SD, aR:sdA, lL:sdL, lR:{a:[304, 304], b:[-6, -6], ft:90, fy:96}, hold:.35, dur:1.2, label:'Das lange Bein heben, die Fußspitze zeigt nach vorn, langsam senken'}
]};
const QP = {...QUAD3, hip:[112, 133, 0], aR:{ik:[168, 179, 18], k:[-1, 0, .2]}, aL:{ik:[168, 179, -18], k:[-1, 0, -.2]}};
A3.picuffkick = {theta:25, mat:{x0:18, x1:220, w:32}, props:[cuff('R')], frames:[
  {...QP, h:92, hold:.3, dur:1, label:'Vierfüßlerstand, die Manschette am Knöchel, der Bauch ist fest'},
  {...QP, h:92, lR:{a:[266, 271], b:[0, 0], ft:230}, hold:.4, dur:1.2, label:'Das Bein nach hinten bis auf Hüfthöhe strecken, der Rücken bleibt gerade'}
]};

// the picture starts just above the highest point the figure reaches, from whatever side you look at it
for (const id in A3) if (/^pi(hundred|rollup|circle|rolling|sls|dls|criss|spine|saw|swan|bridge|sidekick|teaser|swim|legpull|ball|band|ring|hug|arcs|serve|cuff)/.test(id)){
  const def = A3[id], ph = (def.pitch || 0)*D2R, cp = Math.cos(ph), sn = Math.sin(ph); let hi = 60;
  for (const f of def.proc ? def.proc.steps.map(def.proc.pose) : prepare(def).frames){ const J = joints3(f, null); for (const k of ['head', 'knR', 'knL', 'toR', 'toL', 'fiR', 'fiL', 'elR', 'elL', 'shR', 'shL']) if (J[k]) hi = Math.min(hi, 188 - 70*sn + (J[k][1] - 188)*cp - Math.hypot(J[k][0] - 120, J[k][2])*sn - (k === 'head' ? 14 : 8)); }
  def.top = Math.max(-42, Math.floor(hi) - 6);
}
