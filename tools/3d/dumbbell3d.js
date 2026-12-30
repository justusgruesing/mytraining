/* ---------- dumbbells ---------- */
// The handle runs through the middle of the hand, at a right angle to the forearm; ref(J, s, k) says roughly where its outer end
// points (k: 1 right, -1 left). The heads grow with the weight and carry it as a number.
// size of a round gym dumbbell: 10 kg about 13 cm across, 40 kg about 20 cm
const dbR = kg => Math.min(12, 3.2 + 1.1*Math.sqrt(kg)), dbL = kg => Math.min(9, 3.6 + kg*.13), DBT = ['#5C646D', '#474E56', '#6E7680'];
const alongX = () => [1, 0, 0], alongZ = (J, s, k) => [0, 0, k];
alongZ.level = true;   // when pressing, the wrists keep the dumbbells close to level
const fore = (J, s) => V.norm(V.sub(J['ha' + s], J['el' + s]));
const neutral = (J, s) => V.cross(fore(J, s), [0, 0, 1]);   // palms facing each other, the handle stays in the plane of the arm
// palms turn up while the arm bends: from alongX to alongZ
const supinate = (J, s, k) => { const q = clamp((Math.acos(clamp(fore(J, s)[1], -1, 1))/D2R - 32)/55, 0, 1); return [1 - q, 0, k*q]; };
const dumbbell = (s, ref) => {
  const k = s === 'R' ? 1 : -1, ax = J => { const r = ref(J, s, k), o = ortho(r, fore(J, s)); return ref.level ? V.norm(V.lerp(r, o, .5)) : o; }, at = d => (J, kg) => V.add(midHand(s)(J), ax(J), typeof d === 'function' ? d(kg) : d);
  return [...bars(1, at(-7), at(7), {r:1.7}), ...[-1, 1].map(e => ({cyl:[at(6*e), at(kg => (6 + dbL(kg))*e)], r:dbR, tint:() => DBT, bar:true, num:kg => String(kg).replace('.', ',')}))];
};
const pairDB = ref => [...dumbbell('R', ref), ...dumbbell('L', ref)];
const hangDB = (x, z = 29) => hang(x, z);

