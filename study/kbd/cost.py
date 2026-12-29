"""Count executed instructions in the repository Z80 fixture, excluding device and existing vectors."""
import sys,re
from pathlib import Path
sys.path.insert(0,'../../tools')
import test_bios
# Add the missing INC L to a private copy. Carry is unaffected.
source=Path(test_bios.__file__).read_text().replace('if op == 0x00:', 'if op == 0x2c: self.l=(self.l+1)&255; self.z=self.l==0\n            elif op == 0x00:',1)
ns=dict(vars(test_bios))
exec(source,ns)
Z80=ns['Z80']
folder=Path(sys.argv[1])
s=(folder/'filter.lst').read_text()
sym={m[2]:int(m[1],16) for m in re.finditer(r'^([0-9a-fA-F]{4}) .{27}(\w+)(?::|\s+EQU\s)',s,re.M)}
code=(folder/'filter.bin').read_bytes()
cpu=Z80(b'')
for i in [0x5800,0x77b0]:
    cpu.mem[i:i+80 if i>0x6000 else i+128]=code[i-0x5800:i-0x5800+(80 if i>0x6000 else 128)]
cpu.mem[3]=1
cpu.mem[0x74a0:0x74ff]=bytes(range(32,127))
cpu.mem[0x74fe]=128
cpu.mem[0x7eb0:0x7eb4]=b'\3ver'
cpu.mem[sym['MODE']]=1
timing={0xcd:17,0x3a:13,0xe6:7,0x3d:4,0xc9:10,0xc2:10,0xb7:4,0xca:10,0x3e:7,0xe5:11,0xfe:7,0x21:10,0xcb:12,0xc6:7,0x6f:4,0x26:7,0x7e:7,0xe1:10,0x2c:4,0x18:12,0x32:13,0x22:16,0x2a:16,0xc3:10,0xaf:4}
def trace(frame,event,arg):
    if event=='line' and frame.f_code is Z80.run.__code__ and frame.f_lineno==71:
        a=cpu.pc
        if a not in [sym['OLDST'],sym['OLDST']+1,sym['OLDIN'],sym['OLDIN']+2,65535]:
            op=cpu.mem[a]
            cycles=(11 if not cpu.z else 5) if op==192 else (12 if {32:not cpu.z,40:cpu.z,56:cpu.carry,48:not cpu.carry}[op] else 7) if op in [32,40,56,48] else timing[op]
            log.append((a,cycles,cpu.sp-(2 if op==0xcd else 0)))
    return trace
for title,reg,raw in [('idle','STATUS',0),('plain','INPUT',106),('trigger','INPUT',126),('ready','STATUS',0),('next','INPUT',0),('last','INPUT',0),('disabled','STATUS',0)]:
    if title=='disabled':cpu.mem[sym['MODE']]=0
    cpu.mem[sym['OLDIN']:sym['OLDIN']+3]=bytes([62,raw,201])
    cpu.mem[sym['OLDST']:sym['OLDST']+2]=bytes([175,201])
    log=[]
    sys.settrace(trace)
    try:cpu.run(sym.get("STUB"+reg,sym[reg]))
    finally:sys.settrace(None)
    assert cpu.a==dict(idle=0,plain=106,trigger=118,ready=255,next=101,last=114,disabled=0)[title]
    print(title,cpu.a,sum(x[1] for x in log),0xdffe-min(x[2] for x in log),len(log))

# Independent routing and byte-transparency controls. OLDIN modeled at the
# post-mask boundary. Real firmware can collapse more inputs.
for route in [0,2,3,1]:
    cpu.mem[3]=route
    cpu.mem[sym['MODE']]=int(route!=1)
    for n in range(128):
        cpu.mem[sym['OLDIN']+1]=n
        cpu.run(sym['INPUT'])
        assert cpu.a==n
    print('route',route,'unchanged 128 bytes', 'disabled' if route==1 else 'non-CRT')
cpu.mem[sym['MODE']]=1
cpu.mem[sym['OLDIN']+1]=126
cpu.run(sym['INPUT'])
assert cpu.a==118
for n in range(256):
    cpu.run(sym['STATUS'])
    assert cpu.a==255 and cpu.mem[sym['LEFT']]==2
if 'BREAKST' in sym:
    cpu.run(sym['BREAKST'])
    assert cpu.a==0
print('256 polls preserved both waiting bytes')
for name in ['OLDW','OLDA']:
    cpu.mem[sym[name]]=201
    cpu.mem[sym['LEFT']]=2
    cpu.run(sym['WARM' if name=='OLDW' else 'ABORT'])
    assert not cpu.mem[sym['LEFT']]
    print(name,'cancelled')
