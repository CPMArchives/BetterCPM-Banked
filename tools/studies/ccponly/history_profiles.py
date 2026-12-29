"""Boot private cpmsim copies with alternate cold constants and unchanged MCL/VAR."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import keycheck
import os

def test(root, sim, mode, choice):
    disk = bytearray((root / ('plain' if mode == 'cp' else 'enabled') /
                      ('62' if mode == 'cl' else '') / 'disks/drivea.dsk').read_bytes())
    size = (0,128,192)[choice]
    os.environ['TEST_HISTORY'] = str(size)
    cases = [('var test=Retained','')]
    # More records than fit in even the largest history.
    for i in range(13):
        value = str(i)+'X'*26
        cases.append(('echo '+value,value))
    if choice:
        cases.extend([('\x0b\x0b','11'+'X'*26),('\x0b','11'+'X'*26)])
    else:
        # No redraw is expected for disabled recall.
        cases.append(('\x0becho disabled','disabled'))
    cases.append(('echo %TEST%','Retained'))
    keycheck.CASES = cases
    with TemporaryDirectory() as td:
        image = Path(td)/'drivea.dsk'
        image.write_bytes(disk)
        return keycheck.run(image,sim,mode,None,False,True)

if __name__ == '__main__':
    root, sim, mode, choice, out = sys.argv[1:]
    result = test(Path(root), Path(sim), mode, int(choice))
    Path(out).write_text(json.dumps(result,indent=1)+'\n')
    print('PASS',mode,choice)
