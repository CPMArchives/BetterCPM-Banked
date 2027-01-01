const fs=require('node:fs'), zlib=require('node:zlib'), assert=require('node:assert/strict'), vm=require('node:vm');
const read=n=>fs.readFileSync('../preview/website/live/'+n);
for (let n of ['journal.js','romwbw.js']) vm.runInThisContext(read(n).toString());
for (let profile of ['rom','62','63','mms']) for(let encoding of ['raw','bin']){
 const raw=read('banked-1.5.2-'+profile+'.'+encoding),disk=new Uint8Array(8519680).fill(229);
 disk.set(encoding==='bin'?zlib.gunzipSync(raw):raw);
 const rom=profile==='rom';
 let out='';
 const system=(rom?RomMachine:Machine)(rom?[disk,exampleSD()]:[disk,new Uint8Array(256256).fill(229),new Uint8Array(256256).fill(229)],byte=>out+=String.fromCharCode(byte&127));
 function run(cmd){
  out='';
  for(let c of cmd+'\r') system.queue.push(c.charCodeAt(0));
  for(let i=0;i<6000;i++) if(system.run(24000)&&!system.queue.length)break;
  assert(!system.proc.halted && !system.queue.length);
  assert(!/Banked 1\.(4|5\.1)|HBIOS study/.test(out));
  return out;
 }
 const boot=run('');
 assert(boot.includes('BetterCP/M Banked 1.5.2 '+(rom?'RomWBW':'cpmsim')));
 assert(/A0:INFO[\s\S]+Banked 1\.5\.2   A0: system/.test(boot));
 for (let [cmd,marker] of [['VER','BetterCP/M Banked 1.5.2'],['VER /V','TPA available: '+(profile==='62'?'62':'63')+'K'],['TYPE BANKED.TXT','Banked 1.5.2 - '],['STAT MEM','Banked 1.5.2 Memory map'],['INFO','Banked 1.5.2   A0: system']]){
  const actual=run(cmd);
  assert(actual.includes(marker) && actual.includes('Banked 1.5.2'),cmd+' '+actual.slice(-500));
 }
 console.log('PASS',profile,encoding,'cold boot, INFO, VER, VER /V, TYPE BANKED.TXT, STAT MEM');
}
