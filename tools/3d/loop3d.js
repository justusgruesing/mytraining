/* ---------- exercises with a loop band (mini band) ---------- */
// The band is a closed loop, 32 cm long when it lies flat; stretched to about twice that it pulls strongly. So the two limbs it lies around
// never get more than about 65 apart. loop: [{a, b: the limbs, u: how far down (0 near the trunk, 1 at the far end)}], see Fig3.loop.
const KNEES = [{a:'thR', b:'thL', u:.84}], ANKLES = [{a:'shR', b:'shL', u:.86}], WRISTS = [{a:'faR', b:'faL', u:.84}], FISTS = [{a:'hdR', b:'hdL', u:.45}];
const clasp = (hip, t) => { const g = GOB(hip, t), sh = a => ({...a, ik:[a.ik[0] - 1, a.ik[1] + 2, a.ik[2] + hip[2]]}); return {aR:sh(g.aR), aL:sh(g.aL)}; };

// crab walk: two steps to one side and back, half squatting; the band never gets slack
const cwF = (z, r, l, up = 0) => { const hip = [103, 111 - (up ? .8 : 0), z]; return {hip, t:30, h:18, lR:{ik:[120, G - (up > 0 ? 5 : 0), r], k:[1, 0, .22], ft:FT, fy:6}, lL:{ik:[120, G - (up < 0 ? 5 : 0), l], k:[1, 0, -.22], ft:FT, fy:6}, ...clasp(hip, 30), bells:[]}; };
const cwStep = z => [
  {...cwF(z, z + 13, z - 13), hold:.12, dur:.34, label:'Halb in die Hocke, die Füße hüftbreit, das Band schon leicht gespannt'},
  {...cwF(z + 5, z + 27, z - 13, 1), hold:0, dur:.34, label:'Mit dem vorderen Fuß zur Seite, das Knie bleibt über dem Fuß'},
  {...cwF(z + 13, z + 39, z - 13), hold:.14, dur:.36, label:'Breit aufsetzen, das Band zieht beide Beine nach innen'},
  {...cwF(z + 20, z + 39, z - 1, -1), hold:0, dur:.36, label:'Den hinteren Fuß langsam nachsetzen, gegen den Zug des Bands'}];
A3.loopcrab = {theta:75, pingpong:true, steps:false, loop:ANKLES, note:'Von vorn siehst du am besten, wie das Band beim Schritt zur Seite länger wird. Dreh auf „Seite“ für die halbe Hocke.', frames:[
  ...cwStep(-26), ...cwStep(0), {...cwF(26, 39, 13), hold:.3, dur:.34, label:'Die Hüfte bleibt die ganze Zeit auf einer Höhe, dann zurück in die andere Richtung'}
]};

// duck walk: deep in the squat, short steps forward; the feet slide back under the body like on a treadmill
const DWH = [101, 147, 0], dwLeg = (x, k, lift = 0, ft = FT) => ({ik:[x, G - lift, 16*k], k:[1, -.15, .5*k], ft, fy:12});
const dwF = (r, l, y = 0) => ({hip:[DWH[0], DWH[1] + y, 0], t:27, bend:6, h:12, lR:r(1), lL:l(-1), ...clasp([DWH[0], DWH[1] + y, 0], 30), bells:[]});
const dwA = k => dwLeg(137, k), dwB = k => dwLeg(122, k), dwC = k => dwLeg(108, k, 2.5, 120), dwS = k => dwLeg(123, k, 6, 110);
A3.loopduck = {theta:35, walk:true, steps:false, loop:KNEES, note:'Dreh auf „Vorn“: Das Band liegt knapp über den Knien, und die Knie drücken bei jedem Schritt nach außen.', frames:[
  {...dwF(dwA, dwC), hold:0, dur:.32, label:'Tief in der Hocke bleiben, der Rücken lang, die Brust offen'},
  {...dwF(dwB, dwS, -1), hold:0, dur:.32, label:'Den hinteren Fuß flach nach vorn setzen, die Hüfte bleibt unten'},
  {...dwF(dwC, dwA), hold:0, dur:.32, label:'Kurze Schritte, die Knie drücken gegen das Band nach außen'},
  {...dwF(dwS, dwB, -1), hold:0, dur:.32, label:'Ruhig weitergehen, ohne zwischendurch aufzustehen'}
]};

