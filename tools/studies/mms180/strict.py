"""Move the complete selector into space released by removing the cached-search hint."""
from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
rc=sys.argv[1]=='rc'
target=0x57c3 if rc else 0x57d7
p=P('core.mac')
s=p.read_text().replace('MATCH:  LD (HINT+1),HL\n        CALL FETCH','MATCH:  CALL FETCH')
a=s.index('        PUSH BC\n        PUSH HL\nHINT:')
s=s[:a]+'        LD HL,START\n'+s[s.index('LOOK:   PUSH BC',a):]
handler=(root/'pub.mac').read_text().split('PATCH:')[1].split('PUBEND:')[0]
# size.py materializes the kernel starting again at LIMIT, so insert there.
p.write_text(s)
p=P('size.py')
s=p.read_text().replace('    return assemble(', "    src=src.replace('LIMIT:',"+repr("DISCOVER:"+handler+"        NOP\nLIMIT:")+")\n    return assemble(")
p.write_text(s)
p=P('gen.py')
s=p.read_text()
i=s.index('  publisher=f')
j=s.index('  text=values(',i)
pub="""PUBLISH:LD A,{system}
        OUT ({port}),A
        LD HL,%d
        LD (013E9H),HL
        LD A,0C3H
        LD (013E8H),A
        LD A,{app}
        OUT ({port}),A
        RET
PUBEND:"""%target
s=s[:i]+'  publisher=f'+repr(pub)+" if name=='install' else ''\n"+s[j:]
p.write_text(s)
p=P('run.py')
s=p.read_text().replace(' assert len(m)<=512',f""" assert m[{target-0x5600}:][:24]==bytes.fromhex('feb4200f21adb2197cb52007214d4d110001c90e26c30060')
 assert len(m)=={492 if rc else 512}""")
p.write_text(s)
