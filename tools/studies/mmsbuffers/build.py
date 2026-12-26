from pathlib import Path as P
import sys
root=P(__file__).resolve().parent
rc=sys.argv[1]=='rc'
p=P('dispatch.mac')
s=p.read_text()
# Packet pointer for READ/WRITE only. Keep the other study clients unchanged.
s=s.replace('        PUSH BC\n        LD HL,WINDOW',"""        CALL PRECHECK
        JP C,ENDCALL
        PUSH BC
        LD HL,WINDOW""",1).replace('        LD HL,0AA00H','PACKET: LD HL,0AA00H',1)
s=s.replace('        LD HL,0AA30H','KEYA:   LD HL,0AA30H',1)
s=s.replace('MEASURE: LD HL,(0AA30H)','MEASURE:\nKEYB:   LD HL,(0AA30H)').replace('        LD HL,(0AA32H)','KEYC:   LD HL,(0AA32H)',1)
s=s.replace('        LD HL,(0AA30H)','KEYD:   LD HL,(0AA30H)',1).replace('        LD HL,(0AA32H)','KEYE:   LD HL,(0AA32H)',1)
s=s[:s.index('USERIO:')]+(root/'user.mac').read_text()+s[s.index('FILL:   LD A,2'):]
s=s[:s.index('NOHIGH:')]+(root/'chunk.mac').read_text()+s[s.index('REPEATB:'):]
s=s.replace('CHUNK:  LD (MODE),A','CHUNK:  OR 4\n        LD (MODE),A')
s=s.replace('JR IOLOOP','JP IOLOOP')
s='BRIDGE EQU '+('0FE93H' if rc else '0FF4FH')+'\nTHRESH EQU '+('080H' if rc else '090H')+'\n'+s
p.write_text(s)
p=P('mixsrc.mac')
s=p.read_text().replace('LD HL,0BFFFH\n        LD (BUF)','LD HL,0FCFFH\n        LD (BUF)')
p.write_text(s)
# Relocate packet setup and the low-memory transfer template to the unused
# space immediately below DATA0. This remains inside the combined reservation.
p=P('dispatch.mac')
s=p.read_text()
# On failure restore the app directly before copying any workspace.
s=s.replace('        ; @app@\n        POP AF','''        POP AF
ENDCALL:PUSH AF
        ; @app@
        POP AF''',1)
p.write_text(s)
m=(root/'move.mac').read_text().replace('; @dual@','INC A\n        OUT (121),A' if rc else '')
P('prefix.mac').write_text((root/'packet.mac').read_text()+m.replace('; @system@','LD A,51\n        OUT (121),A' if rc else '')+'        DS 0400H-$,0\n')
p=P('gen.py')
s=p.read_text().replace(" data,sym=asm('resident',values(constants)+origin(0x400)+library+dispatch+'        DB 0',0x400)", """ constants['RESTBANK']=g['BACK']
 data,sym=asm('resident',values(constants)+origin(0x3b0)+Path('prefix.mac').read_text()+library+dispatch+'        DB 0',0x3b0)
 assert sym['ENDMOVE']-sym['MOVER']<=(30 if rc else 22)
 assert sym['DATA0']==1024
 fdf=Path('fdf.bin').read_bytes()
 assert fdf[412:]==bytes([165])*100
 Path('fdf.bin').write_bytes(fdf[:-80]+data[:80])
 data=data[80:]
 print('prefix',sym['ENDMOVE']-944,'bridge',sym['ENDMOVE']-sym['MOVER'],flush=True)""")
p.write_text(s)
p=P('run.py')
s=p.read_text()
if sys.argv[2]=='quick':
 s=s[:s.index('  for n in range(2):')]+"""  run('mmsmix')
  run('mmsdrain')
  run('q5check','MMS PASS')
  run('big','PASS 64512')
  print('PASS quick',tag,flush=True)
"""+s[s.rindex(' finally:'):]
p.write_text(s)
