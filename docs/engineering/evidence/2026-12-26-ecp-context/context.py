from pathlib import Path
import sys,subprocess,shutil
sys.path.insert(0,'source/tools')
from build_batch import normalized
from system_layout import expand_layout
def change(name,old,new):
 p=Path(name)
 s=p.read_text()
 assert s.count(old)==1,old
 p.write_text(s.replace(old,new))
shutil.copyfile('ctx.mac','source/src/banked/ctx.mac')
change('source/tools/build_banked.py',"        self.ecp_build(g)","""        self.ecp_build(g)
        self.component('ctx', 0x4840, 0x4900, **select(self.ecp_symbols, 'CCP_LURST CCP_LREPORT'))""")
change('source/src/banked/ecp-test-core.mac','CALL CCP_LURST','CALL 04849H')
change('source/src/banked/public-bdos.mac','JP Z,04B85H','JP Z,0484CH')
change('source/src/ccp/ccp.mac','        XOR     A\n        LD      (CCP_SUBACTIVE),A\n        JR      CS_READ','        CALL 04843H\n        NOP\n        JR      CS_READ')
change('shell/hook.mac','        LD DE,LINE','        CALL 04846H\n        LD DE,LINE')
change('shell/hook.mac','EDIT:   CALL 02490H','EDIT:   CALL 04840H\n        CALL 02490H')
subprocess.run(['z80asm','-fb','-ohook.bin','hook.mac'],cwd='shell',check=True)
src=normalized(Path('source/src/utilities/submit.mac').read_text())
before='SU_SUCCESS:                             ; finish successful submission'
assert src.count(before)==1
for name,s in [('stock',src),('aware',src.replace(before,before+"""
        LD DE,3
        LD C,238
        CALL 5
        OR A
        JR Z,CTX_OK
        LD DE,CTX_MSG
        JP SU_ERROR
CTX_MSG: DB 'Script depth$'
CTX_OK:"""))]:
 Path(name+'.mac').write_text(expand_layout(s))
 subprocess.run(['z80asm','-fb','-o'+name+'.com',name+'.mac'],check=True)
