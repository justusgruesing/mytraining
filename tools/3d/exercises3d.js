/* ================= 3D key poses per exercise =================
   World: X forward, Y down, Z the person's right. Ground: ankles at G, floor surface at about y 188.
   Standing hip at [120, 94.6, 0]; shoulders 54 above the hip along the spine, 18 to each side. */
const H0 = [120, 94.6, 0];
const TORSO = LEN.lum + LEN.tho1 + LEN.tho2;
// a point in the torso's frame: up = along the spine from the hip, fwd = toward the chest, lat = to the right
const tor = (hip, t, fwd, up, lat = 0) => {
  const d = torsoDir(t, 0), f = [Math.cos(t*D2R), Math.sin(t*D2R), 0];
  return V.add(V.add(V.add(hip, d, up), f, fwd), [0, 0, 1], lat);
};
// both hands on one bell with straight arms along the sagittal angle a (0 up, 90 forward, 180 down), hands g from the middle;
// given as directions, so the arms stay straight while they swing
const both = (hip, t, a, g = 4.5) => {
  const b = -Math.asin((SHW - g) / (LEN.ua + LEN.fa)) / D2R;
  return {aR:{a:[a, a], b:[b, b]}, aL:{a:[a, a], b:[b, b]}};
};
// one straight arm along angle a with a little sideways spread b
const arm = (a, b = 4) => ({a:[a, a], b:[b, b]});
const bellD = a => sdir(a);
// the bell in the right hand, resting on the back of the forearm in the rack
const RACK_D = V.norm([.1, .75, .65]);
const rackR = (hip, t) => ({ik:tor(hip, t, 16, 50, 6), k:[.1, 1, .3]});
const GOB = (hip, t) => goblet(hip, t);
const stand = (x = 121, z = 16, fy = 12) => ({lR:foot(1, x, z, fy), lL:foot(-1, x, z, fy)});

const A3 = {};

A3.swing = {theta:35, frames:[
  {hip:[96, 106, 0], t:58, h:40, ...both([96, 106, 0], 58, 212, 3.5), ...stand(118, 19, 14),
   bells:[{h:'B', w:24, d:bellD(212)}], hold:.08, dur:.55, label:'Hike: Hüfte nach hinten, Glocke tief zwischen die Oberschenkel'},
  {hip:[118, 94.6, 0], ...both([118, 94.6, 0], 0, 92), ...stand(118, 19, 14),
   bells:[{h:'B', w:24, d:bellD(96)}], hold:.22, dur:.55, label:'Hüfte explosiv strecken, die Glocke schwebt auf Brusthöhe'}
]};

A3.americanswing = {theta:35, frames:[
  {hip:[96, 106, 0], t:58, h:40, ...both([96, 106, 0], 58, 212, 3.5), ...stand(118, 19, 14),
   bells:[{h:'B', w:16, d:bellD(212)}], hold:.06, dur:.45, label:'Hike: Hüfte nach hinten, Glocke tief zwischen die Oberschenkel'},
  {hip:[118, 94.6, 0], ...both([118, 94.6, 0], 0, 95), ...stand(118, 19, 14),
   bells:[{h:'B', w:16, d:bellD(100)}], hold:0, dur:.4, label:'Hüfte explosiv strecken, die Glocke fliegt nach vorn'},
  {hip:[119, 94.6, 0], t:-2, h:-4, ...both([119, 94.6, 0], -2, 9, 6), ...stand(118, 19, 14),
   bells:[{h:'B', w:16, d:bellD(8)}], hold:.2, dur:.45, label:'Über dem Kopf: Arme neben den Ohren, Körper gerade'},
  {hip:[117, 95, 0], ...both([117, 95, 0], 0, 100), ...stand(118, 19, 14),
   bells:[{h:'B', w:16, d:bellD(104)}], hold:0, dur:.4, label:'Im Bogen zurückfallen lassen, erst spät in die Hüfte klappen'}
]};

A3.gorillaswing = {theta:55, note:'Dreh auf „Vorn“: Dann siehst du den breiten Stand mit den Knien über den Zehen und die Glocke, die zwischen den Beinen pendelt.', frames:[
  {hip:[99, 127, 0], t:50, h:38, ...both([99, 127, 0], 50, 196, 3.5), lR:foot(1, 122, 27, 24), lL:foot(-1, 122, 27, 24),
   bells:[{h:'B', w:16, d:bellD(200)}], hold:.05, dur:.55, label:'Glocke dicht über dem Boden zwischen die Beine zurück'},
  {hip:[103, 126, 0], t:52, h:34, ...both([103, 126, 0], 52, 150, 3.5), lR:foot(1, 122, 27, 24), lL:foot(-1, 122, 27, 24),
   bells:[{h:'B', w:16, d:bellD(150)}], hold:.08, dur:.55, label:'Kurzer Hüftimpuls, die Glocke schwingt bis vor die Knie; du bleibst unten'}
]};

