"""One service per record on the same booted image, only in the CTC fixture."""
from pathlib import Path
import sys
p=Path(__file__).with_name('ctc.py')
src=p.read_text()
marker='        LD HL,SHARED'
assert src.count(marker)==1
data=(Path(sys.argv[3])/'base/romwbw-63/drivers.img').read_bytes()
assert data[32640+0x11a4:32640+0x11a9]==bytes.fromhex('cda7110e40')
# Skip the first half-record call and retain the original BC=128.
# Leave the original save/restore code and firmware call intact.
src=src.replace(marker,"""        LD HL,011A4H
        LD B,5
ONCE:   LD (HL),0
        INC HL
        DJNZ ONCE
"""+marker)
src=src.replace("for k in ((63,) if '--quick' in sys.argv else (63,62)):","for k in (63,):")
exec(compile(src,str(p),'exec'))
