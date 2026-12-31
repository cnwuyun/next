const fs = require('fs');
const raw = fs.readFileSync(process.argv[2] || '.debug/runwf1.json', 'utf8');
const d = JSON.parse(raw.slice(raw.indexOf('{')));
const text = (d.result || d).responseText || '';
const lines = text.split(/\r?\n/).filter((l) => l.startsWith('data: '));
const events = [];
for (const l of lines) {
  try {
    events.push(JSON.parse(l.slice(6)));
  } catch (e) {
    events.push({ parseError: String(e), raw: l.slice(0, 200) });
  }
}
console.log('events', events.length);
const nodeCodes = process.argv[3] ? process.argv[3].split(',') : [];
for (const ev of events) {
  const npm = ev.nodeProgressMessage || ev;
  const type = npm.type || ev.type;
  const code = npm.nodeCode || npm.nodeName;
  if (nodeCodes.length === 0 || nodeCodes.indexOf(code) >= 0 || nodeCodes.indexOf(type) >= 0) {
    console.log('=== EVENT', type, code, 'keys=', Object.keys(ev).join(','));
    const s = JSON.stringify(ev);
    console.log(s.slice(0, 2500));
  }
}
const last = events[events.length - 1];
console.log('=== LAST', JSON.stringify(last).slice(0, 3000));
