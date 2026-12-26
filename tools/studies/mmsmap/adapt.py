from pathlib import Path
import sys
rc=sys.argv[1]=='rc'
def sub(name,a,b):
 p=Path(name)
 s=p.read_text()
 assert a in s,a
 p.write_text(s.replace(a,b,1))
sub('gate.mac','        POP BC','POST:   POP BC')
sub('size.py','    return assemble',"""    src=src.replace('        ADD HL,BC\\n        POP DE\\n        POP BC\\n        OR A', '        ADD HL,BC\\n'+Path('../limit.mac').read_text().replace('; @mask@','AND 127' if rc else '')+'        POP DE\\n        POP AF\\n        OR A')
    return assemble""")
sub('gen.py',"constants['GLEN']=len(code)","constants['GLEN']=len(code)\n constants['POST']=g['POST']")
d=Path('../map.mac').read_text()
selector=Path('../rcselect.mac' if rc else '../cpselect.mac').read_text().rstrip()
d=d.replace('; @select@',selector).replace('; @mask@','        AND 127' if rc else '')
d=d.replace('; @restore@','LD A,53\n        OUT (121),A' if rc else '')
Path('dispatch.mac').write_text(d)
if sys.argv[1]=='dma':
 sub('services.mac','0F13H','0FABH')
 sub('gen.py','0x713','0x7ab')
 sub('gen.py','0xf13','0xfab')
elif not rc:
 sub('cp.mac','0F40H','0FC5H')
 sub('gen.py','0x740','0x7c5')
 sub('gen.py','0xf40','0xfc5')
 sub('gen.py','0x740','0x7c5')
 Path('prep.mac').write_text(Path('../prep.mac').read_text())
sub('gen.py'," p=client('install'",''' high,_=asm('high',values({k:packet+sym[k]-sym['OWNER'] for k in labels})+values(dict(GATE=gate,EDGE=16383 if rc else 32767,FAILCHAR=0xc300))+origin(0xc000)+Path('../high.mac').read_text(),0xc000)
 probe=Path('../probe.mac').read_text().replace('HIGHSIZE',str(len(high)))+''.join('        DB '+','.join(map(str,high[i:i+12]))+'\\n' for i in range(0,len(high),12))+'HIGHEND:\\n'
 probe=probe.replace('CALL 0C000H\\n        JP C,BAD','CALL 0C000H\\n        JR NC,CLEAR\\n        LD A,(0C300H)\\n        LD (FAILED+8),A\\n        JP BAD\\nCLEAR:')
 print("high",len(high),flush=True)
 p=client('install' ''')
sub('gen.py','Path("pages.mac").read_text()', 'Path("pages.mac").read_text()+probe')
