from pathlib import Path
p=Path('services.mac')
s=p.read_text()
a=s.index('        LD A,(OBJECT)',s.index('RUN:'))
# Replace the first load with a jump to a storage helper, preserving code size.
s=s[:a]+s[a:].replace('        LD A,(OBJECT)','        JP 0F13H\nNORMAL:',1)
fetch=s[s.index('FETCH:'):s.index('        LD (ORDINAL),BC',s.index('FETCH:'))].replace('FETCH:','FAST: ')
p.write_text(s)
Path('fast.mac').write_text('''        LD A,(PART)
        CP 128
        JR NZ,SLOW
        LD A,(MODE)
        CP 2
        JR NC,SLOW
        LD A,(OBJECT)
        LD IY,OFFSET
'''+fetch+'''        LD L,(IX+2)
        LD H,(IX+3)
        LD DE,(CUR)
        LD A,(MODE)
        OR A
        LD A,127
        JR NZ,SEND
        CALL KR
        JR DONE
SEND:   CALL KW
DONE:   RET C
        LD HL,(CUR)
        LD DE,128
        ADD HL,DE
        LD (CUR),HL
        JP ADVANCE
SLOW:   LD A,(OBJECT)
        JP NORMAL
''')
p=Path('gen.py')
s=p.read_text()
i=s.index(' assert 2048+len(data)')
p.write_text(s[:i]+''' assert not rc and len(data)==0x713 and sym['STAGE']==0xba5
 fast,_=asm('fast',values({k:sym[k] for k in 'PART MODE OBJECT OFFSET ADDRESS QUERY ORDINAL DELTA ARGS CUR ADVANCE NORMAL'.split()})+values(constants)+origin(0xf13)+Path('fast.mac').read_text(),0xf13)
 data+=fast
'''+s[i:])
