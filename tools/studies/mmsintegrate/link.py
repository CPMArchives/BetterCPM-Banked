from pathlib import Path as P
import sys
d=P(__file__).resolve().parent
rc=sys.argv[1]=='rc'
m=(d/'map.mac').read_text().replace('; @page@','''AND 127
        ADD A,E
        JP C,INVALID
        CP 128
        CCF''' if rc else 'ADD A,E')
m=m.replace('; @select@','''LD A,L
        ADD A,A
        LD A,H
        RLA
        PUSH AF
        LD A,118
        JR NC,LOWPAGE
        INC A
LOWPAGE: LD (POST+1),A
        POP AF
        LD (SELECTOR),A
        LD A,0D3H
        LD (POST),A
        LD A,0C9H
        LD (POST+2),A
        LD A,L
        AND 127''' if rc else '''LD DE,018D3H
        LD (POST),DE
        LD A,H
        LD (SELECTOR),A
        LD A,0C9H
        LD (POST+2),A
        LD A,L''')
# During controlled WBOOT the transient area may be overwritten.
x=(d/'../mmsexit/exit.mac').read_text().replace('WINDOW+128','0B000H').replace('WINDOW+96','0AF80H').replace('WINDOW+97','0AF81H').replace('LD BC,31','LD BC,127').replace('LD B,32','LD B,128').replace('CP 32','CP 128').replace('        CALL VALIDID\n        JR C,STOPX','').replace('        CALL FREEALL','        CALL FREEALL\n        JR C,STOPX\n        CALL FLUSHM')
f=P('dispatch.mac')
s=f.read_text().replace('        CP 15\n        JR NC,INVALID','        CP 15\n        JP Z,OPEN\n        JR NC,INVALID').replace('ERROR,ERROR,QUERY,ERROR','FILL,COPY,QUERY,RESIZE').replace('LOCKED EQU INVALID','')
a=s.index('READ:');b=s.index('        LD E,C\n        LD D,B\n        LD HL,(OFFSET)',a)
s=s[:a].replace('; Probe one byte at a 24-bit logical offset. Resolve offset from tail.','')+(d/'ranges.mac').read_text()+'''FETCHR: CALL FINDU
        RET C
        LD B,H
        LD C,L
        LD DE,XBUF
        JP RREC
FINDU:  CALL NORMAL
        RET C
        CALL MEASURE
'''+s[b:]
s=s[:s.index('        LD B,H',s.index('INRUN:'))]+'        OR A\n        RET\n'+s[s.index('DIRTYD:'):]
f.write_text(s.replace('TEMPLATE:',m+x+'TEMPLATE:'))
f=P('gen.py')
s=f.read_text().replace('0x800','0x400').replace('2048','1024').replace('0xbb8','0xfb8').replace('0800H','0400H').replace('0xa100','0xc000').replace('0A100H','0C000H')
s=s.replace(" print('history'", " print('end before prep',hex(sym['TEMPLATE']+len(code)), 'dispatch',hex(sym['DISPATCH']),flush=True)\n print('history'")
s=s.replace('PREDICT OWNERS','PREDICT OWNERS MAP UNMAP').replace(' return p,q,r',""" z=client('mix',guest('mixsrc'))
 print('mix',len(z),'high client',len(Path('high.mac').read_text().splitlines()),'lines',flush=True)
 return p,q,r,z""")
f.write_text(s.replace('   rows=[','   print("high bytes",len(high),flush=True)\n   rows=['))
P('hi.mac').write_text((d/'high.mac').read_text())
P('mixsrc.mac').write_text((d/'mix.mac').read_text())
f=P('run.py')
s=f.read_text().replace('from check_banked_large_usb import sample','').replace("  sample(w/'disks/images','Z80HDB')",'').replace('p,q,r=','p,q,r,z=').replace('len(p)<=4096','4096<len(p)<=8192').replace(' a[off:off+len(p)]=p',""" assert a[directory+97:directory+108]==b'ASK     SUB' and a[directory+112:directory+128]==bytes([7])+bytes(15)
 a[directory+18]=7
 a[off:off+4096]=p[:4096]
 a[off+12288:off+12288+len(p)-4096]=p[4096:]
 j=directory+96
 assert len(z)<=4096
 used={int.from_bytes(a[i+k:i+k+2],'little') for i in range(directory,off,32) if a[i]!=229 for k in range(16,32,2)}
 block=next(i for i in range(8,2000) if i not in used)
 a[j:j+12]=b'\\0MMSMIX  COM'
 a[j+15]=(len(z)+127)//128
 a[j+16:j+18]=struct.pack('<H',block)
 pos=directory+block*4096
 a[pos:pos+len(z)]=z""").replace("   run('q5check','MMS PASS')\n   run('big'", """   run('mmsmix')
   assert b'MMS FAIL' not in t.data
   run('q5check','MMS PASS')
   run('big'""")