A3.deadlift = {theta:35, frames:[
  {hip:[92, 140, 0], t:40, h:30, aR:{ik:[121, 159, 4.5], k:[-1, 0, .3]}, aL:{ik:[121, 159, -4.5], k:[-1, 0, -.3]}, ...stand(121, 18, 12),
   bells:[{h:'B', w:24, d:[0, 1, 0]}], hold:.35, dur:.8, label:'Hüfte nach hinten, Rücken lang, Glocke greifen'},
  {hip:[119, 94.6, 0], aR:{ik:[131, 99, 4.5], k:[-1, 0, .3]}, aL:{ik:[131, 99, -4.5], k:[-1, 0, -.3]}, ...stand(121, 18, 12),
   bells:[{h:'B', w:24, d:[0, 1, 0]}], hold:.35, dur:.8, label:'Boden wegdrücken, Hüfte ganz strecken'}
]};

A3.goblet = {theta:35, note:'Dreh auf „Vorn“: Dann siehst du, wie die Knie über den Zehen nach außen gehen und die Ellbogen unten innen an den Knien landen.', frames:[
  Object.assign({hip:[120, 94.6, 0], ...stand(), bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:.9,
    label:'Aufrecht, Glocke an der Brust'}, GOB([120, 94.6, 0], 0)),
  Object.assign({hip:[96, 144, 0], t:30, bend:6, h:12, ...stand(), bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:.9,
    label:'Tief absitzen, Ellbogen innen an die Knie'}, GOB([96, 144, 0], 33))
]};

A3.thruster = {theta:35, frames:[
  {hip:[120, 94.6, 0], ...stand(), aR:rackR(H0, 0), aL:arm(180, 6), bells:[{h:'R', w:8, d:RACK_D}], hold:.25, dur:.7,
   label:'Glocke im Rack, aufrecht stehen'},
  {hip:[96, 144, 0], t:30, bend:6, h:10, ...stand(), aR:rackR([96, 144, 0], 30), aL:{a:[120, 110], b:[10, 6]}, bells:[{h:'R', w:8, d:RACK_D}], hold:.1, dur:.35,
   label:'Tief absitzen, der Ellbogen bleibt am Körper'},
  {hip:[114, 100, 0], t:8, h:2, ...stand(), aR:{ik:tor([114, 100, 0], 8, 12, 72, 17), k:[.1, 1, .8]}, aL:{a:[160, 150], b:[8, 6]}, bells:[{h:'R', w:8, d:V.norm([-.35, .6, .72])}], hold:0, dur:.3,
   label:'Kraftvoll aufstehen, der Schwung geht direkt ins Drücken'},
  {hip:[120, 94.6, 0], h:-4, ...stand(), aR:{ik:tor(H0, 0, 3, 117, 17), k:[.2, .3, 1]}, aL:arm(180, 6), bells:[{h:'R', w:8, d:V.norm([-.45, .85, .25])}], hold:.35, dur:.5,
   label:'Oben: Arm gestreckt, Körper gerade'},
  {hip:[120, 94.6, 0], ...stand(), aR:{ik:tor(H0, 0, 13, 62, 15), k:[.1, 1, .7]}, aL:arm(180, 6), bells:[{h:'R', w:8, d:V.norm([-.35, .6, .72])}], hold:0, dur:.4,
   label:'Kontrolliert zurück ins Rack'}
]};

// a hand position straight out from the right shoulder along the sagittal angle a, a little short of full reach
const reachR = (hip, t, a, g, L = 59) => { const sc = V.add(hip, torsoDir(t, 0), TORSO), lat = SHW - g, s = Math.sqrt(L*L - lat*lat), dv = sdir(a);
  return {ik:[sc[0] + dv[0]*s, sc[1] + dv[1]*s, g], k:[-dv[1], dv[0], .3]}; };
A3.clean = {theta:35, frames:[
  {hip:[98, 106, 0], t:55, h:40, ...stand(120, 18, 14), aR:reachR([98, 106, 0], 55, 212, 3), aL:{a:[214, 214], b:[8, 8]},
   bells:[{h:'R', w:16, d:bellD(212)}], hold:.05, dur:.3, label:'Hike wie beim Swing'},
  {hip:[118, 95, 0], t:3, ...stand(120, 18, 14), aR:reachR([118, 95, 0], 3, 160, 6, 57), aL:{a:[190, 190], b:[8, 8]},
   bells:[{h:'R', w:16, d:bellD(165)}], hold:0, dur:.22, label:'Hüfte explosiv strecken'},
  {hip:[119, 94.6, 0], t:1, ...stand(120, 18, 14), aR:{ik:tor([119, 94.6, 0], 1, 15, 34, 10), k:[-.5, 1, .5]}, aL:{a:[185, 185], b:[8, 8]},
   bells:[{h:'R', w:16, d:V.norm([.2, 1, .2])}], hold:0, dur:.22, label:'Der Ellbogen bleibt nah am Körper, die Glocke läuft eng nach oben'},
  {hip:[120, 94.6, 0], ...stand(120, 18, 14), aR:rackR(H0, 0), aL:arm(180, 6),
   bells:[{h:'R', w:16, d:RACK_D}], hold:.6, dur:.45, label:'Die Glocke landet weich im Rack'},
  {hip:[118, 95, 0], t:2, ...stand(120, 18, 14), aR:reachR([118, 95, 0], 2, 140, 6, 57), aL:{a:[190, 190], b:[8, 8]},
   bells:[{h:'R', w:16, d:bellD(150)}], hold:0, dur:.35, label:'Aus dem Rack nach vorn fallen lassen und zurück in den Hike'}
]};

