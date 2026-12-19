// Run with the Journal core and a fresh array of Uint8Array disks in 'disks'.
var report = (() => {
  let output = '';
  const vm = Machine(disks, byte => output += String.fromCharCode(byte & 127));
  const run = (cmd,expected) => {
    output = '';
    vm.queue.push(...Array.from(cmd+'\r', c => c.charCodeAt(0)));
    for (let i=0; i<600 && !vm.proc.halted; i++) if (vm.run(100000) && !vm.queue.length) break;
    if (!output.includes(expected)) throw Error(cmd+' expected '+expected+': '+output.slice(-250));
  };
  run('', 'Try B1:WHO');
  if (vm.stats.split !== 32768 || vm.ports[20] !== 3) throw Error('Wrong memory profile');
  run('VER','Banked 1.0.2');
  run('RSX LIST','TPA available: 62K');
  run('CONFIG /SHOW','800 KiB');
  run('B1:WHO','From B1, user 31');
  run('STAT MEM','63488 bytes');
  run('BIG','62 KiB COM passed');
  run('DIR G0:*.COM','ADMTST');
  run('SUBMIT ASK','Both lines returned');
  run('TIME',String(new Date().getFullYear()));
  run('H0:', 'H0>');
  run('PIP NOTES.TXT=E0:DASM.TXT','H0>');
  run('DIR NOTES.TXT','NOTES');
  run('EXIT','EXIT ');
  if (!vm.proc.halted) throw Error('Not halted');
  return JSON.stringify(vm.stats);
})();