const lsArms = {aR:arm(93, -3), aL:arm(93, -3)};
A3.loopsquat = {theta:45, loop:KNEES, note:'Dreh auf „Vorn“: Die Knie gehen über den Zehen nach außen und halten das Band auf Spannung.', frames:[
  {hip:[120, 94.6, 0], ...stand(121, 17, 14), aR:arm(176, 5), aL:arm(176, 5), bells:[], hold:.3, dur:1.1, label:'Schulterbreit stehen, das Band knapp über den Knien ist leicht gespannt'},
  {hip:[95, 140, 0], t:32, bend:4, h:14, lR:{ik:[121, G, 17], k:[1, 0, .42], ft:FT, fy:14}, lL:{ik:[121, G, -17], k:[1, 0, -.42], ft:FT, fy:14}, ...lsArms, bells:[], hold:.35, dur:1, label:'Langsam tief absitzen, die Knie nach außen gegen das Band drücken'}
]};

const lbLeg = (k, o) => ({ik:[178, GM, 11*k], k:[0, -1, o*k], ft:FT, fy:4}), lbF = (hip, t, h, o) => ({hip, t, h, lR:lbLeg(1, o), lL:lbLeg(-1, o), ...slbArms, bells:[]});
A3.loopbridge = {theta:40, mat:true, pingpong:true, loop:KNEES, note:'Dreh auf „Vorn“: Oben gehen die Knie nach außen, die Füße bleiben stehen.', frames:[
  {...lbF([140, 173, 0], 270, 272, .05), hold:.3, dur:.9, label:'Rückenlage, die Füße hüftbreit, das Band knapp über den Knien'},
  {...lbF([136.5, 153, 0], 248, 267, .05), hold:.1, dur:.6, label:'Über die Fersen die Hüfte heben, bis Rumpf und Oberschenkel eine Linie bilden'},
  {...lbF([136.5, 153, 0], 248, 267, .46), hold:.5, dur:.7, label:'Oben die Knie gegen das Band nach außen drücken und kurz halten'}
]};

// on all fours; the working leg is the right one. The knee stays bent at a right angle
const LQ = {...QUAD3, lR:{a:[180, 278], b:[0, 0], fa:48, fs:.8}, lL:{a:[180, 278], b:[0, 0], fa:48, fs:.8}};
A3.loopkick = {theta:20, angles:true, mat:{x0:18, x1:200, w:32}, loop:KNEES, note:'Dreh auf „Seite“: Der Rücken bleibt gerade, nur der Oberschenkel geht nach hinten oben.', frames:[
  {...LQ, hold:.25, dur:.9, label:'Vierfüßlerstand, das Band liegt knapp über beiden Knien'},
  {...LQ, hip:[94, 133, 0], lR:{a:[252, 348], b:[0, 0], fa:12, fs:.9}, hold:.5, dur:1.1, label:'Die Fußsohle zur Decke drücken, bis der Oberschenkel fast waagerecht ist'}
]};
A3.loophydrant = {theta:315, pitch:12, angles:true, mat:{x0:20, x1:200, w:40}, loop:KNEES, note:'Die Figur ist leicht von oben gezeigt. Dreh auf „Hinten“: Das Becken bleibt gerade, nur das Bein öffnet sich.', frames:[
  {...LQ, hold:.25, dur:.9, label:'Vierfüßlerstand, das Band liegt knapp über beiden Knien'},
  {...LQ, hip:[92, 133, -2], lR:{a:[176, 278], b:[42, 2], fa:30, fs:.8}, hold:.45, dur:1, label:'Das gebeugte Bein zur Seite heben, das Becken dreht nicht mit'}
]};

// prone leg curl: one foot holds the band on the floor, the other heel comes up
const lhA = {aR:{ik:[178, 180, 9], k:[.2, 0, 1]}, aL:{ik:[178, 180, -9], k:[.2, 0, -1]}}, LH = {hip:[112, 172, 0], t:86, h:84, ...lhA, lL:{a:[270, 270], b:[3, 2], fa:48, fs:.9}, bells:[]};
A3.loophamcurl = {theta:20, angles:true, mat:{x0:10, x1:226, w:32}, loop:ANKLES, note:'Dreh auf „Seite“: Die Hüfte bleibt auf der Matte, nur der Unterschenkel bewegt sich.', frames:[
  {...LH, lR:{a:[270, 272], b:[3, 2], fa:48, fs:.9}, hold:.25, dur:1, label:'Bauchlage, das Band um beide Knöchel, ein Fuß hält es am Boden'},
  {...LH, lR:{a:[270, 348], b:[3, 0], fa:20, fs:.9}, hold:.4, dur:1.3, label:'Die andere Ferse Richtung Po ziehen, langsam wieder ablegen'}
]};

