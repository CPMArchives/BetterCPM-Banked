"""Instruction-level fixture check only. Assumes the proposed bank wiring."""
import json,sys
from pathlib import Path

def run(code,n,trial=None):
    pages=[bytearray(32768) for _ in range(n)]
    pages[0][0x5000:0x5000+len(code)]=code
    video=bytearray(3072)
    mode,ext=3,0
    pc=0x5000
    a=b=c=sp=hl=de=0
    zero=False
    if trial:
        start,end,stack,mover=trial
        # Synthetic caller and guard. No operating system or BIOS is present.
        mode=0x67
        sp=stack
        pc=0xff4f
        pages[1][0x7f4f:0x7f5e]=mover
        pages[2 if stack<32768 else 1][stack%32768:stack%32768+2]=bytes([0x45,0x23])
        a,hl,de,c=7,start,0xfd00,128
        pages[0][:]=bytes(range(256))*128
        pages[1][:end-32768]=bytes(range(256))*((end-32768)//256)
        before=[bytes(page) for page in pages]
        if start+128>end:
            return 'reject' if before==pages else 'corruption'

    def cell(addr):
        if mode&3==2 and addr>=0xf400:
            return video,addr-0xf400
        if addr>=32768:
            return pages[1],addr-32768
        index=0 if mode&0x60==0 else 2+ext+((mode>>4)&1)
        return pages[index],addr
    def read(addr):
        page,i=cell(addr)
        return page[i]
    def write(addr,value):
        page,i=cell(addr)
        page[i]=value
    def fetch():
        nonlocal pc
        v=read(pc)
        pc+=1
        return v
    def word():
        return fetch()+256*fetch()
    for step in range(5000):
        if trial and pc==0x2345:
            assert mode==0x67 and sp==stack+2
            expected=bytearray(before[1])
            expected[0x7d00:0x7d80]=(before[0]+before[1])[start:start+128]
            before[1]=bytes(expected)
            assert pages==before
            return 'copied'
        op=fetch()
        if op==0xf3: continue
        elif op==0x21: hl=word()
        elif op==0x11: de=word()
        elif op==1: c,b=fetch(),fetch()
        elif op==0xed:
            assert fetch()==0xb0
            for _ in range(b*256+c):
                write(de,read(hl))
                hl+=1
                de+=1
            b=c=0
        elif op==0xc3: pc=word()
        elif op==0x31: sp=word()
        elif op==0xaf: a,zero=0,True
        elif op==0xd3:
            port=fetch()
            if port==0x84: mode=a
            elif port==0x90: ext=a if n>4 else 0
            else: assert port in (0xe0,0xe4) and a==0
        elif op==0x3e: a=fetch()
        elif op==0x32: write(word(),a)
        elif op==0x3a: a=read(word())
        elif op==6: b=fetch()
        elif op==0xcd:
            dst=word()
            sp-=2
            write(sp,pc&255)
            write(sp+1,pc>>8)
            pc=dst
        elif op==0xc9:
            pc=read(sp)+256*read(sp+1)
            sp+=2
        elif op==0x70: write(hl,b)
        elif op==0x23: hl+=1
        elif op==0x7e: a=read(hl)
        elif op==0x78: a=b
        elif op==0x2f: a^=255
        elif op==0xb8: zero=a==b
        elif op==0xfe: zero=a==fetch()
        elif op==0xd6: a=(a-fetch())&255; zero=a==0
        elif op==0xe6: a&=fetch();zero=a==0
        elif op==0x4f: c=a
        elif op==0xcb:
            assert fetch()==0x41
            zero=not c&1
        elif op==0xeb: de,hl=hl,de
        elif op in (0x10,0x18,0x20,0x28):
            delta=(fetch()+128)%256-128
            if op==0x18 and delta==-2: return bytes(video[1024:1032]).decode()
            if op==0x10: b=(b-1)&255
            if {0x10:b,0x18:True,0x20:not zero,0x28:zero}[op]: pc+=delta
        else: raise AssertionError((hex(pc-1),hex(op)))
    raise AssertionError('fixture did not finish')

root=Path(sys.argv[1])
for case in json.loads((root/'results.json').read_text()):
    name=case['case']
    out=run((root/name/'map.bin').read_bytes(),4 if name.startswith('128') else 32)
    print(name,out)
    assert out==('MAP FAIL' if 'duplicate' in name else 'MAP PASS')

mover=(root/'kernel.bin').read_bytes()[0x30:0x3f]
for banks in (4,32):
    for end in (0xfd00,0xf900):
        for stack in (0x7100,0xff90):
            for start in (0x200,0x7fc0,0x8200,end-128,end-127):
                result=run(b'',banks,(start,end,stack,mover))
                assert result==('reject' if start==end-127 else 'copied')
        print('synthetic',banks,'banks',hex(end),'8 copies, 2 host guard refusals')