A3.dbbench = {theta:35, pingpong:true, props:[...flatBench(24, 106), ...pairDB(alongZ)], frames:[
  {hip:BPH, t:270, h:270, ...bpLegs, ...two([46, 74.5, 16], [.3, 1, 1]), bells:[], hold:.3, dur:.65, label:'Die Arme gestreckt über den Schultern, Schulterblätter zusammen'},
  {hip:BPH, t:270, h:270, ...bpLegs, ...two([52, 93, 36], [.3, 1, .4]), bells:[], hold:0, dur:.6, label:'Auf dem ganzen Weg stehen die Ellbogen unter den Hanteln'},
  {hip:BPH, t:270, h:270, ...bpLegs, ...two([60, 118, 41], [.3, 1, .7]), bells:[], hold:.25, dur:.9, label:'Neben die Brust ablassen, die Unterarme bleiben senkrecht'}
]};
const DIH = [104, 147, 0], diLegs = {lR:{ik:[152, G, 16], k:[1, -1, .15], ft:FT, fy:10}, lL:{ik:[152, G, -16], k:[1, -1, -.15], ft:FT, fy:10}};
A3.dbincline = {theta:35, pingpong:true, props:[backrest(DIH, -55, 2, 74, 12), slab([[92, 157], [122, 155], [122.6, 161], [92.6, 163]], 13), rod([106, 164, 0], [106, 186, 0], 3, 'm-fr', {dz:-4}), rod([62, 134, 0], [62, 186, 0], 3, 'm-fr', {dz:-6}), rod([62, 186, 0], [106, 186, 0], 2.4, 'm-fr', {dz:-6}), ...pairDB(alongZ)], frames:[
  {hip:DIH, t:-55, h:-50, ...diLegs, ...two([64, 54.5, 16], [.3, 1, 1]), bells:[], hold:.3, dur:.65, label:'Lehne schräg, die Hanteln über der oberen Brust'},
  {hip:DIH, t:-55, h:-50, ...diLegs, ...two([70.5, 73.5, 36], [.3, 1, .4]), bells:[], hold:0, dur:.6, label:'Auf dem ganzen Weg stehen die Ellbogen unter den Hanteln'},
  {hip:DIH, t:-55, h:-50, ...diLegs, ...two([79, 98, 41], [.3, 1, .7]), bells:[], hold:.25, dur:.9, label:'Neben die obere Brust ablassen, die Unterarme bleiben senkrecht'}
]};
const flyDB = o => { const c = Math.cos(o*D2R), s = Math.sin(o*D2R); return two([49, 134 - 57*c, 18 + 57*s], [.15, s, c]); };
A3.dbfly = {theta:55, pingpong:true, props:[...flatBench(24, 106), ...pairDB(alongX)], note:'Von vorn siehst du den Bogen der Arme am besten.', frames:[
  {hip:BPH, t:270, h:270, ...bpLegs, ...flyDB(-4), bells:[], hold:.3, dur:.8, label:'Die Hanteln über der Brust, die Handflächen zueinander'},
  {hip:BPH, t:270, h:270, ...bpLegs, ...flyDB(38), bells:[], hold:0, dur:.8, label:'In einem weiten Bogen öffnen, der Ellbogenwinkel bleibt gleich'},
  {hip:BPH, t:270, h:270, ...bpLegs, ...flyDB(78), bells:[], hold:.3, dur:.9, label:'Bis du die Dehnung in der Brust spürst, dann zurück'}
]};
A3.dbpress = {theta:35, pingpong:true, props:[...seat(80, 114), backrest(CPH, -5), ...pairDB(alongZ)], frames:[
  {hip:CPH, t:-5, h:-2, ...sitLegs(143), ...two([107, 75, 39], [.25, 1, .3]), bells:[], hold:.3, dur:.6, label:'Die Hanteln neben den Schultern, die Ellbogen unter den Händen'},
  {hip:CPH, t:-5, h:-3, ...sitLegs(143), ...two([105, 49, 36], [.3, 1, .4]), bells:[], hold:0, dur:.6, label:'Senkrecht nach oben, die Ellbogen bleiben unter den Hanteln'},
  {hip:CPH, t:-5, h:-4, ...sitLegs(143), ...two([100, 23, 17], [.3, .4, 1]), bells:[], hold:.35, dur:1.3, label:'Nach oben drücken, bis die Arme fast gestreckt sind'}
]};
A3.dblateral = {theta:60, angles:true, props:pairDB(alongX), note:'Von vorn siehst du die Bewegung am besten.', frames:[
  {hip:[120, 94.6, 0], t:2, h:1, ...stand(120, 12, 10), ...arms(180, 170, 10, 9), bells:[], hold:.3, dur:1, label:'Aufrecht, die Hanteln neben den Oberschenkeln'},
  {hip:[120, 94.6, 0], t:2, h:1, ...stand(120, 12, 10), ...arms(172, 150, 80, 76), bells:[], hold:.35, dur:1.5, label:'Seitlich bis auf Schulterhöhe heben, die Ellbogen führen'}
]};
A3.dbreverse = {theta:60, angles:true, props:pairDB(alongX), note:'Dreh auf „Vorn“ oder „Hinten“: Dann siehst du, wie weit sich die Arme öffnen.', frames:[
  {hip:[99, 106, 0], t:66, h:54, ...stand(121, 14, 8), ...arms(178, 174, -2, -4), bells:[], hold:.3, dur:1, label:'Weit vorgebeugt, die Hanteln hängen unter den Schultern'},
  {hip:[99, 106, 0], t:66, h:54, ...stand(121, 14, 8), ...arms(178, 160, 76, 72), bells:[], hold:.4, dur:1.5, label:'Zur Seite öffnen, bis die Oberarme auf Schulterhöhe sind'}
]};
const DRH = [98, 96, 0], drBase = {hip:DRH, t:72, h:62, lR:{ik:[102, G, 28], k:[1, 0, .1], ft:FT, fy:8}, lL:{a:[178, 273], b:[0, 0], fa:38, fs:.8}, aL:{ik:[152, 137, -18], k:[-.4, 0, -1]}, bells:[]};
A3.dbrow = {theta:35, props:[...flatBench(40, 172, 146, 13), ...dumbbell('R', alongX)], frames:[
  {...drBase, aR:{ik:[149, 137.5, 28], k:[-.8, 0, .6]}, hold:.3, dur:.9, label:'Knie und Hand auf der Bank, der Rücken gerade, der Arm hängt lang'},
  {...drBase, aR:{ik:[123, 101, 26], k:[-1, -.25, .3]}, hold:.4, dur:1.3, label:'Zur Hüfte ziehen, der Ellbogen bleibt nah am Körper'}
]};
A3.dbcurl = {theta:35, angles:true, props:pairDB(supinate), note:'Beim Beugen drehen die Handflächen nach oben. Lässt du sie zueinander zeigen, ist es der Hammercurl.', frames:[
  {hip:[118, 94.6, 0], t:0, h:0, ...stand(119, 13, 10), ...arms(181, 172, 10, 9), bells:[], hold:.3, dur:.9, label:'Aufrecht, die Arme lang neben dem Körper, die Handflächen nach innen'},
  {hip:[118, 94.6, 0], t:0, h:0, ...stand(119, 13, 10), ...arms(175, 36, 8, 4), bells:[], hold:.35, dur:1.3, label:'Beugen und dabei die Handflächen nach oben drehen'}
]};
A3.dbskull = {theta:35, angles:true, props:[...flatBench(24, 106), ...pairDB(neutral)], frames:[
  {hip:BPH, t:270, h:270, ...bpLegs, ...arms(-8, -4, 2), bells:[], hold:.3, dur:1.1, label:'Die Arme gestreckt über den Schultern, die Handflächen zueinander'},
  {hip:BPH, t:270, h:270, ...bpLegs, ...arms(-12, -112, 4), bells:[], hold:.3, dur:1, label:'Nur die Unterarme neben den Kopf senken, die Oberarme bleiben stehen'}
]};
const dbSplit = (hip, t) => ({hip, t, h:t*.6, lR:{ik:[136, G, 11], k:[1, 0, .1], ft:FT, fy:6}, lL:{ik:[54, 140.5, -11], k:[.2, 1, 0], fa:40, fs:.8}, bells:[]});
A3.dbsplit = {theta:35, props:[...flatBench(16, 72, 146, 18), ...pairDB(alongX)], frames:[
  {...dbSplit([112, 100, 0], 8), ...hangDB(119), hold:.3, dur:1.3, label:'Der hintere Fuß liegt auf der Bank, das Gewicht auf dem vorderen Bein'},
  {...dbSplit([100, 130, 0], 15), ...hangDB(113), hold:.25, dur:1, label:'Senkrecht absenken, bis das hintere Knie fast den Boden berührt'}
]};
A3.dbrdl = {theta:35, pingpong:true, props:pairDB(alongX), frames:[
  {hip:[120, 94.6, 0], t:0, h:0, ...stand(121, 12, 8), ...hangDB(121), bells:[], hold:.3, dur:.8, label:'Aufrecht, die Hanteln neben den Oberschenkeln'},
  {hip:[100.2, 101.5, 0], t:38.7, h:31, ...stand(121, 12, 8), ...hangDB(130), bells:[], hold:0, dur:.7, label:'Die Hüfte nach hinten schieben, die Hanteln bleiben nah an den Beinen'},
  {hip:[91.5, 107.6, 0], t:66, h:55, ...stand(121, 12, 8), ...hangDB(134), bells:[], hold:.3, dur:.7, label:'Bis kurz unter die Knie, bis es hinten im Oberschenkel zieht'}
]};
