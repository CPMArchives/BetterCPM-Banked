"""Experimental cpmsim MMS pool sizes, using private copies of verified 1.3.1 web media."""
from pathlib import Path
from tempfile import TemporaryDirectory
import binascii, struct, gzip, hashlib, sys
from check_banked_calls import assemble
from banked_mms import system_commands, module, SRC

ROOT=Path(__file__).resolve().parents[3]
D=0x20000
def entry(a,name):
    return next((i for i in range(D,D+0x4000,32) if a[i:i+12]==b'\0'+name), None)
def read(a,name):
    row=entry(a,name); assert row is not None
    return b''.join(a[D+4096*k:D+4096*(k+1)] for k in struct.unpack_from('<8H',a,row+16) if k)[:a[row+15]*128]
def put(a,name,data):
    # Delete only from disposable image; preserve unrelated entries and blocks.
    while (row:=entry(a,name)) is not None: a[row]=229
    used={k for i in range(D,D+0x4000,32) if a[i]!=229 for k in struct.unpack_from('<8H',a,i+16) if k}
    for ext,start in enumerate(range(0,len(data),32768)):
        row=next(i for i in range(D,D+0x4000,32) if a[i]==229)
        chunk=data[start:start+32768]; count=(len(chunk)+127)//128
        a[row:row+32]=bytes(32)
        a[row+1:row+12]=name
        a[row+12]=ext*2+(count>128); a[row+15]=(count-1)%128+1
        for i in range(0,len(chunk),4096):
            k=next(k for k in range(4,2000) if k not in used)
            used.add(k); struct.pack_into('<H',a,row+16+(i//4096)*2,k)
            a[D+k*4096:D+(k+1)*4096]=chunk[i:i+4096].ljust(4096,b'\0')
def transform(n):
    def change(name,s):
        s=s.replace('META EQU 15',f'META EQU {11+n}')
        if name=='resident':
            s=s.replace('LD HL,1024',f'LD HL,{n*256}')
            s=s.replace('DB 1,128,0,0,2,0','DB 1,128,'+','.join(map(str,(n*32768).to_bytes(4,'little'))))
            s=s.replace('LOCALP: LD A,B\n        CP 3',f'LOCALP: LD A,B\n        CP {n-1}')
        if name=='load':
            s=s.replace('CP 16',f'CP {12+n}').replace('LD A,15',f'LD A,{11+n}')
            s=s.replace('LD HL,1024',f'LD HL,{n*256}').replace('LD HL,8032',f'LD HL,{7936+32*(n-1)}')
            s=s.replace('DB 237,87,62,15,211,21,233,120,201',f'DB 237,87,62,{11+n},211,21,233,120,201')
            # Mark unused bitmap suffix unavailable; this is NOT a pool charge.
            if n<4:
                insert=f'        LD HL,{7936+32*n}\n        LD DE,{7937+32*n}\n        LD BC,{127-32*n}\n        LD (HL),255\n        LDIR\n'
                s=s.replace('        LD HL,7680\n',insert+'        LD HL,7680\n')
        return s
    return change
def build(output,profile,n):
    a=bytearray(gzip.decompress((ROOT/'website/live'/f'banked-1.3.1-{profile}.bin').read_bytes()))
    print('input',profile,hashlib.sha256(a).hexdigest())
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        free=n*32768-8704-128
        peak=free-256
        def guest(name,src,origin=0xc000):
            data=assemble(w,'z80asm',name,src,origin)[0]
            if origin==0xc000: data=bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data
            put(a,name.upper().ljust(8).encode()+b'COM',data)
        guest('mmsfree',(SRC/'free.mac').read_text(),256)
        if profile=='mms':
            cmd=system_commands(w,rc=False)['mmsinit.com']
            assert read(a,b'MMSINIT COM')==cmd
            assert a[12]==16
            if n<4:a[12]=12+n
            if n:
                if n<4:
                    tr=transform(n)
                    newcmd=system_commands(w,rc=False,transform=tr)['mmsinit.com']
                    put(a,b'MMSINIT COM',newcmd)
                    original=module(w,'fixed',0x5600)[0]
                    modified=module(w,'fixed',0x5600,transform=tr)[0]
                    assert len(original)==len(modified)==512
                    off=0x7f80+0x5600
                    assert a[off:off+512]==original
                    assert a[0x11711:0x11713]==struct.pack('<H',binascii.crc_hqx(a[0x8080:0xed80],65535))
                    assert a[0x1428:0x142a]==a[0x8028:0x802a]==struct.pack('<H',binascii.crc_hqx(a[0x11380:0x11d00],65535))
                    a[off:off+512]=modified
                    a[0x11711:0x11713]=struct.pack('<H',binascii.crc_hqx(a[0x8080:0xed80],65535))
                    for off in (0x1428,0x8028): a[off:off+2]=struct.pack('<H',binascii.crc_hqx(a[0x11380:0x11d00],65535))
                _,r=module(w,'resident',924,transform=transform(n))
                vals={k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR LIVING HIGHEST EDGES SESSIONX'.split()}
                vals.update(PORT=21,APP=1,META=11+n)
                prefix=''.join(f'{k} EQU {v}\n' for k,v in vals.items())
                for name in ('blocks','limits','high','lifetime','leak','abandon'):
                    s=(SRC/(name+'.mac')).read_text()
                    if name in ('high','lifetime'): s=prefix+s
                    if name=='high':
                        s=s.replace('DW 0,2,0DD80H,1,128,0', f'DW {n*32768%65536},{n*32768//65536},{free%65536},{free//65536},128,0')
                        if n==1:
                            # 33,000-byte MAP fixture cannot allocate on one bank; separately test capacity refusal.
                            s=s.replace('LD DE,LARGE\n        CALL OK','LD DE,LARGE\n        CALL TRY\n        CP 9\n        JP NZ,FAIL\n        JP AFTLARGE').replace('        LD DE,CLEAR\n        CALL OK\n        LD DE,INFOB','AFTLARGE: LD DE,CLEAR\n        CALL OK\n        LD DE,INFOB')
                    guest(name,s)
                s=(SRC/'rc/sweep.mac').read_text().replace('LD DE,3\n',f'LD DE,{peak//65536}\n',1).replace('LD DE,0BC00H',f'LD DE,{peak%65536}')
                guest('sweep',s)
                print('expected',n,n*32768,free,peak,'actual-bank-count',12+n)
    output.write_bytes(a)
    print('private image',hashlib.sha256(a).hexdigest())
if __name__=='__main__':
    if sys.argv[2]=='stock15':
        build(Path(sys.argv[1]),'mms',0)
        a=bytearray(Path(sys.argv[1]).read_bytes());assert a[12]==12;a[12]=15
        Path(sys.argv[1]).write_bytes(a)
    else:build(Path(sys.argv[1]),sys.argv[2],int(sys.argv[3]))