A3.lunge = {theta:35, frames:[
  Object.assign({hip:[128, 94.6, 0], lR:foot(1, 130, 11, 8), lL:foot(-1, 127, 11, 8), bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:.5,
    label:'Aufrecht, Glocke an der Brust'}, GOB([128, 94.6, 0], 0)),
  Object.assign({hip:[116, 108, 0], t:3, lR:foot(1, 130, 11, 8), lL:{ik:[86, 166, -11], k:[0, 1, 0], ft:150}, bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:0, dur:.5,
    label:'Großer Schritt nach hinten'}, GOB([116, 108, 0], 3)),
  Object.assign({hip:[98, 133, 0], t:6, lR:foot(1, 130, 11, 8), lL:{ik:[52, 169, -11], k:[0, 1, 0], ft:165}, bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:.5,
    label:'Hinteres Knie knapp über den Boden'}, GOB([98, 133, 0], 6)),
  Object.assign({hip:[116, 108, 0], t:3, lR:foot(1, 130, 11, 8), lL:{ik:[86, 166, -11], k:[0, 1, 0], ft:150}, bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:0, dur:.5,
    label:'Über das vordere Bein hochdrücken'}, GOB([116, 108, 0], 3))
]};

A3.crosslunge = {theta:60, pingpong:true, note:'Die Übung heißt auch Curtsy Lunge oder Crossover-Ausfallschritt. Dreh auf „Vorn“: Dann siehst du, wie das rechte Bein schräg hinter dem Standbein zur anderen Seite kreuzt, während die Hüfte nach vorn zeigt.', frames:[
  Object.assign({hip:[120, 94.6, 0], lR:foot(1, 121, 11, 8), lL:foot(-1, 121, 11, 8), bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:.75,
    label:'Aufrecht, Glocke an der Brust'}, GOB([120, 94.6, 0], 0)),
  Object.assign({hip:[112, 127, -4], t:10, h:6, lL:foot(-1, 124, 12, 8), lR:{ik:[80, 176, -24], k:[-.2, 1, -.35], ft:120, fy:-10},
    bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.4, dur:.75, label:'Ein Bein hinter dem Standbein zur anderen Seite, beide Knie beugen'}, GOB([112, 127, -4], 10))
]};

/* Turkish get-up: right hand holds the bell. Lying on the back the body points to -X (head toward screen left in the side view). */
const TGU_BELL = {h:'R', w:8, d:bellD(195)};
const upR = (hip, t, roll = 0, lean = 0, llean = 0, tw = 0) => {
  // straight up above the right shoulder, whatever the torso does
  const dL = torsoDir(t, lean), dT = torsoDir(t, lean + llean); let Ls = ortho(yaw([0, 0, 1], tw), dT); if (roll) Ls = rotAxis(Ls, dT, -roll*D2R);
  const sh = V.add(V.add(V.add(hip, dL, LEN.lum), dT, LEN.tho1 + LEN.tho2), Ls, SHW);
  return {ik:[sh[0], sh[1] - 66, sh[2]], k:[1, 0, 0]};
};
A3.tgu = {theta:40, pingpong:true, note:'Dreh die Figur: Dann siehst du, dass der freie Arm und das gestreckte Bein schräg zur Seite am Boden liegen, die Stützhand an ihrem Platz bleibt und du dich zu ihr hin aufdrehst.', frames:[
  {hip:[120, 177, 0], t:270, h:272, aR:upR([120, 177, 0], 270), aL:{ik:[100, 183, -62], k:[0, -1, 0]},
   lR:{ik:[150, G, 15], k:[0, -1, .2], ft:FT}, lL:{ik:[196, 182, -46], k:[0, -1, 0], ft:12},
   bells:[TGU_BELL], hold:.45, dur:.8, label:'Rückenlage: Arm senkrecht, Blick zur Glocke'},
  {hip:[120, 177, 0], t:300, roll:28, h:320, hy:8, aR:upR([120, 177, 0], 300, 28), aL:{ik:[94, 184, -56], k:[.2, 1, -.6]},
   lR:{ik:[150, G, 15], k:[0, -1, .2], ft:FT}, lL:{ik:[196, 182, -46], k:[0, -1, 0], ft:12},
   bells:[TGU_BELL], hold:.25, dur:.7, label:'Auf den Ellbogen rollen'},
  {hip:[120, 177, 0], t:325, roll:36, h:340, hy:8, aR:upR([120, 177, 0], 325, 36), aL:{ik:[94, 183, -56], k:[-1, 0, -.4]},
   lR:{ik:[150, G, 15], k:[0, -1, .2], ft:FT}, lL:{ik:[196, 182, -46], k:[0, -1, 0], ft:12},
   bells:[TGU_BELL], hold:.25, dur:.7, label:'Auf die Hand hochdrücken'},
  {hip:[128, 140, 0], t:295, lean:-15, roll:40, proll:10, h:345, hy:8, aR:upR([128, 140, 0], 295, 40, -15), aL:{ik:[94, 183, -56], k:[-1, 0, -.4]},
   lR:{ik:[150, G, 16], k:[.6, -1, .2], ft:FT}, lL:{ik:[194, 182, -44], k:[0, -1, 0], ft:20},
   bells:[TGU_BELL], hold:.3, dur:.55, label:'Hüfte hoch in die Brücke'},
  {hip:[112, 140, 0], t:320, lean:-22, llean:-14, roll:22, h:348, hl:12, aR:upR([112, 140, 0], 320, 22, -22, -14), aL:{ik:[94, 183, -56], k:[-.5, .6, -.5]},
   lR:{ik:[150, G, 16], k:[.7, -1, .2], ft:FT}, lL:{ik:[98, 176, -30], k:[.5, 1, -.3], ft:232},
   bells:[TGU_BELL], hold:0, dur:.55, label:'Das gestreckte Bein unter dem Körper nach hinten durchziehen'},
  {hip:[100, 133, 0], t:355, lean:-38, llean:-32, h:350, hl:30, aR:upR([100, 133, 0], 355, 0, -38, -32), aL:{ik:[94, 183, -56], k:[0, 1, -.3]},
   lR:{ik:[150, G, 16], k:[.7, -1, .2], ft:FT}, lL:{ik:[56, 172, -12], k:[.2, 1, 0], ft:160},
   bells:[TGU_BELL], hold:.3, dur:.8, label:'Bein durchziehen, Knie unter die Hüfte'},
  {hip:[100, 134, 0], t:360, h:360, aR:upR([100, 134, 0], 360), aL:{ik:[100, 196, -21], k:[-1, 0, -.2]},
   lR:{ik:[150, G, 12], k:[1, -.3, .1], ft:FT}, lL:{ik:[60, 172, -10], k:[0, 1, 0], ft:158},
   bells:[TGU_BELL], hold:.3, dur:.8, label:'Oberkörper aufrichten: Halbkniestand'},
  {hip:[148, 94.6, 0], t:360, h:360, aR:upR([148, 94.6, 0], 360), aL:{ik:[148, 157, -21], k:[-1, 0, -.2]},
   lR:foot(1, 150, 12, 8), lL:foot(-1, 146, 12, 8),
   bells:[TGU_BELL], hold:.6, dur:.8, label:'Aufstehen, dann alles langsam rückwärts'}
]};

