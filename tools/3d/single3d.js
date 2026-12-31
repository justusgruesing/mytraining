/* ---------- exercises on one leg ---------- */
// The right leg (dark, toward you) works, the left one moves freely or helps. Boxes: [x0, x1, y0, y1, z0, z1].
const SUT = G - 40, suGob = (hip, t) => ({hip, t, h:t*.6, bells:[{h:'B', w:16, d:[0, 1, 0]}], ...GOB(hip, t)}), suR = {ik:[143, SUT, 10], k:[1, 0, .1], ft:FT, fy:6};
A3.stepup = {theta:35, pingpong:true, props:[{box:[124, 186, 148.2, 188.2, -26, 26]}], note:'Dreh auf „Seite“: Dann siehst du, dass das vordere Bein die Arbeit macht und das hintere nur mitkommt.', frames:[
  {...suGob([106, 97.5, 0], 17), lR:suR, lL:foot(-1, 97, 10, 6), hold:.3, dur:.6, label:'Der ganze vordere Fuß steht auf der Kiste, der Oberkörper leicht vorgeneigt'},
  {...suGob([127, 73, 0], 14), lR:suR, lL:{ik:[102, 130, -10], k:[1, 0, -.1], ft:128}, hold:0, dur:.55, label:'Über die ganze Fußsohle hochdrücken, nicht vom hinteren Fuß abstoßen'},
  {...suGob([143, 54.6, 0], 2), lR:suR, lL:{ik:[142, SUT, -10], k:[1, 0, -.1], ft:FT, fy:6}, hold:.35, dur:.9, label:'Oben aufrichten, die Hüfte strecken'}
]};

const sdR = {ik:[122, G - 22, 9], k:[1, 0, .1], ft:FT, fy:6};
A3.stepdown = {theta:55, angles:true, props:[{box:[96, 146, 166.2, 188.2, -1, 32]}], note:'Dreh auf „Vorn“: Das Knie bleibt über dem Fuß und kippt nicht nach innen, das Becken bleibt gerade.', frames:[
  {hip:[120, 72.8, 1], t:2, h:1, lR:sdR, lL:{ik:[128, 151, -11], k:[1, 0, -.1], ft:100}, ...arms(172, 166, 5, 3), bells:[], hold:.3, dur:1.5, label:'Auf einem Bein am Rand der Kiste stehen, das andere hängt frei daneben'},
  {hip:[104, 101, 1], t:27, h:17, lR:sdR, lL:{ik:[141, 177.5, -12], k:[1, 0, -.1], ft:88}, ...arms(98, 92, 2, 0), bells:[], hold:.2, dur:.9, label:'Langsam absenken, bis die Ferse den Boden nur antippt'}
]};

const bpR = {ik:[128, G, 7], k:[1, 0, .12], ft:FT, fy:6}, bpF = (hip, t, l) => { const c = tor([hip[0], hip[1], 0], t, 18, 47); return {hip, t, h:t*.6, lR:bpR, lL:l, bells:[{h:'B', w:8, d:[0, 1, 0]}], ...two([c[0], c[1], 4], [0, 1, .45])}; };
A3.boxpistol = {theta:35, props:flatBench(52, 106, 146, 17), note:'Dreh auf „Seite“: Du setzt dich nach hinten, die Glocke vor der Brust hält dich im Gleichgewicht.', frames:[
  {...bpF([124, 95.4, 2], 5, {ik:[151, 164, -9], k:[1, -.2, -.1], ft:86}), hold:.35, dur:1.4, label:'Auf einem Bein vor der Bank stehen, das andere leicht nach vorn heben'},
  {...bpF([89, 137, 2], 37, {ik:[168, 169, -9], k:[.4, -1, -.1], ft:70}), hold:.3, dur:1.1, label:'Langsam auf die Bank setzen, kurz berühren und auf einem Bein wieder aufstehen'}
]};

