from pathlib import Path as P
f=P('run.py')
s=f.read_text()
a=s.index(' for i,old,new')
b=s.index(' a[b:b+512]',a)
s=s[:a]+''' def batch(addr):
  params=dict(BASE=addr,GET=0x40ab if rc else 0x408b,WINDOW=0xfc22 if rc else 0xff4f,WARM=0xfbe8 if rc else 0xff3c,UB_ENTRY=0x6000,UB_DMA=0x6cf0)
  src=''.join(f'{k} EQU {v}\\n' for k,v in params.items())+(Path(os.environ['REPO'])/'src/banked/batchinput.mac').read_text()
  src=src.replace("DB 2,","DB 1,")
  return assemble(w,'z80asm','xs'+str(addr),src,addr)
 old,_=batch(0x5600)
 new,labels=batch(0xc00)
 assert len(old)==len(new)==510 and a[b:b+510]==old
 assert not any(a[x+0xc00:x+0xe00])
 a[x+0xc00:x+0xdfe]=new
 for i,prev,label in [(0x2e1+rc,'ca4e56','XS_ZERO'),(0x2e6+rc,'ca0056','XS_MANAGER'),(0x4dd2-2*rc,'cd5e56','XS_LINE')]:
  assert a[x+i:x+i+3]==bytes.fromhex(prev)
  a[x+i+1:x+i+3]=struct.pack('<H',labels[label])
 print("XSUB",len(new),hex(labels["XS_MANAGER"]),hex(labels["XS_ZERO"]),hex(labels["XS_LINE"]),flush=True)
'''+s[b:]
s=s.replace(' j=directory+32',''' # Rehouse the two original files before installer guests use blocks 6 and 7.
 used={int.from_bytes(a[i+k:i+k+2],'little') for i in range(directory,off,32) if a[i]!=229 for k in range(16,32,2)}
 for num in (2,3):
  entry=directory+32*num
  dest=next(i for i in range(directory,off,32) if a[i]==229)
  block=next(i for i in range(8,2000) if i not in used)
  used.add(block)
  a[dest:dest+32]=a[entry:entry+32]
  a[dest+16:dest+18]=struct.pack('<H',block)
  start=directory+block*4096
  a[start:start+4096]=a[off+4096*num:off+4096*(num+1)]
 j=directory+32''')
s=s.replace("   run('big','PASS 64512')\n   run('mmsmix')",r"""   run('big','PASS 64512')
   def ask():
    t.type_command('submit ask')
    t.expect(r'Read back \[FROM BATCH\]',20)
    t.expect(r'Read back \[PRICE \$5\]',20)
    t.expect('Both lines returned.',20)
    t.expect(prompt,20)
    print('XSUB scripted input PASS',flush=True)
   ask()
   run('mmsmix')""").replace("   run('mmspages','MMS PASS')","   run('mmspages','MMS PASS')\n   ask()")
f.write_text(s)