A3.halo = {theta:35, proc:{period:3.4, pose:haloPose, label:haloLabel, steps:[0, .25, .5, .75]},
  note:'Von der Seite sieht der Halo aus wie ein Auf und Ab. Erst beim Drehen erkennst du, dass die Glocke eng um den Kopf kreist: Die Ellbogen gehen über den Kopf, und hinter dem Kopf zeigen beide nach oben.'};

A3.skater = {theta:65, pingpong:true,
  note:'Von der Seite springt die Figur fast nur auf dich zu und von dir weg. Dreh auf „Vorn“: Dann siehst du den Sprung zur Seite und das Bein, das hinten kreuzt.',
  frames:[
    {hip:[116, 124, 30], t:30, lean:8, h:18,
     lR:{ik:[123, G, 33], k:[.98, 0, .17], ft:FT, fy:10}, lL:{ik:[96, 164, 40], k:[.5, 1, 0], ft:205, fs:.85},
     aL:{ik:[150, 116, 16], k:[0, 1, -.6]}, aR:{a:[215, 205], b:[12, 12]}, hold:.35, dur:.34,
     label:'Auf dem rechten Bein landen, das linke kreuzt hinten'},
    {hip:[120, 98, 0], t:18, h:10,
     lR:{ik:[122, 168, 13], k:[1, .2, .1], ft:150}, lL:{ik:[122, 168, -13], k:[1, .2, -.1], ft:150},
     aR:{a:[120, 140], b:[40, 30]}, aL:{a:[120, 140], b:[40, 30]}, hold:0, dur:.34,
     label:'Kraftvoll zur Seite abspringen'},
    {hip:[116, 124, -30], t:30, lean:-8, h:18,
     lL:{ik:[123, G, -33], k:[.98, 0, -.17], ft:FT, fy:10}, lR:{ik:[96, 164, -40], k:[.5, 1, 0], ft:205, fs:.85},
     aR:{ik:[150, 116, -16], k:[0, 1, .6]}, aL:{a:[215, 205], b:[12, 12]}, hold:.35, dur:.34,
     label:'Auf dem linken Bein landen und kurz halten'}
  ]};

/* ---------------- exercises 11 to 20 ---------------- */
const GM = 178.5;   // ankle height for feet standing on the mat
// kneeling on the mat: thigh angle a (180 = straight down), shin back along the mat, top of the foot down
const kneel = a => ({lR:{a:[a, 278], b:[0, 0], ft:228, fs:.6}, lL:{a:[a, 278], b:[0, 0], ft:228, fs:.6}});
// lying on the back on the mat, knees bent and feet flat
const LIE3 = {hip:[140, 173, 0], t:270, h:272, lR:{ik:[178, GM, 14], k:[0, -1, .2], ft:FT}, lL:{ik:[178, GM, -14], k:[0, -1, -.2], ft:FT}};
const PRESS_D = V.norm([-.35, .6, .72]);