// the hip travels sideways, so the bell in front of the chest has to travel with it
const sideGob = (hip, t) => { const g = GOB(hip, t), sh = a => ({...a, ik:[a.ik[0], a.ik[1], a.ik[2] + hip[2]]}); return {aR:sh(g.aR), aL:sh(g.aL)}; };
const slF = (hip, t, r) => ({hip, t, h:t*.55, lL:foot(-1, 120, 46, 6), lR:r, bells:[{h:'B', w:16, d:[0, 1, 0]}], ...sideGob(hip, t)});
A3.sidelunge = {theta:75, pingpong:true, note:'Von vorn siehst du es am besten: Ein Bein beugt sich, das andere bleibt lang, beide Füße stehen flach.', frames:[
  {...slF([118, 94.8, -34], 2, {ik:[120, G, -22], k:[1, 0, .1], ft:FT, fy:6}), hold:.3, dur:.5, label:'Aufrecht, die Glocke vor der Brust'},
  {...slF([114, 102, -8], 14, {ik:[121, 169, 18], k:[1, 0, .2], ft:112, fy:8}), hold:0, dur:.55, label:'Einen großen Schritt zur Seite machen'},
  {...slF([98, 131, 28], 36, {ik:[124, G, 52], k:[1, 0, .25], ft:FT, fy:14}), hold:.3, dur:.8, label:'Die Hüfte nach hinten setzen, das andere Bein bleibt lang, dann kräftig zurückdrücken'}
]};

const slbArms = {aR:{ik:[142, 179, 25], k:[0, -1, .4]}, aL:{ik:[142, 179, -25], k:[0, -1, -.4]}}, slbR = {ik:[178, GM, 9], k:[0, -1, .1], ft:FT};
A3.slbridge = {theta:30, mat:true, angles:true, note:'Dreh auf „Seite“: Oben bilden Schulter, Hüfte und das gestreckte Bein eine Linie.', frames:[
  {hip:[140, 173, 0], t:270, h:272, lR:slbR, lL:{a:[60, 63], b:[0, 0], fa:10}, ...slbArms, bells:[], hold:.3, dur:.9, label:'Rückenlage, ein Fuß steht am Boden, das andere Bein ist gestreckt'},
  {hip:[136.5, 154, 0], t:249.4, h:267, lR:slbR, lL:{a:[69, 70], b:[0, 0], fa:10}, ...slbArms, bells:[], hold:.5, dur:1.2, label:'Über die Ferse die Hüfte heben, bis Rumpf und Bein eine Linie bilden'}
]};

// the ball of the foot stays on the edge of the step, the ankle turns around it
const ballAt = ft => { const d = sdir(ft); return {ik:[138 - d[0]*15, 168.6 - d[1]*15, 9], k:[1, 0, .1], ft}; };
const ballL = ft => { const q = ballAt(ft); return {...q, ik:[q.ik[0], q.ik[1], -9], k:[1, 0, -.1]}; }, caPost = {ik:[166.5, 60, -21], k:[-.3, 1, -.4]}, caBell = [{h:'R', w:8, d:[0, 1, 0]}];
const caF = (hip, ft, l) => ({hip, t:2, h:1, lR:ballAt(ft), lL:l, aR:{a:[180, 178], b:[9, 8]}, aL:caPost, bells:[]}), caBent = {a:[176, 246], b:[0, 0], fa:30};
// the same poses without a weight and with a bell in the free hand
const calf = (box, one, a, b, la, lb) => { const f = [{...caF(a, 79, one ? caBent : ballL(79)), hold:.35, dur:.9, label:la}, {...caF(b, 137, one ? caBent : ballL(137)), hold:.5, dur:1.5, label:lb}];
  return {theta:35, angles:true, props:[{box}, rod([170, 187, -22], [170, -4, -22], 2.6, 'm-fr', {bar:true})], note:'Dreh auf „Seite“: Dann siehst du den ganzen Weg der Ferse, von unter der Stufe bis auf den Ballen.', frames:f, loaded:f.map(q => ({...q, bells:caBell}))}; };
