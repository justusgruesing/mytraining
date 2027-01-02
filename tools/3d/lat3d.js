/* ---------- the broad back muscle at home ---------- */
// Straight-arm pulldown with the band over the top of a door: the arms stay almost straight and swing down to the thighs
const DTOP = [212, -33, 0], doorLeaf = [slab([[215, -40], [220, -40], [220, 187], [215, 187]], 30, 'm-fr', {dz:-10}), {a:[212, -35, -6], b:[212, -35, 6], r:3}];
A3.bandpullover = {theta:325, angles:true, band:[[DTOP, 'haR'], [DTOP, 'haL']], props:doorLeaf, note:'Dreh auf „Seite“: Dann siehst du den Bogen der gestreckten Arme, von schräg oben bis an die Oberschenkel.', frames:[
  {hip:[97, 98, 0], t:30, h:22, ...stand(104, 14, 8), ...arms(50, 60, 3), bells:[], hold:.3, dur:1, label:'Leicht vorgebeugt, die Arme lang schräg nach oben, das Band zieht schon'},
  {hip:[97, 98, 0], t:24, h:16, ...stand(104, 14, 8), ...arms(186, 176, 3), bells:[], hold:.5, dur:1.6, label:'Mit langen Armen im Bogen an die Oberschenkel ziehen, kurz halten, langsam zurück'}
]};

// one arm, the band taken double: twice the pull, and the arm can go all the way up. The knee of the working side is on the floor
const LTOP = [172, -33, 14], twin = k => J => off(mid(J.haR, J.fiR), 0, 0, 2.2*k), l1F = (o, a) => ({hip:[104, 134, 0], lL:{ik:[148, GM, -12], k:[1, 0, -.1], ft:FT}, lR:{a:[180, 278], b:[0, 0], ft:228, fs:.6}, aL:{ik:[143, 128, -13], k:[-.3, 1, -.6]}, aR:a, bells:[], ...o});
A3.bandlat1 = {theta:322, angles:true, mat:{x0:44, x1:172, w:32}, band:[[off(LTOP, 0, 0, 3), twin(1)], [off(LTOP, 0, 0, -3), twin(-1)]], props:[slab([[175.5, -40], [180, -40], [180, 187], [175.5, 187]], 30, 'm-fr', {dz:-10}), {a:[172, -35, 8], b:[172, -35, 20], r:3}], note:'Das Band liegt doppelt, deshalb zieht es doppelt so stark. Dreh auf „Seite“: Dann siehst du, wie weit der Arm nach oben geht.', frames:[
  {...l1F({t:10, h:6, lean:-3}, {a:[24, 24], b:[1, 1]}), hold:.3, dur:1, label:'Der Arm ist ganz lang nach oben, die Schulter darf mit hochgehen: Dehnung an der Seite des Rückens'},
  {...l1F({t:1, h:0, lean:2}, {a:[190, 44], b:[8, -2]}), hold:.5, dur:1.5, label:'Den Ellbogen nach unten in die hintere Hosentasche ziehen, kurz halten, langsam zurück'}
]};

// row under a table: the body is one line from the heels to the shoulders and turns around the heels; d is its angle to the floor
const TBA = [206, 180.5], tbF = (d, o) => { const c = Math.cos(d*D2R), s = Math.sin(d*D2R); return {hip:[TBA[0] - 87*c, TBA[1] - 87*s, 0], t:270 + d, h:276 + d, lR:{a:[90 + d, 90 + d], b:[0, 0], ft:14}, lL:{a:[90 + d, 90 + d], b:[0, 0], ft:14}, aR:{ik:[80, 105, 21], k:[.6, .8, .45]}, aL:{ik:[80, 105, -21], k:[.6, .8, -.45]}, bells:[], ...o}; };
A3.tablerow = {theta:25, props:[{box:[78, 226, 100, 105, -42, 42], dz:-14}, ...[[86, 90], [216, 220]].flatMap(([a, b]) => [[34, 38], [-38, -34]].map(([p, q]) => ({box:[a, b, 105, 188.2, p, q]})))], note:'Dreh auf „Seite“: Der Körper bleibt von den Fersen bis zu den Schultern eine gerade Linie.', frames:[
  {...tbF(5.2), hold:.3, dur:1, label:'Unter dem Tisch liegen, die Kante schulterbreit greifen, der Körper ist gespannt und schwebt knapp über dem Boden'},
  {...tbF(23.4), hold:.45, dur:1.4, label:'Die Brust zur Tischkante ziehen, die Ellbogen eng am Körper, langsam ablassen'}
]};

// floor pulldown: the hands stay where they are, the body slides forward on a towel
const fpF = (x, o) => ({hip:[x, 172.5, 0], t:89, h:82, lR:{a:[270, 270], b:[1, 1], ft:185, fs:.5}, lL:{a:[270, 270], b:[1, 1], ft:185, fs:.5}, aR:{ik:[206, 180, 28], k:[-1, -.35, .5]}, aL:{ik:[206, 180, -28], k:[-1, -.35, -.5]}, bells:[], ...o});
A3.floorpull = {theta:30, props:[{a:J => [J.hip[0] - 12, 184.6, 0], b:J => [J.sc[0] - 4, 184.6, 0], r:2.6, cls:'m-pa', dz:-4}], note:'Dreh auf „Seite“: Die Hände bleiben am Platz, der Körper rutscht nach vorn und wieder zurück.', frames:[
  {...fpF(93), hold:.3, dur:1, label:'Bauchlage auf dem Handtuch, die Arme lang nach vorn, die Handflächen fest am Boden'},
  {...fpF(147), hold:.4, dur:1.5, label:'Den Körper nach vorn ziehen, bis die Hände neben den Schultern sind, dann langsam zurückschieben'}
]};
