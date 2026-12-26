// node tools/test_journal_console.cjs LIVE_DIRECTORY SYSTEM_DISK standard|banked
// Component test only. Use the matching edition's trusted website/live sources.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const zlib = require('node:zlib');
const [live, media, profile] = process.argv.slice(2);
assert(['standard', 'banked'].includes(profile));
const standard = profile === 'standard';
const src = fs.readFileSync(live + '/console.js', 'utf8');
const renderer = src.slice(src.indexOf('function display()'), src.indexOf('function status('));

// Isolate the actual display routine from page loading, controls and timers.
const screen = {
  replaceChildren(before, cursor, after) {
    this.value = before + cursor.textContent + after;
    this.cursor = cursor.textContent;
  }
};
const document = {createElement(tag) { assert.equal(tag, 'mark'); return {}; }};
const term = Function('screen', 'document', renderer + ';return display()')(screen, document);
const Machine = Function(fs.readFileSync(live + '/journal.js', 'utf8') + ';return Machine')();
const img = new Uint8Array(fs.readFileSync(media));
let disks = [img, new Uint8Array(256256).fill(229)];
if (standard) {
  const pack = zlib.gunzipSync(fs.readFileSync(live + '/standard-1.4.1.bin'));
  let offset = 16;
  disks = Array.from({length: 4}, (_, k) => {
    const n = pack.readUInt32LE(k * 4);
    offset += n;
    return new Uint8Array(pack.subarray(offset - n, offset));
  });
  assert.equal(img.length, disks[0].length);
  disks[0] = img;
}
const machine = Machine(disks, term.emit);
const prompt = standard ? 'A0>' : 'A0 [ROOT]>';
function run(input, line = prompt) {
  machine.queue.push(...Buffer.from(input));
  let idle = false;
  for (let i = 0; i < 30000 && !idle; i++) {
    idle = machine.run(24000) && !machine.queue.length;
  }
  assert(idle && !machine.proc.halted, 'Guest failed to reach an input wait');
  term.paint(false);
  const rows = screen.value.split('\n').map(row => row.trimEnd());
  console.log(JSON.stringify([input, rows.slice(-5), screen.cursor]));
  assert.equal(rows.at(-1), line);
  assert.equal(screen.cursor, ' ');
  return rows;
}
run(standard ? '' : '\r');
for (const command of ['DIR FRED.DAT', 'TYPE FRED.DAT', 'VER']) {
  const rows = run(command + '\r');
  const start = rows.lastIndexOf(prompt + ' ' + command);
  assert(start >= 0);
  assert(rows.slice(start).every(Boolean));
  assert(rows[start + 1].includes(command === 'VER' ? 'BetterCP/M' : 'NO FILE'));
}
run('A_B', prompt + ' A_B');
run('\b', prompt + ' A_');
run('\x18');
console.log('PASS', profile);