A3.calfraise = calf([127, 178, 172.2, 188.2, -20, 26], true, [121, 85.8, 2], [126, 71.2, 2], 'Der Ballen steht auf der Stufe, die Ferse sinkt so tief es geht', 'Ganz nach oben auf den Ballen drücken und kurz halten');
A3.calfboth = calf([127, 178, 172.2, 188.2, -26, 26], false, [121, 85.8, 0], [126, 71.2, 0], 'Beide Ballen stehen auf der Stufe, die Fersen sinken so tief es geht', 'Beide Fersen ganz nach oben drücken und kurz halten');
// standing calf machine: the pads on the shoulders ride up and down on a post in front
const cmF = (hip, ft) => ({hip, t:2, h:1, lR:ballAt(ft), lL:ballL(ft), ...two([hip[0] + 27, hip[1] - 53, 17], [.1, 1, .35]), bells:[]}), cmY = J => J.sc[1] - 11;
A3.calfmachine = {theta:35, angles:true, props:[{box:[127, 172, 172.2, 188.2, -26, 26]}, ...['R', 'L'].flatMap(q => { const z = q === 'R' ? 15 : -15; return [rod(J => [J.sc[0] - 9, cmY(J) + 1, z], J => [J.sc[0] + 9, cmY(J) - 1, z], 4, 'm-pa'), rod(J => [J.sc[0] + 9, cmY(J) - 2, z], J => [186, cmY(J) - 2, z], 2.3, 'm-mv'), rod(J => off(mid(J['ha' + q], J['fi' + q]), 0, 5, 0), J => [mid(J['ha' + q], J['fi' + q])[0], cmY(J) - 2, z], 2.1, 'm-mv')]; }),
    rod(J => [186, cmY(J) - 2, -15], J => [186, cmY(J) - 2, 15], 2.3, 'm-mv'), rod([186, 187, 0], [186, -22, 0], 2.8), rod([186, -22, 0], [212, -22, 0], 2.6), ...stack(212, J => (46 - J.sc[1])*1.6 - 20, -22), base(172, 212)], note:'Dreh auf „Seite“: Die Knie bleiben gestreckt, nur die Fersen gehen auf und ab.', frames:[
  {...cmF([121, 85.8, 0], 79), hold:.35, dur:.9, label:'Die Polster auf den Schultern, die Ballen auf der Kante, die Fersen sinken tief'},
  {...cmF([126, 71.2, 0], 137), hold:.5, dur:1.5, label:'Ganz nach oben auf die Ballen drücken und kurz halten'}
]};

// a bench across, high enough for the lower leg to pass beneath it
const crossBench = (x0, x1, y, w) => [slab([[x0, y], [x1, y], [x1, y + 6], [x0, y + 6]], w), ...[-1, 1].flatMap(k => [x0 + 5, x1 - 5].map(x => rod([x, y + 8, (w - 5)*k], [x, 186, (w - 5)*k], 2.4, 'm-fr', {dz:-4})))];
const cop = (hip, t, l) => ({hip, t, roll:-90, proll:-90, h:t, hl:0, aL:{ik:[175, 180, 27], k:[0, 1, -.6]}, aR:{a:[0, 0], b:[0, 0]}, lR:{ik:[32, 141.6, 0], k:[0, 0, 1], ft:90, fy:90}, lL:l, bells:[]});
A3.copenhagen = {theta:20, props:crossBench(14, 50, 146, 36), note:'Die Innenseite des oberen Beins trägt dich. Leichter wird es, wenn du statt des Fußes das Knie auflegst.', frames:[
  {...cop([118.1, 150.1, 0], 70, {ik:[37, 178, 0], k:[0, 0, 1], ft:90, fy:-90}), hold:.3, dur:.9, label:'Unterarm unter der Schulter, der obere Fuß liegt auf der Bank, das untere Bein am Boden'},
  {...cop([118.7, 140.2, 0], 80, {ik:[35, 159.5, 0], k:[0, 0, 1], ft:90, fy:-90}), hold:.6, dur:1.1, label:'Die Hüfte heben und das untere Bein zur Bank ziehen'}
]};

// leg press with one leg: the sled follows the right foot only
const oneSled = J => ({anR:[J.anR[0], J.anR[1], 0], anL:[J.anR[0], J.anR[1], 0]}), slpL = {ik:[134, G, -15], k:[.4, -1, -.1], ft:FT, fy:8};
const slpF = q => { const l = lpLegs(q).lR; return {hip:LPH, t:LPT, h:-38, lR:{...l, ik:[l.ik[0], l.ik[1], 9]}, lL:slpL, ...two([86, 153, 25], [-.6, .5, 1]), bells:[]}; };
A3.sllegpress = {theta:35, props:pressProps(oneSled), note:A3.legpress.note, frames:[
  {...slpF(81), hold:.3, dur:1.5, label:'Ein Fuß mittig auf der Platte, das Bein fast gestreckt, der andere Fuß steht am Boden'},
  {...slpF(63), hold:.3, dur:1, label:'Langsam absenken, bis das Knie etwa 90 Grad gebeugt ist'}
]};
