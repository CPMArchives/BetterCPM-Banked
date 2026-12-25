"""Confine deferred descriptor/extent writeback to a serialized owner sweep."""
from pathlib import Path as P
p=P('dispatch.mac')
s=p.read_text()
for k in 'DE':
 s=s.replace(f'{k}LOAD:  LD HL,{k}P\n        CP (HL)\n        RET Z',f'''{k}LOAD:  LD HL,{k}P
        CP (HL)
        RET Z
        PUSH AF
        CALL FLUSH{k}
        POP AF
        LD HL,{k}P''')
 s=s.replace(f'        JP NZ,{k}WRITE\n        XOR A\n        LD ({k}P),A',f'''        JP NZ,MARK{k}
        XOR A
        LD (DIRTY{k}),A
        LD ({k}P),A''')
 s=s.replace('TEMPLATE:',f'''DIRTY{k}: DB 0
MARK{k}:  LD A,(BATCH)
        OR A
        JP Z,{k}WRITE
        LD (DIRTY{k}),A
        RET
FLUSH{k}: LD A,(DIRTY{k})
        OR A
        RET Z
        XOR A
        LD (DIRTY{k}),A
        JP {k}WRITE
TEMPLATE:''')
s=s.replace('FREEALL: LD A,1','BATCH:  DB 0\nFREEALL: LD A,1\n        LD (BATCH),A')
s=s.replace('        JR NZ,ALLPG\n        OR A\n        RET','''        JR NZ,ALLPG
        XOR A
        LD (BATCH),A
        CALL FLUSHD
        JP FLUSHE''')
p.write_text(s)
