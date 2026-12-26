"""Stage a private hybrid build from the explicit ownership lab and current source."""
from pathlib import Path
import sys,shutil
p=Path(sys.argv[1]).resolve()
for name in ['shell','build.py','link.py','trial.py','audit.py','run.py','stock.com','cpmsimfix.com','probe.mac','on.mac','off.mac','dma.mac']:
    if name=='shell': shutil.copytree(p/name,name)
    else: shutil.copyfile(p/name,'aware.com' if name=='cpmsimfix.com' else name)
Path('inputs').symlink_to(p/'inputs')
for file in ['src/banked/'+n+'.mac' for n in ['console','files','public-bdos','ecp-test-core','ecp-test-reply','ctx']]+['src/ccp/ccp.mac','tools/build_banked.py','tools/build_banked_commands.py']:
    shutil.copyfile(p/'source'/file,Path('source')/file)
def edit(path,a,b):
    f=Path(path)
    s=f.read_text()
    assert s.count(a)==1,a
    f.write_text(s.replace(a,b))
edit('build.py',"'rc2014')","'rc2014',mms=True)")
ctx='source/src/banked/ctx.mac'
edit(ctx,'        LD (LEVEL),A\n        RET\nACQUIRE','        LD (LEVEL),A\n        LD (EXPECTED),A\n        RET\nACQUIRE')
edit(ctx,'        INC (HL)\n        XOR A','        INC (HL)\n        LD A,255\n        LD (EXPECTED),A\n        XOR A')
edit(ctx,'LEVEL:  DB 0','LEVEL:  DB 0\nEXPECTED: DB 0')
edit('source/src/ccp/ccp.mac','        LD      A,(LY_FCB+15)\n        OR      A\n        JR      Z,CS_DROP','        CALL 01BA8H\n        OR      A\n        JR      Z,CS_DROP')
edit('source/tools/build_banked.py',"        self.component('ctx', 0x4840, 0x4900, **select(self.ecp_symbols, 'CCP_LURST CCP_LREPORT'))","""        context=self.component('ctx', 0x4840, 0x4900, **select(self.ecp_symbols, 'CCP_LURST CCP_LREPORT'))
        self.component('observe', 0x1ba8, 0x1c00, **select(context, 'EXPECTED LEFT LEVEL'))""")
shutil.copyfile(Path(__file__).with_name('observe.mac'),'source/src/banked/observe.mac')
# Restore normal command buffers for the Phase F startup guard.
ccp=Path('source/src/ccp/ccp.mac')
s=ccp.read_text()
# Recreate the buffer declaration before staging the standard MMS transform.
ccp.write_text(s[:s.index('CCP_BUFFER EQU')]+'''; unused CCP_BUFFER byte omitted
CCP_COUNT: DB 0
CCP_DATA:
        DS 254,0
'''+s[s.index('CCP_MCL:'):])
edit('source/tools/build_banked.py',"        self.place('shell-line', 0x1d00, 0x1e00, bytes([127])+bytes(255))","")
edit('source/tools/build_banked.py',"'path-bridge', 0x1b00, 0x1c00","'path-bridge', 0x1b00, 0x1ba8")
edit('source/tools/build_banked_commands.py','        self.ecp_symbols = dict(labels)',"""        assert labels['CCP_DATA']==0x3cf8 and labels['CCP_COUNT']==0x3cf7
        assert labels['CS_ERROR']==0x1fb8
        self.ecp_symbols = dict(labels)""")
# The relocated call target is left in place. Carry denotes a typed sibling.
edit('source/src/ccp/ccp.mac','        CALL PW_BASE+9\n        RET C','        CALL PW_BASE+9\n        NOP')
edit('source/src/ccp/ccp.mac','        CALL    CCP_HINIT\n        XOR     A\n        LD      (CCP_COUNT),A','        JP 04EC1H\n        XOR     A\n        LD      (CCP_COUNT),A')
with Path('source/src/banked/session.inc').open('a') as f:
    f.write("""
        JR NC,HYEDITOR
        CALL 0484FH
        SCF
        RET
HYEDITOR: CALL 04840H
        CALL 02490H
        JP 01F6FH
""")
