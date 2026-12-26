from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
parent=root.parent/'mmsbuffers'
src=(parent/'probe.py').read_text().replace("(root/'probe.mac').read_text()","instrument(name)").replace("root/'extra.mac'","parent/'extra.mac'")
def instrument(name):
 v=240 if name=='low' else 152
 m=60 if sys.argv[1]=='rc' else 3
 s=(parent/'probe.mac').read_text().replace('        LD SP,TOP',f'''        LD SP,TOP
        LD A,I
        LD (OLDI),A
        LD HL,{256*v}
        LD DE,{256*v+1}
        LD BC,256
        LD (HL),{v+1}
        LDIR
        LD HL,ISR
        LD DE,{257*(v+1)}
        LD BC,ISREND-ISR
        LDIR
        LD A,{v}
        LD I,A
        IM 2''')
 s=s.replace('IO:     LD DE,PACK',f'''        JR IO
OLDI:   DB 0
ISR:    PUSH AF
        LD A,188
        OUT (115),A
        POP AF
        EI
        RETI
ISREND:
IO:     LD A,93
        LD (PACK+63),A
        LD (PACK+192),A
        LD DE,PACK
        PUSH IX
        LD HL,DISPATCH
        EI
        LD A,{m}
        CALL GATE+3
        DI
        POP IX
        PUSH AF
        LD A,(PACK+63)
        CP 93
        JP NZ,FAIL
        LD A,(PACK+192)
        CP 93
        JP NZ,FAIL
        POP AF
        RET''')
 return s.replace('EXIT:   LD A,202','''EXIT:   DI
        IM 1
        LD A,(OLDI)
        LD I,A
        LD A,202''')
exec(compile(src,str(parent/'probe.py'),'exec'))