A3.sldl = {theta:30, frames:[
  {hip:[118, 94.6, -4], lL:foot(-1, 120, 10, 6), lR:{ik:[116, G - 3, 10], k:[1, 0, .1], ft:FT}, aR:{a:[180, 180], b:[2, 2]}, aL:{a:[180, 180], b:[4, 4]},
   bells:[{h:'R', w:16, d:[0, 1, 0]}], hold:.35, dur:.9, label:'Auf einem Bein stehen, Knie weich'},
  {hip:[114, 97, -4], t:84, h:72, lL:foot(-1, 120, 10, 6), lR:{a:[262, 262], b:[0, 0], ft:172}, aR:{a:[178, 178], b:[-2, -2]}, aL:{a:[176, 176], b:[4, 4]},
   bells:[{h:'R', w:16, d:[0, 1, 0]}], hold:.4, dur:.9, label:'Hüfte nach hinten, freies Bein in Verlängerung des Rückens'}
]};

A3.goodmorning = {theta:35, frames:[
  Object.assign({hip:[119, 95, 0], ...stand(121, 14, 10), bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:1.1,
    label:'Aufrecht, die Glocke vor der Brust, Knie leicht gebeugt'}, GOB([119, 95, 0], 0)),
  Object.assign({hip:[99, 99, 0], t:80, h:72, ...stand(121, 14, 10), bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.4, dur:1.1,
    label:'Hüfte weit nach hinten, Oberkörper mit langem Rücken fast waagerecht'}, GOB([99, 99, 0], 80))
]};

A3.reversenordic = {theta:35, mat:{x0:30, x1:200, w:30}, frames:[
  {hip:[120, 133, 0], ...kneel(180), aR:{a:[90, 90], b:[0, 0]}, aL:{a:[92, 92], b:[0, 0]}, bells:[], hold:.4, dur:2.2,
   label:'Aufrecht knien, gerade Linie von den Knien bis zum Kopf'},
  {hip:[94.8, 141, 0], t:-35, h:-35, ...kneel(145), aR:{a:[55, 55], b:[0, 0]}, aL:{a:[57, 57], b:[0, 0]}, bells:[], hold:.5, dur:1.2,
   label:'Langsam als Ganzes nach hinten neigen, die Hüfte bleibt gestreckt'}
]};

// the heels are held under a padded bar on two posts, the way a sofa edge or a partner would hold them
const HEEL_BAR = [{a:[40, 162.5, -22], b:[40, 162.5, 22], r:6.5, dz:4, cls:'pad3'}, {a:[40, 165, 24], b:[40, 182.5, 24], r:2.8}, {a:[40, 165, -24], b:[40, 182.5, -24], r:2.8}, {a:[26, 182.5, -24], b:[54, 182.5, -24], r:2.2}, {a:[26, 182.5, 24], b:[54, 182.5, 24], r:2.2}];
A3.nordic = {theta:35, mat:{x0:20, x1:215, w:30}, props:HEEL_BAR,
  note:'Die Fersen stecken unter einer festen Kante, damit du nicht nach vorn kippst. Zu Hause klemmst du sie zum Beispiel unter ein schweres Sofa, oder jemand kniet sich auf deine Waden und hält sie fest.', frames:[
  {hip:[80, 133, 0], ...kneel(180), aR:{ik:tor([80, 133, 0], 0, 16, 40, 6), k:[0, 1, .4]}, aL:{ik:tor([80, 133, 0], 0, 16, 42, -6), k:[0, 1, -.4]}, bells:[], hold:.35, dur:1.8,
   label:'Aufrecht knien, die Fersen sind fest verankert'},
  {hip:[108.3, 143.3, 0], t:40, h:44, ...kneel(220), aR:{a:[128, 82], b:[10, 10]}, aL:{a:[130, 84], b:[10, 10]}, bells:[], hold:0, dur:1.2,
   label:'Langsam nach vorn sinken, die hinteren Oberschenkel bremsen'},
  {hip:[122.7, 166.4, 0], t:76, h:80, ...kneel(256), aR:{ik:[178, 179, 20], k:[-.5, -.6, .7]}, aL:{ik:[178, 179, -20], k:[-.5, -.6, -.7]}, bells:[], hold:.35, dur:1,
   label:'Mit den Händen abfangen wie bei einem Liegestütz'},
  {hip:[108.3, 143.3, 0], t:40, h:44, ...kneel(220), aR:{a:[150, 92], b:[10, 10]}, aL:{a:[152, 94], b:[10, 10]}, bells:[], hold:0, dur:1.1,
   label:'Leicht abdrücken und mit den hinteren Oberschenkeln hochziehen'}
]};

A3.floorpress = {theta:30, mat:true, frames:[
  {...LIE3, aR:{ik:[108, 150, 40], k:[.4, 1, .8]}, aL:{ik:[130, 180, -48], k:[0, 1, 0]}, bells:[{h:'R', w:16, d:V.norm([.35, .55, .6])}], hold:.35, dur:.8,
   label:'Oberarm am Boden, Unterarm senkrecht'},
  {...LIE3, aR:{ik:[86.5, 114, 18.5], k:[.4, 1, .8]}, aL:{ik:[130, 180, -48], k:[0, 1, 0]}, bells:[{h:'R', w:16, d:V.norm([.35, .55, .6])}], hold:.35, dur:.8,
   label:'Senkrecht nach oben drücken'}
]};