// shoulders and back: the band lies around the wrists or is held in both fists
const lrF = b => ({hip:H0, t:0, h:0, ...stand(121, 12, 8), aR:{a:[178, 90], b:[3, b]}, aL:{a:[178, 90], b:[3, b]}, bells:[]});
A3.looprotate = {theta:60, angles:true, loop:WRISTS, note:'Dreh auf „Vorn“: Die Ellbogen bleiben an den Rippen, nur die Unterarme öffnen sich.', frames:[
  {...lrF(-14), hold:.25, dur:.8, label:'Die Ellbogen am Körper, 90 Grad gebeugt, das Band um die Handgelenke'},
  {...lrF(24), hold:.45, dur:1.1, label:'Die Unterarme nach außen drehen, die Schulterblätter ziehen leicht zusammen'}
]};
A3.loopoverhead = {theta:60, loop:WRISTS, note:'Dreh auf „Vorn“: Die Hände bleiben auf dem ganzen Weg gleich weit auseinander.', frames:[
  {hip:H0, t:0, h:0, ...stand(121, 12, 8), ...two([138.5, 36, 21], [1, 1, .15]), bells:[], hold:.3, dur:1.1, label:'Die Unterarme senkrecht vor den Schultern, die Hände drücken das Band auseinander'},
  {hip:H0, t:0, h:-3, ...stand(121, 12, 8), ...two([128, -13, 22], [.5, 0, 1]), bells:[], hold:.35, dur:1.2, label:'Die Arme nach oben strecken, das Band bleibt auf Spannung'}
]};
A3.looparcher = {theta:50, loop:FISTS, note:'Dreh auf „Vorn“ oder „Hinten“, um den Ellbogen und die Schulterblätter zu sehen.', frames:[
  {hip:H0, t:3, tw:-6, h:0, ...stand(121, 14, 10), aL:{ik:[177, 42, -6], k:[-.1, 1, -.5]}, aR:{ik:[149, 45, 6], k:[-.3, .6, 1]}, bells:[], hold:.25, dur:.9, label:'Ein Arm hält das Band gestreckt vor der Schulter, die andere Hand greift daneben'},
  {hip:H0, t:0, tw:12, h:0, ...stand(121, 14, 10), aL:{ik:[177, 42, -8], k:[-.1, 1, -.5]}, aR:{ik:[126, 45, 27], k:[-.55, .1, 1]}, bells:[], hold:.45, dur:1.1, label:'Den Ellbogen auf Schulterhöhe nach hinten ziehen wie beim Bogenschießen'}
]};
A3.looplat = {theta:65, loop:[{a:'hdR', b:'hdL', u:.45, ax:[1, 0, 0]}], note:'Dreh auf „Hinten“: Dort arbeitet der breite Rückenmuskel. Der obere Arm bleibt ruhig stehen.', frames:[
  {hip:H0, t:0, h:-2, ...stand(121, 12, 8), aL:{ik:[126, -15, -17], k:[.4, 0, -1]}, aR:{ik:[126, -14, 15], k:[.4, 0, 1]}, bells:[], hold:.25, dur:.9, label:'Beide Arme über dem Kopf, das Band in den Händen ist leicht gespannt'},
  {hip:H0, t:0, h:-2, ...stand(121, 12, 8), aL:{ik:[126, -15, -17], k:[.4, 0, -1]}, aR:{ik:[127, 24, 34], k:[-.2, 1, .8]}, bells:[], hold:.45, dur:1.1, label:'Einen Ellbogen seitlich nach unten zu den Rippen ziehen, der obere Arm hält'}
]};

