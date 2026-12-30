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
// where the right shoulder is for a given torso (same arguments as upR)
const shoulderR = (hip, t, roll = 0, lean = 0, llean = 0, tw = 0, bend = 0) => {
  const dL = torsoDir(t - bend*.5, lean), dT = torsoDir(t + bend*.5, lean + llean); let Ls = ortho(yaw([0, 0, 1], tw), dT); if (roll) Ls = rotAxis(Ls, dT, -roll*D2R);
  return V.add(V.add(V.add(hip, dL, LEN.lum), dT, LEN.tho1 + LEN.tho2), Ls, SHW);
};
const upR = (hip, t, roll = 0, lean = 0, llean = 0, tw = 0, bend = 0) => {
  // straight up above the right shoulder, whatever the torso does
  const dL = torsoDir(t - bend*.5, lean), dT = torsoDir(t + bend*.5, lean + llean); let Ls = ortho(yaw([0, 0, 1], tw), dT); if (roll) Ls = rotAxis(Ls, dT, -roll*D2R);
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

// gorilla row: very wide stance, knees out over the toes, torso low; the bells stand side by side under the shoulders,
// in front of the knees, so they rise straight up past the legs before the elbow pulls back beside the ribs
const GR = {hip:[108, 126, 0], t:62, h:58, lR:foot(1, 122, 34, 24), lL:foot(-1, 122, 34, 24), aL:{ik:[157, 161, -11], k:[-1, 0, -.3]},
  bells:[{h:'R', w:24, d:[0, 1, 0]}, {h:'L', w:16, d:[0, 1, 0]}]};
A3.gorillarow = {theta:50, pingpong:true, note:'Dreh auf „Vorn“: Dann siehst du den breiten Stand und die beiden Glocken, die nebeneinander unter den Schultern stehen und an den Knien vorbei nach oben gezogen werden.', frames:[
  {...GR, aR:{ik:[156, 158.5, 11], k:[-1, 0, .3]}, hold:.3, dur:.35, label:'Vorgebeugt, beide Hände an den Glocken am Boden'},
  {...GR, aR:{ik:[157, 124, 14], k:[-1, .2, .4]}, hold:0, dur:.35, label:'Die Glocke dicht am Körper senkrecht anheben'},
  {...GR, aR:{ik:[148, 105, 32], k:[-1, .5, .6]}, hold:.45, dur:.5, label:'Ellbogen eng zur Hüfte ziehen, die andere Hand drückt ihre Glocke in den Boden'}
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
A3.pronepulldown = {theta:30, mat:{x0:8, x1:226, w:44}, pingpong:true, band:[['haR', 'haL']],
  note:'Das Band spannst du quer zwischen den Händen und ziehst es Richtung Brust: Es läuft unter dem Kinn durch, der Kopf ist leicht angehoben. Dreh auf „Vorn“, um zu sehen, wie die Ellbogen nach außen und hinten gehen.', frames:[
  {...PRONE3, t:84, h:92, aR:{ik:[204, 160, 22], k:[0, -.3, 1]}, aL:{ik:[204, 160, -22], k:[0, -.3, -1]}, bells:[], hold:.3, dur:.6,
   label:'Arme lang nach vorn, Band auf Spannung, Brust leicht vom Boden'},
  {...PRONE3, t:79, h:80, aR:{ik:[184, 171, 42], k:[-.3, -.3, 1]}, aL:{ik:[184, 171, -42], k:[-.3, -.3, -1]}, bells:[], hold:0, dur:.6,
   label:'Ellbogen nach außen und hinten führen, das Band bleibt gespannt'},
  {...PRONE3, t:74, h:72, aR:{ik:[160, 175, 34], k:[-.6, -.3, 1]}, aL:{ik:[160, 175, -34], k:[-.6, -.3, -1]}, bells:[], hold:.8, dur:.8,
   label:'Band Richtung Brust ziehen, Ellbogen zu den Rippen, Schulterblätter zusammen, 2 s halten'}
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

/* ---------------- exercises 33 to 42 ---------------- */
// both hands on one bell around a centre point, g to each side
const hands = (c, g = 4.5, k = [0, 1, .3]) => ({aR:{ik:[c[0], c[1], c[2] + g], k:[k[0], k[1], k[2]]}, aL:{ik:[c[0], c[1], c[2] - g], k:[k[0], k[1], -k[2]]}});
// half kneeling on the mat: right foot in front, left knee down
const HALFK = {lR:{ik:[164, GM, 12], k:[1, 0, .1], ft:FT}, lL:{a:[180, 278], b:[0, 0], ft:228, fs:.6}};

A3.woodchop = {theta:55, mat:{x0:40, x1:200, w:34}, pingpong:true,
  note:'Dreh auf „Vorn“: Dann siehst du die Diagonale von der Hüfte des knienden Beins bis über die andere Schulter, während die Hüfte nach vorn zeigt. Die Übung heißt auch Half-Kneeling Chop.', frames:[
  {hip:[120, 134, 0], t:8, tw:-35, h:12, hy:-30, ...HALFK, ...hands([128, 124, -26], 4.5, [-.3, 1, .4]),
   bells:[{h:'B', w:8, d:V.norm([0, 1, -.25])}], hold:.3, dur:.5, label:'Halb kniend, die Glocke mit gestreckten Armen neben der Hüfte des hinteren Beins'},
  {hip:[120, 134, 0], tw:0, ...HALFK, ...hands([168, 84, 0], 4.5, [0, 1, .4]),
   bells:[{h:'B', w:8, d:V.norm([.6, .8, 0])}], hold:0, dur:.5, label:'Mit langen Armen diagonal vor der Brust vorbei'},
  {hip:[120, 134, 0], t:-10, tw:30, h:-18, hy:25, ...HALFK, ...hands([125, 36, 14], 4.5, [.3, .4, .8]),
   bells:[{h:'B', w:8, d:V.norm([.15, -.85, .5])}], hold:.35, dur:.5, label:'Bis über die andere Schulter, der Oberkörper dreht mit'}
]};

A3.situp = {theta:30, mat:true, frames:[
  {...LIE3, h:282, aR:{a:[62, 62], b:[2, 2]}, aL:{a:[62, 62], b:[2, 2]}, bells:[], hold:.3, dur:.9, label:'Rückenlage, Arme Richtung Knie'},
  {...LIE3, t:357, bend:26, h:380, aR:{a:[98, 98], b:[2, 2]}, aL:{a:[98, 98], b:[2, 2]}, bells:[], hold:.35, dur:.9, label:'Wirbel für Wirbel hochrollen, oben kurz halten'}
]};

const TWIST_SEAT = {hip:[110, 173, 0], t:-40, lR:{ik:[170, GM - 2, 12], k:[0, -1, .2], ft:70}, lL:{ik:[170, GM - 2, -12], k:[0, -1, -.2], ft:70}};
A3.russiantwist = {theta:50, pitch:30, mat:{x0:40, x1:215, w:50}, pingpong:true,
  note:'Diese Figur ist leicht von oben gezeigt. Dreh sie, um zu sehen, wie Oberkörper und Glocke zur Seite drehen, während die Knie ruhig bleiben.', frames:[
  {...TWIST_SEAT, tw:55, lean:6, h:-30, hy:35, aR:{ik:[112, 159, 28], k:[-.3, .5, 1]}, aL:{ik:[112, 159, 19], k:[.3, .5, -1]},
   bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.25, dur:.7, label:'Zur einen Seite drehen, die Glocke fast am Boden'},
  {...TWIST_SEAT, h:-30, ...hands(V.add(V.add(V.add([110, 173, 0], torsoDir(-40, 0), 42), [Math.cos(-40*D2R), Math.sin(-40*D2R), 0], 24), [0, 0, 0], 0), 4.5, [0, 1, .5]),
   bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.05, dur:.7, label:'Durch die Mitte, der Rücken bleibt lang'},
  {...TWIST_SEAT, tw:-55, lean:-6, h:-30, hy:-35, aR:{ik:[112, 159, -19], k:[.3, .5, 1]}, aL:{ik:[112, 159, -28], k:[-.3, .5, -1]},
   bells:[{h:'B', w:8, d:[0, 1, 0]}], hold:.25, dur:.7, label:'Zur anderen Seite drehen'}
]};

const DB3 = {hip:[140, 173, 0], t:270, h:276, aR:{a:[0, 0], b:[0, 0]}, aL:{a:[0, 0], b:[0, 0]},
  lR:{a:[0, 90], b:[0, 0], ft:20}, lL:{a:[0, 90], b:[0, 0], ft:20}, bells:[]};
A3.deadbug = {theta:30, mat:true, frames:[
  {...DB3, hold:.3, dur:.9, label:'Arme senkrecht, Knie über der Hüfte'},
  {...DB3, aL:{a:[274, 274], b:[0, 0]}, lR:{a:[84, 84], b:[0, 0], ft:30}, hold:.35, dur:.9, label:'Gegenüberliegenden Arm und Bein strecken'},
  {...DB3, hold:.3, dur:.9, label:'Zurück zur Mitte'},
  {...DB3, aR:{a:[274, 274], b:[0, 0]}, lL:{a:[84, 84], b:[0, 0], ft:30}, hold:.35, dur:.9, label:'Andere Seite'}
]};

const DBW = {...DB3, ...both(DB3.hip, 270, 0, 4.5), bells:[{h:'B', w:8, d:[0, 1, 0]}]};
A3.deadbug.loaded = [
  {...DBW, hold:.3, dur:.9, label:'Die Glocke mit beiden Händen über der Brust, Knie über der Hüfte'},
  {...DBW, lR:{a:[84, 84], b:[0, 0], ft:30}, hold:.35, dur:.9, label:'Ein Bein strecken, die Arme bleiben stehen'},
  {...DBW, hold:.3, dur:.9, label:'Zurück zur Mitte'},
  {...DBW, lL:{a:[84, 84], b:[0, 0], ft:30}, hold:.35, dur:.9, label:'Andere Seite'}
];

// side plank on the left forearm: the body is turned on its left side, the chest faces you in the side view.
// The hip heights are chosen so the left shoulder stays at (175, 148.5) right above the elbow, which rests on the mat;
// the forearm lies on the mat pointing forward, the feet are stacked.
const SIDE = (hip, t) => ({hip, t, roll:-90, proll:-90, h:t, hl:0,
  aL:{ik:[175, 180, 27], k:[0, 1, -.6]}, aR:{a:[0, 0], b:[0, 0]},
  lL:{ik:[40, 178, 0], k:[0, 0, 1], ft:90, fy:-90}, lR:{ik:[36, 168, 0], k:[0, 0, 1], ft:90, fy:90}, bells:[]});
A3.sideplank = {theta:20, mat:{x0:20, x1:215, w:34},
  note:'Dreh die Figur: Von hinten siehst du, dass Schulter, Hüfte und Füße in einer Linie liegen, wenn die Hüfte oben ist. Der Ellbogen bleibt die ganze Zeit unter der Schulter.', frames:[
  Object.assign(SIDE([119.2, 159.9, 0], 60), {hold:.35, dur:.8, label:'Unterarm unter der Schulter, Hüfte unten'}),
  Object.assign(SIDE([118.2, 152, 0], 68), {hold:.45, dur:.8, label:'Hüfte hoch, bis der Körper eine Linie bildet'})
]};

A3.sideplank.loaded = A3.sideplank.frames.map((f, i) => ({...f, bells:[{h:'R', w:8, d:[0, .75, -.65]}],
  label:i ? 'Hüfte hoch, die Glocke bleibt senkrecht über der Schulter' : 'Unterarm unter der Schulter, die Glocke am gestreckten oberen Arm'}));

// on all fours: knees under the hip, hands under the shoulders
const QUAD3 = {hip:[92, 133, 0], t:81, h:100, ...kneel(180), aR:{ik:[148, 179, 18], k:[-1, 0, .2]}, aL:{ik:[148, 179, -18], k:[-1, 0, -.2]}, bells:[]};
A3.catcow = {theta:30, mat:{x0:20, x1:200, w:32}, frames:[
  {...QUAD3, hold:.35, dur:1.1, label:'Vierfüßlerstand: Hände unter den Schultern, Knie unter der Hüfte'},
  {...QUAD3, hip:[92, 132, 0], t:80, bend:-24, h:60, hold:.5, dur:1.3, label:'Kuh: einatmen, der Bauch sinkt, die Brust geht nach vorn'},
  {...QUAD3, hip:[92, 131, 0], t:82, bend:26, h:152, hold:.5, dur:1.1, label:'Katze: ausatmen, Rücken rund, Kinn zur Brust'}
]};

A3.threadneedle = {theta:55, mat:{x0:20, x1:200, w:40}, pingpong:true,
  note:'Dreh auf „Vorn“: Dann siehst du, wie der Arm erst zur Decke aufdreht und dann unter dem Körper zur anderen Seite durchfädelt.', frames:[
  {...QUAD3, t:80, roll:-80, h:70, hl:-30, aR:{...upR([92, 133, 0], 80, -80), k:[-1, 0, .2]}, hold:.45, dur:.9, label:'Arm zur Decke aufdrehen, der Blick folgt der Hand'},
  {...QUAD3, t:80, roll:-40, h:85, hl:-15, aR:{ik:V.add(shoulderR([92, 133, 0], 80, -40), [2, -8, 56]), k:[-1, 0, .2]}, hold:0, dur:.9, label:'Den Arm seitlich öffnen und schließen'},
  {...QUAD3, aR:{ik:[146, 172, 16], k:[-1, 0, .2]}, hold:0, dur:.9, label:'Die Hand kommt unter die Schulter zurück'},
  {...QUAD3, hip:[92, 134, 0], t:88, roll:32, h:128, hl:20, aR:{ik:[132, 178, -40], k:[-1, 0, .2]}, hold:.5, dur:1.1,
   label:'Arm unter dem Körper durchfädeln, die Schulter sinkt zur Matte'}
]};

// deep lunge: front shin upright, lower back at about 25 degrees, the upper back rounded down toward the floor
const WGS_HIP = [98, 144, 0], WGS_T = 55, WGS_B = 60;
const WGS3 = {hip:WGS_HIP, t:WGS_T, bend:WGS_B, h:85, lR:{ik:[146, GM, 16], k:[1, 0, .2], ft:FT}, lL:{ik:[24, 171, -10], k:[0, 1, 0], ft:150},
  aR:{ik:[142, 179, 3], k:[-1, 0, .2]}, aL:{ik:[138, 179, -14], k:[-1, 0, -.2]}, bells:[]};
const wgsArm = (roll, off) => ({ik:V.add(shoulderR(WGS_HIP, WGS_T, roll, 0, 0, 0, WGS_B), off), k:[-1, 0, .2]});
A3.wgs = {theta:45, mat:{x0:10, x1:215, w:34},
  note:'Dreh auf „Vorn“: Beim Aufdrehen öffnet sich der Oberkörper zur Seite des vorderen Beins, die andere Hand bleibt am Boden.', frames:[
  {...WGS3, hold:.4, dur:.9, label:'Großer Ausfallschritt, beide Hände innen neben dem vorderen Fuß'},
  {...WGS3, hip:[97, 146, 0], t:58, bend:62, h:105, aR:{ik:[146, 166, 10], k:[-1, .3, .2]}, hold:.5, dur:.9, label:'Ellbogen innen Richtung Knöchel sinken lassen'},
  {...WGS3, hold:0, dur:.7, label:'Die Hand zurück auf den Boden'},
  {...WGS3, roll:-40, h:60, hl:-20, aR:wgsArm(-40, [4, -6, 57]), hold:0, dur:.7, label:'Den Arm seitlich öffnen'},
  {...WGS3, roll:-80, h:30, hl:-35, aR:{...upR(WGS_HIP, WGS_T, -80, 0, 0, 0, WGS_B), k:[-1, 0, .2]}, hold:.55, dur:.7, label:'Arm zur Decke aufdrehen, der Blick folgt der Hand'},
  {...WGS3, roll:-40, h:60, hl:-20, aR:wgsArm(-40, [4, -6, 57]), hold:0, dur:.7, label:'Den Arm seitlich zurückführen'}
]};

// 90/90: the feet stay wide in front, the knees fall to one side and over the middle to the other
const SEAT = {hip:[110, 173, 0], t:-12, h:-6, aR:{ik:[84, 179, 20], k:[1, 0, .3]}, aL:{ik:[84, 179, -20], k:[1, 0, -.3]}, bells:[]};
const leg90 = (side, pole) => ({ik:[160, 180, 28*side], k:pole, fa:15});
A3.hip9090 = {theta:60, pitch:32, mat:{x0:50, x1:200, w:60}, pingpong:true,
  note:'Diese Figur ist leicht von oben gezeigt, damit du die Beine am Boden siehst. Die Füße bleiben weit auseinander stehen, die Knie fallen zur einen Seite und drehen über die Mitte zur anderen.', frames:[
  {...SEAT, lR:leg90(1, [0, .1, 1]), lL:leg90(-1, [0, .1, 1]), hold:.45, dur:1, label:'Beide Knie zur einen Seite: vorn und hinten ein rechter Winkel'},
  {...SEAT, lR:leg90(1, [0, -1, .1]), lL:leg90(-1, [0, -1, -.1]), hold:.05, dur:1, label:'Die Knie über die Mitte drehen, die Füße bleiben stehen'},
  {...SEAT, lR:leg90(1, [0, .1, -1]), lL:leg90(-1, [0, .1, -1]), hold:.45, dur:1, label:'Zur anderen Seite ablegen, der Oberkörper bleibt aufrecht'}
]};

// right knee down (the side that stretches), left foot in front
const HKS3 = {lL:{ik:[146, GM, -12], k:[1, 0, -.1], ft:FT}, aL:{a:[178, 172], b:[4, 2]}, bells:[]};
A3.hipflexor = {theta:20, mat:{x0:40, x1:200, w:32}, pingpong:true,
  note:'Das hintere, kniende Bein ist das rechte: Auf dieser Seite dehnt sich die Hüfte. Dreh auf „Vorn“, um die leichte Seitneigung zu sehen.', frames:[
  {hip:[104, 134, 0], ...HKS3, lR:{a:[180, 278], b:[0, 0], ft:228, fs:.6}, aR:{a:[182, 176], b:[4, 2]}, hold:.45, dur:.8,
   label:'Halbkniestand, den Po des hinteren Beins anspannen'},
  {hip:[110, 135, 0], t:-2, h:-3, ...HKS3, lR:{a:[188, 278], b:[0, 0], ft:228, fs:.6}, aR:{a:[90, 86], b:[2, 0]}, hold:0, dur:.8,
   label:'Becken aufrichten, den Arm nach vorn oben führen'},
  {hip:[115, 136, 0], t:-5, llean:-10, h:-6, ...HKS3, lR:{a:[195, 278], b:[0, 0], ft:228, fs:.6}, aR:{a:[352, 352], b:[-8, -8]}, hold:.8, dur:1,
   label:'Hüfte nach vorn schieben, Arm hoch: es zieht vorn in der Leiste'}
]};

/* ---------------- exercises 43 to 54 ---------------- */
// the torso's frame for a pose: shoulder centre, shoulder axis (to the right), spine direction, chest direction
const frameAt = (hip, t, roll = 0, lean = 0, llean = 0, tw = 0, bend = 0) => {
  const dL = torsoDir(t - bend*.5, lean), dT = torsoDir(t + bend*.5, lean + llean);
  let Ls = ortho(yaw([0, 0, 1], tw), dT); if (roll) Ls = rotAxis(Ls, dT, -roll*D2R);
  const sc = V.add(V.add(hip, dL, LEN.lum), dT, LEN.tho1 + LEN.tho2);
  return {sc, Ls, dT, Fw:V.norm(V.cross(Ls, dT)), shR:V.add(sc, Ls, SHW), shL:V.add(sc, Ls, -SHW)};
};

// sit-up with an extra weight: the bell at the horns in front of the chest
const chestHold = (hip, t, bend) => { const f = frameAt(hip, t, 0, 0, 0, 0, bend), c = V.add(V.add(f.sc, f.Fw, 15.5), f.dT, -8), k = V.scale(f.dT, -1);
  return {aR:{ik:[c[0], c[1], 4], k:[k[0], k[1], .5]}, aL:{ik:[c[0], c[1], -4], k:[k[0], k[1], -.5]}, bells:[{h:'B', w:8, d:V.add(k, f.Fw, .25)}]}; };
A3.situp.loaded = [
  {...LIE3, h:282, ...chestHold(LIE3.hip, 270, 0), hold:.3, dur:.9, label:'Rückenlage, die Glocke an den Hörnern vor der Brust'},
  {...LIE3, t:347, bend:26, h:370, ...chestHold(LIE3.hip, 347, 26), hold:.35, dur:.9, label:'Mit der Glocke vor der Brust hochrollen, oben kurz halten'}
];
// standing on the balls of the feet
const toes = (x = 121, y = 172, z = 11, ft = 135) => ({lR:{ik:[x, y, z], k:[1, 0, .15], ft}, lL:{ik:[x - 1, y + 1, -z], k:[1, 0, -.15], ft}});
// hands on the hips, elbows out
const hipsHands = (hip, t) => ({aR:{ik:tor(hip, t, 2, 6, 15), k:[-.3, 0, 1]}, aL:{ik:tor(hip, t, 2, 6, -15), k:[-.3, 0, -1]}});
const swing = (a, b = 6) => ({a:[a, a], b:[b, b]});

// ankle mobilisation: right foot in front, left knee on the mat, hands on the front knee
const ANK = {lR:{ik:[146, GM, 12], k:[1, 0, .1], ft:FT}, bells:[]};
A3.ankle = {theta:25, mat:{x0:40, x1:210, w:32}, pingpong:true, frames:[
  {hip:[104, 134, 0], t:20, h:22, ...ANK, lL:{a:[185.3, 278], b:[0, 0], ft:228, fs:.6},
   aR:{ik:[150, 130, 19], k:[-.2, 1, .5]}, aL:{ik:[149, 131, 6], k:[-.2, 1, -.5]}, hold:.4, dur:1, label:'Halbkniestand, das Schienbein senkrecht, Hände am Knie'},
  {hip:[127, 141, 0], t:22, h:24, ...ANK, lL:{a:[214.4, 278], b:[0, 0], ft:228, fs:.6},
   aR:{ik:[172, 140, 19], k:[-.2, 1, .5]}, aL:{ik:[171, 141, 6], k:[-.2, 1, -.5]}, hold:.6, dur:1, label:'Knie weit über die Zehen schieben, die Ferse bleibt unten'}
]};

// deep goblet squat, the hips shift from side to side; the upper body turns a little with the shift and the hands stay at the chest
const gobletT = (hip, t, tw = 0, lean = 0, bend = 0) => { const f = frameAt(hip, t, 0, lean, 0, tw, bend), c = V.add(V.add(f.sc, f.Fw, 15), f.dT, -15);
  return {aR:{ik:V.add(c, f.Ls, 4), k:V.add([0, 1, 0], f.Ls, .45)}, aL:{ik:V.add(c, f.Ls, -4), k:V.add([0, 1, 0], f.Ls, -.45)}}; };
const PRY3 = (hip, t, tw, lean, h, hy) => Object.assign({hip, t, tw, lean, bend:8, h, hy, ...stand(121, 21, 24), bells:[{h:'B', w:16, d:[0, 1, 0]}]}, gobletT(hip, t, tw, lean, 8));
A3.pry = {theta:70, pingpong:true,
  note:'Dreh auf „Vorn“: Dann siehst du, wie die Hüfte zur Seite wandert, der Oberkörper leicht mitdreht und die Ellbogen die Knie nach außen drücken.', frames:[
  Object.assign(PRY3([99, 153, 14], 26, -12, 8, 14, -12), {hold:.25, dur:1, label:'Hüfte zur einen Seite schieben, der Ellbogen drückt das Knie nach außen'}),
  Object.assign(PRY3([101, 147, 0], 22, 0, 0, 10, 0), {hold:.15, dur:1, label:'Tief in der Goblet-Hocke, die Ellbogen innen an den Knien, die Brust oben'}),
  Object.assign(PRY3([99, 153, -14], 26, 12, -8, 14, 12), {hold:.25, dur:1, label:'Zur anderen Seite schieben'})
]};

// shoulder pass-through with a wide grip; the arms swing over the head to behind the hips
A3.passthrough = {theta:40, angles:true, pingpong:true, band:[['haR', 'haL']], allow:{shOver:90, shExt:90},
  note:'Mit weitem Griff gehen die Schultern hier bewusst an ihre Grenze. Geh nur so weit nach hinten, wie es ohne Schmerz geht, und greif lieber breiter.', frames:[
  {hip:[120, 94.6, 0], ...stand(121, 12, 8), aR:swing(164, 38), aL:swing(164, 38), bells:[], hold:.35, dur:1, label:'Band weit greifen, die Arme gestreckt vor der Hüfte'},
  {hip:[120, 94.6, 0], ...stand(121, 12, 8), aR:swing(-4, 40), aL:swing(-4, 40), bells:[], hold:.15, dur:1, label:'Mit gestreckten Armen über den Kopf'},
  {hip:[120, 94.6, 0], t:3, h:4, ...stand(121, 12, 8), aR:swing(-158, 38), aL:swing(-158, 38), bells:[], hold:.4, dur:1, label:'Weiter nach hinten, bis die Hände hinter dem Po sind'}
]};

// hip airplane on the right leg; the arms are spread like wings and turn with the upper body
const wings = (hip, t, roll, lift = 0) => { const f = frameAt(hip, t, roll); const up = V.scale(f.dT, -1);
  return {aR:{ik:V.add(f.shR, f.Ls, 64), k:[0, 1, 0]},
          aL:{ik:V.add(f.shL, f.Ls, -64), k:[0, 1, 0]}}; };
const AIR3 = {hip:[114, 99, 0], t:84, h:96, lR:{ik:[120, G, 8], k:[1, 0, .1], ft:FT}, bells:[]};
A3.hipairplane = {theta:35,
  note:'Dreh die Figur: Beim Aufdrehen hebt sich die Hüfte des freien Beins zur Decke, beim Eindrehen senkt sie sich zum Standbein. Die ausgebreiteten Arme zeigen die Drehung des Oberkörpers.', frames:[
  {hip:[120, 94.6, 0], lR:{ik:[120, G, 8], k:[1, 0, .1], ft:FT}, lL:{a:[200, 232], b:[0, 0], fa:30, fs:.8}, aR:{a:[180, 176], b:[6, 4]}, aL:{a:[184, 180], b:[6, 4]}, bells:[],
   hold:.3, dur:1, label:'Auf einem Bein stehen, das Standbein leicht gebeugt'},
  {...AIR3, lL:{a:[272, 274], b:[0, 0], fa:30, fs:.7}, ...wings([114, 99, 0], 84, 0), hold:.45, dur:1, label:'Nach vorn neigen, das freie Bein nach hinten: ein waagerechtes T'},
  {...AIR3, t:82, roll:-40, proll:-40, h:64, hl:-20, lL:{a:[282, 284], b:[14, 14], fa:30, fs:.7}, ...wings([114, 99, 0], 82, -40), hold:.6, dur:1.2,
   label:'Becken und Oberkörper zur Seite des freien Beins aufdrehen'},
  {...AIR3, t:86, roll:30, proll:28, h:118, hl:15, lL:{a:[264, 262], b:[-8, -8], fa:30, fs:.7}, ...wings([114, 99, 0], 86, 30), hold:.6, dur:1.2,
   label:'Zum Standbein hin eindrehen, dann aufrichten'}
]};

/* jumps: the arms swing by angle (angles:true), so they can swing down in front and up, as in the 2D figures */
const LAND = (hip, t) => ({hip, t, h:t*.6, ...stand(120, 12, 12)});
A3.snapdown = {theta:30, angles:true, frames:[
  {hip:[121, 88, 0], h:-4, ...toes(121, 172), aR:swing(2, 4), aL:swing(6, 4), bells:[], hold:.45, dur:.24, label:'Auf den Zehenspitzen, die Arme gestreckt über dem Kopf'},
  {...LAND([104, 122, 0], 36), h:20, aR:swing(218, 8), aL:swing(222, 8), bells:[], hold:1, dur:.8, label:'Blitzschnell in die Landeposition: Hüfte zurück, Arme nach hinten, halten'}
]};

A3.pogo = {theta:30, angles:true, pingpong:true, frames:[
  {hip:[120, 91, 0], ...toes(120, 176, 10, 146), aR:{a:[196, 150], b:[6, 4]}, aL:{a:[200, 154], b:[6, 4]}, bells:[], hold:0, dur:.17,
   label:'Kurzer Bodenkontakt auf dem Ballen, die Knie fast gestreckt'},
  {hip:[120, 77, 0], ...toes(120, 162, 10, 148), aR:{a:[192, 146], b:[6, 4]}, aL:{a:[196, 150], b:[6, 4]}, bells:[], hold:0, dur:.17,
   label:'Aus den Fußgelenken nach oben federn'}
]};

A3.squatjump = {theta:30, frames:[
  {...LAND([102, 124, 0], 36), h:20, ...hipsHands([102, 124, 0], 36), bells:[], hold:1, dur:.25, label:'Halbe Hocke, Hände an der Hüfte: 2 Sekunden still halten'},
  {hip:[121, 88, 0], t:4, ...toes(121, 172), ...hipsHands([121, 88, 0], 4), bells:[], hold:0, dur:.22, label:'Ohne auszuholen explosiv nach oben springen'},
  {hip:[121, 64, 0], t:2, ...toes(121, 148, 10, 138), ...hipsHands([121, 64, 0], 2), bells:[], hold:.06, dur:.3, label:'In der Luft: der Körper ist lang'},
  {...LAND([104, 121, 0], 32), h:18, ...hipsHands([104, 121, 0], 32), bells:[], hold:.3, dur:.6, label:'Weich landen, wieder in die Hocke und halten'}
]};

const CMJ_START = {hip:[120, 94.6, 0], ...stand(120, 12, 10), aR:{a:[178, 174], b:[6, 4]}, aL:{a:[182, 178], b:[6, 4]}, bells:[]};
A3.cmj = {theta:30, angles:true, frames:[
  {...CMJ_START, hold:.35, dur:.45, label:'Aufrecht, hüftbreit, die Arme locker'},
  {...LAND([104, 121, 0], 34), h:20, aR:swing(222), aL:swing(226), bells:[], hold:0, dur:.2, label:'Schnell ausholen: Hüfte zurück, Arme nach hinten'},
  {hip:[121, 88, 0], t:4, ...toes(121, 172), aR:swing(40), aL:swing(44), bells:[], hold:0, dur:.22, label:'Explosiv strecken, die Arme schwingen nach oben'},
  {hip:[121, 70, 0], t:2, h:-2, ...toes(121, 154, 10, 138), aR:swing(28), aL:swing(32), bells:[], hold:.06, dur:.28, label:'In der Luft: Körper lang, Arme oben'},
  {...LAND([105, 120, 0], 32), h:18, aR:swing(125), aL:swing(129), bells:[], hold:.55, dur:.7, label:'Leise landen: Hüfte zurück, Knie über den Zehen'}
]};

// box jump: up with both legs, down one foot at a time. The box is about 40 cm high; BT is the ankle height on top of it
const BT = G - 40, onBox = (x = 146) => ({lR:{...foot(1, x, 12, 10), ik:[x, BT, 12]}, lL:{...foot(-1, x, 12, 10), ik:[x, BT, -12]}});
A3.boxjump = {theta:35, angles:true, props:[{box:[124, 186, 148.2, 188.2, -28, 28]}],
  note:'Dreh auf „Seite“: Dann siehst du, dass die Landung auf der Kiste genauso tief ist wie das Ausholen davor. Herunter steigst du einen Fuß nach dem anderen.', frames:[
  {hip:[82, 94.6, 0], ...stand(82, 12, 10), aR:swing(24, 4), aL:swing(28, 4), bells:[], hold:.3, dur:.3, label:'Eine Fußlänge vor der Kiste stehen, die Arme oben'},
  {hip:[66, 119, 0], t:36, h:18, ...stand(82, 12, 10), aR:swing(224), aL:swing(228), bells:[], hold:.05, dur:.22, label:'Arme nach unten reißen und in eine halbe Hocke fallen'},
  {hip:[88, 88, 0], t:10, h:4, ...toes(83, 172, 11), aR:swing(70), aL:swing(74), bells:[], hold:0, dur:.2, label:'Ohne Pause mit beiden Beinen abspringen'},
  {hip:[113, 62, 0], t:18, h:8, lR:{ik:[124, 122, 12], k:[1, -.2, .1], ft:118}, lL:{ik:[123, 123, -12], k:[1, -.2, -.1], ft:118}, aR:swing(78), aL:swing(82), bells:[], hold:0, dur:.22, label:'In der Luft die Knie anziehen'},
  {hip:[130, 80, 0], t:36, h:18, ...onBox(), aR:swing(104), aL:swing(108), bells:[], hold:.6, dur:.5, label:'Mit beiden Füßen ganz auf der Kiste landen, in derselben halben Hocke'},
  {hip:[146, 54.6, 0], ...onBox(), aR:swing(176, 4), aL:swing(180, 4), bells:[], hold:.25, dur:.55, label:'Auf der Kiste aufrichten'},
  {hip:[133, 63, 0], t:16, h:12, lL:onBox().lL, lR:{ik:[113, 132, 12], k:[1, 0, .1], ft:128}, aR:swing(160), aL:swing(166), bells:[], hold:0, dur:.4, label:'Einen Fuß nach hinten von der Kiste nehmen'},
  {hip:[107, 102, 0], t:26, h:18, lL:onBox().lL, lR:{ik:[82, 177, 12], k:[1, 0, .1], ft:122}, aR:swing(150), aL:swing(156), bells:[], hold:0, dur:.4, label:'Heruntersteigen, erst der eine Fuß'},
  {hip:[88, 96, 0], t:10, h:6, lR:foot(1, 82, 12, 10), lL:{ik:[102, 136, -12], k:[1, 0, -.1], ft:128}, aR:swing(170), aL:swing(174), bells:[], hold:0, dur:.4, label:'Dann der andere, und neu ansetzen'}
]};

A3.tuckjump = {theta:30, angles:true, frames:[
  {...CMJ_START, hold:.3, dur:.4, label:'Aufrecht, hüftbreit'},
  {...LAND([104, 121, 0], 34), h:20, aR:swing(222), aL:swing(226), bells:[], hold:0, dur:.2, label:'Kurz ausholen'},
  {hip:[121, 88, 0], t:4, ...toes(121, 172), aR:swing(40), aL:swing(44), bells:[], hold:0, dur:.2, label:'Explosiv abspringen'},
  {hip:[121, 64, 0], t:10, h:6, lR:{a:[82, 178], b:[4, 0], ft:128}, lL:{a:[86, 182], b:[4, 0], ft:128}, aR:{a:[120, 30], b:[16, 4]}, aL:{a:[124, 32], b:[16, 4]}, bells:[], hold:.06, dur:.24,
   label:'Oben die Knie schnell zur Brust ziehen'},
  {...LAND([105, 120, 0], 32), h:18, aR:swing(125), aL:swing(129), bells:[], hold:.5, dur:.55, label:'Beine strecken und weich landen'}
]};

A3.broadjump = {theta:30, angles:true, frames:[
  {hip:[56, 94.6, 0], ...stand(56, 12, 10), aR:swing(6, 4), aL:swing(10, 4), bells:[], hold:.25, dur:.45, label:'Hüftbreit stehen, die Arme oben'},
  {hip:[40, 121, 0], t:38, h:22, ...stand(56, 12, 10), aR:swing(228), aL:swing(232), bells:[], hold:.05, dur:.25, label:'Schwungvoll ausholen: Arme nach hinten, Hüfte zurück'},
  {hip:[74, 96, 0], t:28, h:24, lR:{ik:[48, 172, 10], k:[1, 0, .1], ft:150}, lL:{ik:[46, 173, -10], k:[1, 0, -.1], ft:150}, aR:swing(52), aL:swing(56), bells:[], hold:0, dur:.25,
   label:'Explosiv nach vorn oben abspringen, die Arme schwingen mit'},
  {hip:[110, 90, 0], t:22, h:16, lR:{ik:[138, 150, 10], k:[1, -.4, .1], ft:120}, lL:{ik:[140, 152, -10], k:[1, -.4, -.1], ft:120}, aR:swing(70), aL:swing(74), bells:[], hold:0, dur:.3,
   label:'Die Knie für die Landung nach vorn bringen'},
  {hip:[138, 126, 0], t:36, h:22, ...stand(154, 12, 10), aR:swing(108), aL:swing(112), bells:[], hold:.6, dur:.45, label:'Weich in der Hocke landen und halten'},
  {hip:[154, 94.6, 0], ...stand(154, 12, 10), aR:swing(178, 4), aL:swing(182, 4), bells:[], hold:.15, dur:1.1, label:'Zurückgehen und neu ansetzen'}
]};

// split jump: right foot in front, then the legs switch in the air
A3.splitjump = {theta:35, angles:true, pingpong:true, frames:[
  {hip:[104, 130, 0], t:4, h:4, lR:{ik:[140, G, 11], k:[1, 0, .1], ft:FT}, lL:{ik:[58, 169, -11], k:[0, 1, 0], ft:165}, aR:swing(206), aL:swing(150), bells:[], hold:.2, dur:.3,
   label:'Ausfallschritt, das hintere Knie knapp über dem Boden'},
  {hip:[104, 84, 0], t:2, h:2, lR:{ik:[112, 166, 11], k:[1, 0, .1], ft:150}, lL:{ik:[96, 166, -11], k:[1, 0, -.1], ft:150}, aR:swing(178), aL:swing(178), bells:[], hold:0, dur:.3,
   label:'Explosiv hochspringen und die Beine in der Luft wechseln'},
  {hip:[104, 130, 0], t:4, h:4, lL:{ik:[140, G, -11], k:[1, 0, -.1], ft:FT}, lR:{ik:[58, 169, 11], k:[0, 1, 0], ft:165}, aR:swing(150), aL:swing(206), bells:[], hold:.2, dur:.3,
   label:'In der umgekehrten Schrittstellung weich landen'}
]};

// deficit lunge to knee drive: the right foot stays on a flat plate, the left leg swings from the lunge into the knee lift
const PT = G - 6, onPlate = (ft = FT, x = 128, y = PT) => ({ik:[x, y, 9], k:[1, 0, .1], ft});
A3.kneedrive = {theta:35, angles:true, props:[{disc:{c:[134, 6], r:23, y0:182.2, y1:188.2}, dz:-6}],
  note:'Die Scheibe unter dem vorderen Fuß ist etwa 5 cm hoch. Ohne Erhöhung ist die Übung leichter und genauso richtig.', frames:[
  {hip:[96, 128, 0], t:8, h:4, lR:onPlate(), lL:{ik:[50, 169, -11], k:[0, 1, 0], fa:-15}, aR:{a:[214, 128], b:[8, 4]}, aL:{a:[142, 48], b:[8, 4]}, bells:[], hold:.3, dur:.32,
   label:'Ausfallschritt nach hinten, der vordere Fuß steht flach auf der Erhöhung'},
  {hip:[119, 96, 0], t:10, h:4, lR:onPlate(), lL:{a:[176, 238], b:[0, 0], fa:34}, aR:{a:[186, 104], b:[8, 4]}, aL:{a:[184, 98], b:[8, 4]}, bells:[], hold:0, dur:.2,
   label:'Explosiv über das vordere Bein hochdrücken'},
  {hip:[128, 72, 0], t:2, h:0, lR:onPlate(138, 128, 157), lL:{a:[84, 176], b:[0, 0], fa:8}, aR:{a:[142, 48], b:[8, 4]}, aL:{a:[214, 128], b:[8, 4]}, bells:[], hold:.06, dur:.26,
   label:'Das hintere Knie hochreißen, das Standbein streckt sich bis in die Zehen und hebt ab'},
  {hip:[125, 91, 0], t:5, h:2, lR:onPlate(), lL:{a:[104, 184], b:[0, 0], fa:8}, aR:{a:[156, 66], b:[8, 4]}, aL:{a:[204, 118], b:[8, 4]}, bells:[], hold:.12, dur:.3,
   label:'Weich auf demselben Fuß landen'},
  {hip:[112, 107, 0], t:8, h:4, lR:onPlate(), lL:{ik:[78, 164, -11], k:[0, 1, 0], fa:14}, aR:{a:[188, 100], b:[8, 4]}, aL:{a:[172, 84], b:[8, 4]}, bells:[], hold:0, dur:.32,
   label:'Das Bein direkt wieder nach hinten in den Ausfallschritt führen'}
]};

// single leg hop on the right leg; the left knee stays bent
A3.singlehop = {theta:30, angles:true, frames:[
  {hip:[120, 94.6, 0], lR:foot(1, 120, 9, 8), lL:{a:[172, 262], b:[0, 0], fa:30, fs:.6}, aR:{a:[178, 172], b:[6, 4]}, aL:{a:[182, 176], b:[6, 4]}, bells:[],
   hold:.3, dur:.4, label:'Auf einem Bein stehen, das andere locker angewinkelt'},
  {hip:[106, 119, 0], t:30, h:18, lR:foot(1, 120, 9, 8), lL:{a:[196, 276], b:[0, 0], fa:30, fs:.6}, aR:swing(222), aL:swing(226), bells:[], hold:0, dur:.2,
   label:'Kurz ausholen, die Arme nach hinten'},
  {hip:[121, 89, 0], t:4, lR:{ik:[121, 173, 9], k:[1, 0, .1], ft:140}, lL:{a:[150, 246], b:[0, 0], fa:30, fs:.6}, aR:swing(38), aL:swing(42), bells:[], hold:0, dur:.22,
   label:'Auf einem Bein explosiv abspringen'},
  {hip:[121, 70, 0], t:2, lR:{ik:[121, 154, 9], k:[1, 0, .1], ft:143}, lL:{a:[150, 240], b:[0, 0], fa:30, fs:.6}, aR:swing(28), aL:swing(32), bells:[], hold:.05, dur:.3,
   label:'In der Luft: Körper lang'},
  {hip:[107, 118, 0], t:28, h:16, lR:foot(1, 120, 9, 8), lL:{a:[196, 276], b:[0, 0], fa:30, fs:.6}, aR:swing(118), aL:swing(122), bells:[], hold:.9, dur:.6,
   label:'Auf demselben Bein landen und 2 Sekunden stabil halten'}
]};