A3.pullover = {theta:30, mat:true, frames:[
  {...LIE3, ...both(LIE3.hip, 270, 358, 4.5), bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.3, dur:1, label:'Glocke an den Hörnern über der Brust'},
  {...LIE3, ...both(LIE3.hip, 270, 287, 4.5), bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.3, dur:1, label:'Im Bogen hinter den Kopf, knapp über den Boden'}
]};

A3.pushup = {theta:30, mat:{x0:14, x1:200, w:34}, frames:[
  {hip:[112.3, 142.5, 0], t:70, h:75, lR:{a:[254, 254], b:[0, 0], ft:165}, lL:{a:[254, 254], b:[0, 0], ft:165},
   aR:{ik:[158, 179, 26], k:[-.5, -.6, .7]}, aL:{ik:[158, 179, -26], k:[-.5, -.6, -.7]}, bells:[], hold:.3, dur:.8,
   label:'Oben: Körper eine Linie von Kopf bis Fersen'},
  {hip:[117.45, 166, 0], t:88, h:90, lR:{a:[270, 270], b:[0, 0], ft:165}, lL:{a:[270, 270], b:[0, 0], ft:165},
   aR:{ik:[158, 179, 26], k:[-.5, -.6, .7]}, aL:{ik:[158, 179, -26], k:[-.5, -.6, -.7]}, bells:[], hold:.25, dur:.8,
   label:'Unten: Brust knapp über dem Boden, Ellbogen schräg nach hinten'}
]};

A3.press = {theta:35, pingpong:true, frames:[
  {hip:[120, 94.6, 0], ...stand(), aR:rackR(H0, 0), aL:arm(180, 6), bells:[{h:'R', w:8, d:RACK_D}], hold:.45, dur:.55,
   label:'Rack: Unterarm senkrecht, Ellbogen an den Rippen'},
  {hip:[120, 94.6, 0], h:-7, ...stand(), aR:{ik:tor(H0, 0, 12, 72, 17), k:[.1, 1, .8]}, aL:arm(180, 6), bells:[{h:'R', w:8, d:PRESS_D}], hold:0, dur:.5,
   label:'Kopf kurz zurück, die Glocke steigt senkrecht'},
  {hip:[120, 94.6, 0], ...stand(), aR:{ik:tor(H0, 0, 3, 117, 16), k:[.2, .3, 1]}, aL:arm(180, 6), bells:[{h:'R', w:8, d:V.norm([-.45, .85, .25])}], hold:.5, dur:.5,
   label:'Oben: Arm gestreckt, Bizeps am Ohr'}
]};

A3.uprightrow = {theta:50, frames:[
  {hip:[120, 94.6, 0], ...stand(121, 14, 10), aR:{ik:[131, 99, 4.5], k:[-1, 0, .3]}, aL:{ik:[131, 99, -4.5], k:[-1, 0, -.3]},
   bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.3, dur:.8, label:'Arme hängen, Glocke vor den Oberschenkeln'},
  {hip:[120, 94.6, 0], ...stand(121, 14, 10), aR:{ik:[137, 55, 4.5], k:[-.1, -.5, 1]}, aL:{ik:[137, 55, -4.5], k:[-.1, -.5, -1]},
   bells:[{h:'B', w:16, d:[0, 1, 0]}], hold:.35, dur:.9, label:'Ellbogen nach außen und oben, Hände auf Brusthöhe'}
]};

A3.latraise = {theta:60, band:[[[123, 186, 9], 'haR'], [[123, 186, -9], 'haL']], frames:[
  {hip:[120, 94.6, 0], ...stand(121, 10, 8), aR:{a:[180, 180], b:[8, 10]}, aL:{a:[180, 180], b:[8, 10]}, bells:[], hold:.3, dur:.8,
   label:'Auf dem Band stehen, Arme hängen locker'},
  {hip:[120, 94.6, 0], ...stand(121, 10, 8), aR:{a:[165, 165], b:[86, 96]}, aL:{a:[165, 165], b:[86, 96]}, bells:[], hold:.35, dur:.9,
   label:'Seitlich bis Schulterhöhe heben, Arme leicht gebeugt'}
]};

/* ---------------- exercises 21 to 30 ---------------- */
A3.row = {theta:30, frames:[
  {hip:[133, 106, 0], t:70, h:72, lL:foot(-1, 150, 12, 8), lR:foot(1, 88, 14, 10), aL:{ik:[156, 137, -12], k:[1, 0, -.3]}, aR:{a:[180, 180], b:[0, 0]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}], hold:.3, dur:.7, label:'Die Glocke hängt unter der Schulter'},
  {hip:[133, 106, 0], t:70, h:72, lL:foot(-1, 150, 12, 8), lR:foot(1, 88, 14, 10), aL:{ik:[156, 137, -12], k:[1, 0, -.3]}, aR:{a:[272, 182], b:[4, 0]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}], hold:.45, dur:.8, label:'Ellbogen Richtung Hüfte ziehen'}
]};

