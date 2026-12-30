// Pose inspector without a browser: prints joint positions and joint angles for every key position of a 3D exercise.
// Handy while tuning a pose in tools/3d/exercises3d.js, machines3d.js, barbell3d.js, cable3d.js, dumbbell3d.js or single3d.js.
//   node tools/poses.js goblet
const fs = require('fs');
global.document = {createElementNS:() => ({setAttribute(){}, appendChild(){}})};
const src = fs.readFileSync(__dirname + '/3d/engine3d.js', 'utf8') + '\n' + fs.readFileSync(__dirname + '/3d/exercises3d.js', 'utf8') +
  '\n' + fs.readFileSync(__dirname + '/3d/machines3d.js', 'utf8') +
  '\n' + ['barbell3d.js', 'cable3d.js', 'dumbbell3d.js', 'single3d.js'].map(f => fs.readFileSync(__dirname + '/3d/' + f, 'utf8')).join('\n') +
  '\nmodule.exports = {A3, joints3, romReport, prepare, V};';
const m = {exports:{}}; new Function('module', 'require', src)(m, require);
const {A3, joints3, romReport, prepare} = m.exports;
const id = process.argv[2], def = A3[id];
if (!def){ console.log('Übungen mit 3D-Figur: ' + Object.keys(A3).join(', ')); process.exit(1); }
const prep = prepare(def);
const f = v => v.map(x => x.toFixed(0)).join(',');
prep.frames.forEach((P, i) => {
  const J = joints3(P, null), o = romReport(J);
  const keys = ['shR','elR','haR','shL','elL','haL','hpR','knR','anR','toR','hpL','knL','anL','toL','head'];
  console.log(`#${i} ${P.label}`); console.log('  ' + keys.map(k => k + ' ' + f(J[k])).join(' | '));
  console.log('  ' + Object.entries(o).filter(([k, v]) => Math.abs(v) > .05 && !/handHead/.test(k)).map(([k, v]) => k + ' ' + v.toFixed(0)).join(' '));
});
