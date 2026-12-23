// Node 22+. Exercise the website scripts with local responses and a minimal DOM.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';

const read = name => readFileSync(new URL('../website/'+name, import.meta.url));
const elements = new Map();
const element = () => ({
  querySelectorAll:()=>[], focus(){}, showModal(){this.open=true;},
  replaceChildren(...parts){this.textContent=parts.map(p=>p.textContent ?? p).join('');}
});
for (const [,id] of read('index.html').toString().matchAll(/id="([^"]+)"/g))
  elements.set(id,element());
const get = id => elements.get(id);

for (const compressed of [true,false]) {
  let ticks=0;
  const requested = [];
  const context = {
    Response, crypto, DecompressionStream:compressed ? DecompressionStream : undefined,
    performance:{now:()=>{if (++ticks>10000) throw Error("CPU timeout"); return 0;}}, clearTimeout, setTimeout, confirm:()=>true,
    fetch:path=>{requested.push(path);return new Response(read(path));},
    document:{getElementById:get,createElement:element,head:{append(script){
      context.Machine = Function(read(script.src.split('?')[0])+';return Machine')();
      script.onload();
    }}}
  };
  context.window=context;
  runInNewContext(read('live/console.js').toString(),context);
  const text = () => get('live-screen').textContent;
  function check(expected) {
    assert.ok(text().includes(expected),expected+' missing in '+text().slice(-400));
  }
  async function boot(id,profile) {
    get(id).onclick();
    for (let i=0;i<500 && get('live-state').textContent==='Loading…';i++)
      await new Promise(resolve=>setTimeout(resolve,10));
    check('Banked 1.1');
    assert.ok(get('live-state').textContent.includes(profile+' KiB TPA'));
    assert.equal(requested.at(-1),'live/banked-1.1-'+profile+(compressed?'.bin':'.raw'));
  }
  function run(line,expected) {
    const keys=get('live-keys');
    ticks=0;
    const before=text().length;
    keys.onpaste({preventDefault(){},clipboardData:{getData:()=>line}});
    if (expected) assert.ok(text().slice(text().length < before ? 0 : before-3).includes(expected),
      line+' expected '+expected+' in '+text().slice(-380));
  }
  for (const profile of [63,62]) {
    await boot(profile===63?'try-live':'live-switch',profile);
    const big=profile===63?'PASS 64512 through FCFFh':'62 KiB COM passed';
    run('BIG\r',big);
    run('RSX LIST\r','TPA available: '+profile+'K');
    run('STAT MEM /PAUSE\r','-- More --');
    run(' ',profile*1024+' bytes');
    run('HELP STAT\r','Choice');
    run('Q','[ROOT]>');
    run('SUBMIT ASK\r','Both lines returned');
    run('MOUNT B: WORK\r','Mount refused');
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('DIR B:\r','241K FREE');
    run('PIP B:=A:BANKED.TXT\r','[ROOT]>');
    run('MOUNT B: /U\r','Image offline');
    run('MOUNT B: WORK.DSK /RO\r','mounted read-only');
    run('PIP B:COPY.TXT=A:BANKED.TXT\r','R/O');
    run('TYPE B:BANKED.TXT\r','BetterCP/M Banked 1.1');
    run('DUP /VERIFY B:\r','All sectors readable');
    run('CONFIG /SET M RAM\r','Drive changed');
    run('PIP M:=A:BIG.COM[OV]\r','[ROOT]>');
    run('M:BIG\r',big);
    get('live-recovery').onclick();
    check('[V]erify');
    run('V','Checks passed');
    run('B','[ROOT]>');
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('DIR B:\r','BANKED   TXT');
    run('EXIT\r');
    assert.match(get('live-state').textContent,/Halted/);
    await boot('live-reset',profile);
    run('MOUNT B: WORK.DSK\r','mounted read/write');
    run('DIR B:\r','241K FREE');
    console.log('PASS',profile,compressed?'gzip':'E5 padding');
  }
}