A3.gorillarow = {theta:50, note:'Dreh auf „Vorn“: Dann siehst du den breiten Stand und die beiden Glocken, die nebeneinander zwischen den Füßen stehen.', frames:[
  {hip:[108, 126, 0], t:65, h:62, lR:foot(1, 122, 27, 22), lL:foot(-1, 122, 27, 22), aR:{ik:[138, 158.5, 12], k:[-1, 0, .3]}, aL:{ik:[139, 161, -12], k:[-1, 0, -.3]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}, {h:'L', w:16, d:[0, 1, 0]}], hold:.3, dur:.6, label:'Vorgebeugt, beide Hände an den Glocken am Boden'},
  {hip:[108, 126, 0], t:65, h:62, lR:foot(1, 122, 27, 22), lL:foot(-1, 122, 27, 22), aR:{a:[275, 180], b:[2, -4]}, aL:{ik:[139, 161, -12], k:[-1, 0, -.3]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}, {h:'L', w:16, d:[0, 1, 0]}], hold:.45, dur:.7, label:'Ellbogen eng zur Hüfte ziehen, die andere Hand drückt ihre Glocke in den Boden'}
]};

A3.pullapart = {theta:55, pingpong:true, band:[['haR', 'haL']], frames:[
  {hip:[120, 94.6, 0], ...stand(121, 12, 8), aR:{a:[90, 90], b:[0, 0]}, aL:{a:[90, 90], b:[0, 0]}, bells:[], hold:.25, dur:.45,
   label:'Arme gestreckt vor der Brust, Band schulterbreit'},
  {hip:[120, 94.6, 0], ...stand(121, 12, 8), aR:{a:[90, 90], b:[45, 45]}, aL:{a:[90, 90], b:[45, 45]}, bells:[], hold:0, dur:.5,
   label:'Band auseinanderziehen'},
  {hip:[120, 94.6, 0], ...stand(121, 12, 8), aR:{a:[90, 90], b:[80, 80]}, aL:{a:[90, 90], b:[80, 80]}, bells:[], hold:.45, dur:.5,
   label:'Band an der Brust, Schulterblätter zusammen'}
]};

const DOOR_ANCHOR = [228, 34, 0];
A3.facepull = {theta:25, band:[[DOOR_ANCHOR, 'haR'], [DOOR_ANCHOR, 'haL']],
  props:[{a:[234, -40, -12], b:[234, 188, -12], r:2.2, fade:true, cls:'door3'}, {a:[230, 34, -3], b:[230, 34, 3], r:3.5, fade:true}], frames:[
  {hip:[116, 94.6, 0], t:-3, ...stand(118, 13, 8), aR:{ik:[174, 34, 4], k:[0, 1, .3]}, aL:{ik:[174, 34, -4], k:[0, 1, -.3]}, bells:[], hold:.3, dur:.7,
   label:'Arme gestreckt, Band auf Kopfhöhe befestigt'},
  {hip:[115, 94.6, 0], t:-5, ...stand(118, 13, 8), aR:{ik:[140, 25, 16], k:[-.3, .1, 1]}, aL:{ik:[140, 25, -16], k:[-.3, .1, -1]}, bells:[], hold:.45, dur:.8,
   label:'Zum Gesicht ziehen, Ellbogen hoch und nach außen'}
]};

const PRONE3 = {hip:[98, 172, 0], lR:{a:[270, 270], b:[0, 0], ft:185, fs:.5}, lL:{a:[270, 270], b:[0, 0], ft:185, fs:.5}};
A3.pronepulldown = {theta:30, mat:{x0:8, x1:226, w:32}, pingpong:true, band:[['haR', 'haL']],
  note:'Das Band spannst du quer zwischen den Händen. Dreh auf „Vorn“: Dann siehst du, wie die Ellbogen nach außen und hinten gehen und das Band gespannt bleibt.', frames:[
  {...PRONE3, t:84, h:94, aR:{a:[82, 82], b:[0, 0]}, aL:{a:[82, 82], b:[0, 0]}, bells:[], hold:.3, dur:.6,
   label:'Arme lang nach vorn, Band auf Spannung, Brust leicht vom Boden'},
  {...PRONE3, t:79, h:89, aR:{a:[82, 84], b:[70, 4]}, aL:{a:[82, 84], b:[70, 4]}, bells:[], hold:0, dur:.6,
   label:'Ellbogen nach außen und hinten führen, das Band bleibt gespannt'},
  {...PRONE3, t:74, h:84, aR:{a:[275, 82], b:[42, 34]}, aL:{a:[275, 82], b:[42, 34]}, bells:[], hold:.8, dur:.8,
   label:'Ellbogen zu den Rippen ziehen, Schulterblätter zusammen, 2 s halten'}
]};

