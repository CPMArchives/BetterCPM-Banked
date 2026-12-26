from pathlib import Path
import sys
mode=sys.argv[1]
assert mode in ('implicit','null','explicit')
p=Path('dispatch.mac')
s=p.read_text()
a=s.index('        LD HL,47',s.index('API:'))
b=s.index('        LD A,D',a)
s=s[:a]+'''        LD A,(ACTIVE)
        OR A
        JR NZ,RELEASEX
'''+s[b:]
s=s.replace('        LD A,C\n        CP 12\n        JR C,GO','''        LD A,(0AA2FH)
        CP 14
        JR NC,REFUSED
        LD C,A
        CP 12
        JR C,GO''')
a=s.index('RELEASEX:')
b=s.index('REFUSED:',a)
guard='' if mode=='implicit' else '''        LD A,D
        OR E
        JR NZ,REFUSED
'''
guard+=('''        LD A,B
        CP 14
        JR NZ,REFUSED
''' if mode=='explicit' else '        LD B,14\n')
p.write_text(s[:a]+'RELEASEX:\n'+guard+'        JP DISPATCH\n'+s[b:])
p=Path('hi.mac')
s=p.read_text()
a=s.index('DIRECT:')
b=s.index('        CALL 0FD00H',a)
# Implicit negative control tries to issue an ordinary INFO through high entry.
setup={'implicit':'LD BC,00ABEH\n        LD DE,0AA00H','null':'LD BC,0A5BEH\n        LD DE,0','explicit':'LD BC,00EBEH\n        LD DE,0'}[mode]
s=s[:a]+'''DIRECT: CALL SENTINELS
        LD A,224
        OUT (115),A
        '''+setup+'\n'+s[b:]
a=s.index('        LD A,10',s.index('        LD (0CC00H),SP'))
b=s.index('        LD A,253',a)
probes=[(14,189,0)]
if mode!='implicit':
 probes.extend([(10,190,0xaa00),(14,190,1),(14,190,256),(14,190,65535)])
if mode=='explicit':
 probes.extend([(10,190,0),(255,190,0)])
s=s[:a]+'''        LD A,(0AA00H)
        LD (0CC02H),A
        XOR A
        LD (0AA00H),A
        LD A,10
        LD (0AA2FH),A
'''+''.join(f'        LD BC,{r*256+c}\n        LD DE,{d}\n        CALL DENIED\n' for r,c,d in probes)+s[b:]
s=s.replace('DENIED: LD DE,0AA00H','DENIED: NOP').replace('        CALL DIRECT\n        RET C\n        LD HL,(0CC00H)','''        CALL DIRECT
        RET C
        LD A,(0AA00H)
        OR A
        JP NZ,FAILHI
        LD A,(0AA2FH)
        CP 10
        JP NZ,FAILHI
        LD A,(0CC02H)
        LD (0AA00H),A
        LD HL,(0CC00H)''')
p.write_text(s)
print('release mode',mode,'probes',len(probes))
# Destroy the whole old workspace for the two guarded variants.
s=p.read_text()
if mode!='implicit':
 a=s.index('        LD A,(0AA00H)\n        LD (0CC02H)')
 b=s.index('        LD A,10',a)
 s=s[:a]+'''        LD HL,0AA00H
        LD DE,0CC10H
        LD BC,192
        LDIR
        LD HL,0AA00H
        LD DE,0AA01H
        LD BC,191
        LD (HL),0
        LDIR
'''+s[b:]
 s=s.replace('        LD A,(0CC02H)\n        LD (0AA00H),A','''        LD HL,0CC10H
        LD DE,0AA00H
        LD BC,192
        LDIR''')
# After checking restoration, issue the same blank release twice, once with
# the register selector and once with an inactive in-block release.
s=s.replace('        JP PE,VERIFY\n        OR A','''        JP PE,VERIFY
        LD BC,00EBEH
        LD DE,0
        CALL 0FD00H
        OR A
        JP Z,FAILHI
        LD A,14
        LD (0AA2FH),A
        LD BC,00EBEH
        LD DE,0AA00H
        CALL 0FD00H
        OR A
        JP Z,FAILHI
        LD A,254
        OUT (115),A
        OR A''')
assert 'LD A,254' in s
p.write_text(s)