if sys.argv[2]=='regression':
 for name in ['edge.mac','bench.mac']:
  page=P(name)
  page.write_text('        LD HL,1\n        LD (LENGTH),HL\n        LD HL,0B000H\n        LD (BUF),HL\n'+page.read_text())
 s=s.replace("   run('mmsmix')","")

else:
 e=P('edge.mac')
 body=e.read_text()
 for tag in [242,244,246]:
  body=body.replace('        CALL FREEALL',f'''        LD A,{tag}
        OUT (115),A
        CALL CLEANUP
        LD A,{tag+1}
        OUT (115),A''',1)
 e.write_text(body.replace('CALL CLEANUP','CALL FREEALL'))
f.write_text(s)
# Claims include private serial consumption on two successful replacements.
# Interrupted ownership change. DRAIN arms the test, TRANSFER latches
# the request before ISSUE, the return boundary performs cleanup.
f=P('dispatch.mac')
s=f.read_text().replace('        JP Z,OPEN\n        JR NC,INVALID','''        JP Z,OPEN
        CP 17
        JR Z,TESTEXIT
        CP 15
        JR NC,INVALID''').replace('        CALL INVOKE\n        JR RESTORE','''DOINVOKE: CALL INVOKE
        PUSH AF
        LD A,(PENDING)
        CP 2
        JP Z,FINEXIT
        XOR A
        LD (PENDING),A
        POP AF
        JR RESTORE
TESTEXIT: LD HL,DRAIN
        JR DOINVOKE''')
s=s.replace('        LD (IY+0),A\n        JP ISSUE','''        LD (IY+0),A
        LD A,(PENDING)
        OR A
        JP Z,ISSUE
        INC A
        LD (PENDING),A
        JP ISSUE''')
s=s.replace('ENTRYX: LD HL,RECOVER',(d/'pending.mac').read_text()+'''FINEXIT: XOR A
        LD (PENDING),A
        LD HL,(0FD07H)
        LD (OLDX),HL
        LD A,1
        LD (ACTIVE),A
ENTRYTO: JP RECOVER
ENTRYX: LD HL,RECOVER''')
assert 'JP Z,FINEXIT' in s and 'JP Z,ISSUE\n        INC A' in s
if sys.argv[2]=='single':s=s.replace('60438,65535','60427,65535')
f.write_text(s)
if sys.argv[2]=='single':
 f=P('bench.mac')
 f.write_text((d/'after.mac').read_text()+f.read_text())
 P('drain.mac').write_text((d/'drain.mac').read_text())
 f=P('gen.py')
 f.write_text(f.read_text().replace(' return p,q,r,z',""" extra=client('pendingtest',guest('drain'))
 print('drain',len(extra),flush=True)
 return p,q,r,z,extra"""))
 f=P('run.py')
 f.write_text(f.read_text().replace('p,q,r,z=','p,q,r,z,extra=').replace(' a[pos:pos+len(z)]=z',''' a[pos:pos+len(z)]=z
 assert len(extra)<=4096
 j=next(i for i in range(directory,off,32) if a[i]==229)
 block=next(i for i in range(block+1,2000) if i not in used)
 a[j:j+32]=bytes(32)
 a[j+1:j+12]=b'MMSDRAINCOM'
 a[j+15]=(len(extra)+127)//128
 a[j+16:j+18]=struct.pack('<H',block)
 pos=directory+block*4096
 a[pos:pos+len(extra)]=extra''').replace("   run('mmsmix')","   run('mmsmix')\n   run('mmsdrain')"))