const TOP_ANCHOR = [126, -36, 0];
A3.bandpulldown = {theta:50, mat:{x0:60, x1:200, w:32}, pingpong:true, band:[[TOP_ANCHOR, 'haR'], [TOP_ANCHOR, 'haL']],
  props:[{a:[126, -38, -7], b:[126, -38, 7], r:3.2}],
  note:'Das Band läuft von der Verankerung über dir, zum Beispiel oben an der Tür, zu den Händen. Dreh die Figur, um das kniende Bein und den Zug nach unten zu sehen.', frames:[
  {hip:[120, 134, 0], lR:{ik:[164, GM, 12], k:[1, 0, .1], ft:FT}, lL:{a:[180, 278], b:[0, 0], ft:228, fs:.6},
   aR:{a:[0, 0], b:[12, 12]}, aL:{a:[0, 0], b:[12, 12]}, bells:[], hold:.3, dur:.8, label:'Halb kniend unter der Verankerung, Arme lang nach oben'},
  {hip:[120, 134, 0], h:-6, lR:{ik:[164, GM, 12], k:[1, 0, .1], ft:FT}, lL:{a:[180, 278], b:[0, 0], ft:228, fs:.6},
   aR:{a:[176, 12], b:[34, -4]}, aL:{a:[176, 12], b:[34, -4]}, bells:[], hold:.45, dur:.9, label:'Ellbogen nach unten zu den Rippen ziehen, Brust raus'}
]};

A3.curl = {theta:30, frames:[
  {hip:[120, 94.6, 0], ...stand(121, 13, 8), aR:{ik:[126, 99, 4.5], k:[-.2, 1, .4]}, aL:{ik:[126, 99, -4.5], k:[-.2, 1, -.4]},
   bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.25, dur:.75, label:'Arme gestreckt, Ellbogen an den Rippen'},
  {hip:[120, 94.6, 0], ...stand(121, 13, 8), aR:{ik:[139, 48, 4.5], k:[-.2, 1, .4]}, aL:{ik:[139, 48, -4.5], k:[-.2, 1, -.4]},
   bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.35, dur:.9, label:'Bis vor die Brust beugen'}
]};

A3.triceps = {theta:30, frames:[
  {hip:[120, 94.6, 0], ...stand(121, 13, 8), aR:{ik:[124, -21, 7], k:[.3, -.2, 1]}, aL:{ik:[124, -21, -7], k:[.3, -.2, -1]},
   bells:[{h:'B', w:8, d:V.norm([-.45, .9, 0])}], hold:.3, dur:.9, label:'Arme gestreckt über dem Kopf'},
  {hip:[120, 94.6, 0], ...stand(121, 13, 8), aR:{ik:[104, 22, 7], k:[.3, -1, .5]}, aL:{ik:[104, 22, -7], k:[.3, -1, -.5]},
   bells:[{h:'B', w:8, d:V.norm([-.3, .95, 0])}], hold:.3, dur:.8, label:'Glocke hinter den Kopf absenken'}
]};

A3.windmill = {theta:70, note:'Dreh auf „Vorn“ und „Schräg“: Die Füße zeigen schräg von der Glocke weg, die Hüfte schiebt zur Glockenseite, und der Oberkörper klappt in Richtung der Füße ab, während der Glockenarm senkrecht bleibt.', frames:[
  {hip:[120, 95, 5], ptw:-25, h:-14, hl:0, lR:foot(1, 118, 24, -40), lL:foot(-1, 124, 22, 45),
   aR:upR([120, 95, 5], 0), aL:{a:[180, 180], b:[6, 6]}, bells:[{h:'R', w:8, d:bellD(195)}], hold:.5, dur:1.1, label:'Glocke über Kopf, Blick zur Glocke'},
  {hip:[116, 99, 10], t:40, lean:-50, roll:-30, tw:30, ptw:-35, h:10, hl:10, hy:40, lR:foot(1, 118, 24, -40), lL:foot(-1, 124, 22, 45),
   aR:upR([116, 99, 10], 40, -30, -50, 0, 30), aL:{a:[180, 180], b:[0, 0]}, bells:[{h:'R', w:8, d:bellD(195)}], hold:.5, dur:1.1, label:'Hüfte zur Glockenseite, Oberkörper seitlich abklappen'}
]};

// suitcase carry: a walking cycle with the bell in the right hand, legs as angles of thigh and shin
const walkLeg = (a, ft) => ({a, b:[0, 0], ft});
A3.carry = {theta:30, walk:true, steps:false, frames:[
  {hip:[120, 95.5, 0], t:2, lR:walkLeg([160, 185], 97), lL:walkLeg([198, 215], 125), aR:{a:[180, 180], b:[5, 5]}, aL:{a:[165, 150], b:[6, 6]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}], hold:0, dur:.38, label:'Aufrecht gehen, Schultern waagerecht'},
  {hip:[120, 93.8, 0], t:2, lR:walkLeg([178, 180], FT), lL:walkLeg([172, 205], 120), aR:{a:[180, 180], b:[5, 5]}, aL:{a:[180, 178], b:[6, 6]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}], hold:0, dur:.38, label:'Aufrecht gehen, Schultern waagerecht'},
  {hip:[120, 95.5, 0], t:2, lR:walkLeg([198, 215], 125), lL:walkLeg([160, 185], 97), aR:{a:[180, 180], b:[5, 5]}, aL:{a:[195, 195], b:[6, 6]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}], hold:0, dur:.38, label:'Aufrecht gehen, Schultern waagerecht'},
  {hip:[120, 93.8, 0], t:2, lR:walkLeg([172, 205], 120), lL:walkLeg([178, 180], FT), aR:{a:[180, 180], b:[5, 5]}, aL:{a:[180, 178], b:[6, 6]},
   bells:[{h:'R', w:24, d:[0, 1, 0]}], hold:0, dur:.38, label:'Aufrecht gehen, Schultern waagerecht'}
]};
