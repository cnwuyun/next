const fs = require('fs');
const raw = fs.readFileSync(process.argv[2] || '.debug/runwf1.json', 'utf8');
const start = raw.indexOf('{');
const d = JSON.parse(raw.slice(start));
const r = d.result || d;
console.log('result keys', Object.keys(r));
for (const k of Object.keys(r)) {
  const v = r[k];
  const t = Array.isArray(v) ? 'array[' + v.length + ']' : typeof v;
  console.log(' -', k, t, t === 'object' ? JSON.stringify(v).slice(0, 200) : (t === 'array' ? (v[0] && typeof v[0] === 'object' ? Object.keys(v[0]).join(',') : '') : String(v).slice(0, 120)));
}
