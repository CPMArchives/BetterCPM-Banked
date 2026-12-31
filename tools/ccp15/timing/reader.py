"""Compare paired 1.5 and 1.5.1 RomWBW ordinary command and CPX windows."""
from pathlib import Path
import sys
from check import parse

if not __debug__:
    raise SystemExit('Assertions required')
if sys.argv[1] == 'extra':
    from extended import measure
    measure(*(Path(x).resolve() for x in sys.argv[2:]),
            commands=('dir /ver','push','pop','epush','epop','dir /ver'))
else:
    folder = Path(sys.argv[1])
    for ext, count in [('gap',17),('extra',6)]:
        control, trial = [parse(folder/f'{name}.{ext}') for name in ('old','new')]
        assert len(control) == len(trial) == count
        for old,new in zip(control,trial):
            assert old[:2] == new[:2], (old,new)
            print(old[0], 'cycles', old[2], new[2], 'gap', old[3], new[3])