// arms: one end of the loop is held still, by the thigh or by the other hand
const HKN = {hip:[120, 134, 0], lR:{ik:[164, GM, 12], k:[1, 0, .1], ft:FT}, lL:{a:[180, 278], b:[0, 0], ft:228, fs:.6}, aL:{a:[186, 168], b:[6, 4]}, bells:[]};
A3.loopbiceps = {theta:30, angles:true, mat:{x0:60, x1:200, w:32}, loop:[{a:'thR', b:'hdR', u:.72, v:.45, ax:[0, 0, 1]}], note:'Dreh auf „Seite“: Der Oberarm bleibt am Körper, nur der Unterarm hebt sich.', frames:[
  {...HKN, t:4, h:12, aR:{a:[172, 104], b:[1, -4]}, hold:.25, dur:.9, label:'Halb kniend, das Band liegt unter dem vorderen Oberschenkel, die Hand hält es'},
  {...HKN, t:0, h:6, aR:{a:[176, 32], b:[1, -4]}, hold:.35, dur:1.1, label:'Die Hand zur Schulter ziehen, oben kurz halten, langsam ablassen'}
]};
A3.looptriceps = {theta:45, loop:[{a:'hdR', b:'hdL', u:.45, ax:[0, 0, 1]}], note:'Dreh auf „Seite“: Der Oberarm bleibt am Körper, nur der Unterarm streckt sich.', frames:[
  {hip:H0, t:3, h:3, ...stand(121, 12, 8), aL:{ik:[134, 47, 12], k:[.2, 1, -.6]}, aR:{ik:[146, 67, 20], k:[-1, .6, .2]}, bells:[], hold:.25, dur:.8, label:'Eine Hand hält das Band an der Schulter fest, die andere greift darunter'},
  {hip:H0, t:3, h:3, ...stand(121, 12, 8), aL:{ik:[134, 47, 12], k:[.2, 1, -.6]}, aR:{ik:[131, 100, 21], k:[-1, .2, .2]}, bells:[], hold:.4, dur:1.1, label:'Den Unterarm nach unten strecken, der Ellbogen bleibt an den Rippen'}
]};

// on the floor: push-up with the band around the forearms, dead bug with the band around the feet, side taps in the plank
A3.looppushup = {...A3.pushup, theta:45, loop:[{a:'faR', b:'faL', u:.8}], note:'Dreh auf „Vorn“: Die Hände drücken das Band die ganze Zeit nach außen.', frames:A3.pushup.frames.map((f, i) => ({...f, label:i ? 'Unten: die Ellbogen schräg nach hinten, die Hände drücken weiter nach außen' : 'Hoher Stütz, das Band um die Unterarme ist gespannt'}))};
const ldF = (r, l) => ({...DB3, lR:{a:r, b:[0, 0], fa:8}, lL:{a:l, b:[0, 0], fa:8}});
A3.loopdeadbug = {theta:30, angles:true, mat:true, loop:[{a:'ftR', b:'ftL', u:.62}], note:'Dreh auf „Seite“: Der untere Rücken bleibt auf der Matte, auch wenn ein Bein lang wird.', frames:[
  {...ldF([0, 90], [0, 90]), hold:.3, dur:.9, label:'Rückenlage, die Knie über der Hüfte, das Band um beide Füße'},
  {...ldF([62, 78], [-8, 92]), hold:.4, dur:.9, label:'Ein Bein lang wegstrecken, das andere Knie hält dagegen'},
  {...ldF([0, 90], [0, 90]), hold:.3, dur:.9, label:'Langsam zurück zur Mitte'},
  {...ldF([-8, 92], [62, 78]), hold:.4, dur:.9, label:'Andere Seite, der Bauch bleibt fest'}
]};
const LPK = A3.pushup.frames[0], lpF = (r, l, z = 0) => ({...LPK, hip:[LPK.hip[0], LPK.hip[1], z], lR:{a:[254, 254], b:[r, r], ft:165}, lL:{a:[254, 254], b:[l, l], ft:165}});
A3.loopplank = {theta:60, pitch:10, angles:true, mat:{x0:14, x1:200, w:44}, loop:ANKLES, note:'Die Figur ist leicht von oben gezeigt. Das Becken bleibt ruhig, nur ein Fuß wandert nach außen.', frames:[
  {...lpF(1, 1), hold:.25, dur:.55, label:'Hoher Stütz, das Band um die Knöchel, der Körper eine Linie'},
  {...lpF(21, 1, -1.5), hold:.2, dur:.55, label:'Einen Fuß zur Seite tippen, das Becken bleibt ruhig'},
  {...lpF(1, 1), hold:.25, dur:.55, label:'Zurück zur Mitte, das Band bleibt auf Spannung'},
  {...lpF(1, 21, 1.5), hold:.2, dur:.55, label:'Die andere Seite'}
]};
