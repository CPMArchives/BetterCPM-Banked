// Run with the Journal core and a fresh array of Uint8Array disks in 'disks'.
var report = (() => {
  let output = '';
  const vm = Machine(disks, byte => output += String.fromCharCode(byte & 127));
  const run = (cmd,expected,enter=true) => {
    output = '';
    vm.queue.push(...Array.from(cmd+(enter?'\r':''), c => c.charCodeAt(0)));
    for (let i=0; i<600 && !vm.proc.halted; i++) if (vm.run(100000) && !vm.queue.length) break;
    if (!output.includes(expected)) throw Error(cmd+' expected '+expected+': '+output.slice(-250));
  };
  run('', 'A0 [ROOT]>');
  run('DIR','71 FILES, 662K TOTAL, 74K FREE');
  run('TYPE BANKED.TXT','Banked 1.0.3');
  run('STAT LOG','Checks passed');
  if (vm.stats.split !== 32768 || vm.ports[20] !== 3) throw Error('Wrong memory profile');
  run('VER','Banked 1.0.3');
  run('RSX LIST','TPA available: 62K');
  run('CONFIG /SHOW','800 KiB');
  run('STAT MEM /PAUSE','-- More --');
  run(' ','63488 bytes',false);
  run('STAT MEM /PAUSE','-- More --');
  run('Q','A0 [ROOT]>',false);
  run('DIR /WHEREIS A[-]:FDB*.*','A0:FDB.COM');
  run('NDR /LOAD A0:WORK.NDR','set loaded');
  run('PATH A0: LAB: DEV: TOOLS:', 'TOOLS');
  run('LAB:', 'B1 [LAB]>');
  run('HELP STAT','Banked storage and memory');
  run('Q','B1 [LAB]>',false);
  run('FDB','Entries: 108');
  run('D','catalogue ID');
  run('MMF017','Format details/compare');
  run('Q','Entries: 108');
  run('Q','B1 [LAB]>');
  run('A0:','A0>');
  run('SUBMIT ASK','Both lines returned');
  run('TIME',String(new Date().getFullYear()));
  run('H0:', 'H0>');
  run('PIP NOTES.TXT=A0:DASM.TXT','H0>');
  run('DIR NOTES.TXT','NOTES');
  for (const topic of 'ADMTST ANSITST BYE COLD COMPARE CONFIG COPY CPX CR CRCKSUM DASM DDT DEV DIR DLINK DSYM DUMP DUP ED ENV ERA EXIT FDB HELP INFO LINK LZH MD5SUM MONITOR MOUNT NDR NOAH PATCH PATH PIP R REN RSX SEARCH SQ STAT SUBMIT SYSGEN TED TIME TYPE UNCR UNLZH USQ VER VT52TST W XSUB ZSM4'.split(' ')) {
    run('HELP '+topic, topic+' - ');
    run('Q','H0>',false);
  }
  run('EXIT','EXIT ');
  if (!vm.proc.halted) throw Error('Not halted');
  return JSON.stringify(vm.stats);
})();
