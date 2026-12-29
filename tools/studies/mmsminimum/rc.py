"""Stock 512 KiB RCZ80_std, caps on claimed disposable MD0, not smaller hardware."""
from reduced import *
from zipfile import ZipFile
from check_banked_hbios_62k import ide_header
def cap(n):
    def change(name,s):
        if name=='load':
            s=s.replace('LD HL,2048',f'LD HL,{64+n*256}')
            end='        LD HL,7680\n'
            q=128-32*n
            fill=f'        LD HL,01F00H\n        LD DE,01F01H\n        LD BC,{q-1}\n        LD (HL),255\n        LDIR\n        LD (HL),3\n'
            # HL after LDIR points to final FF byte, not the following byte.
            fill=fill.replace('LD (HL),3','INC HL\n        LD (HL),3')
            s=s.replace(end,fill+end)
        if name=='resident':
            s=s.replace('LD HL,1984',f'LD HL,{n*256}')
            s=s.replace('DB 2,128,0,0E0H,3,0','DB 2,128,'+','.join(map(str,(n*32768).to_bytes(4,'little'))))
            a=s.index('        LD HL,MBUF\n        CALL ZERO\n')
            b=s.index('        XOR A\n        LD (MP),A',a)
            s=s[:a]+'''        LD HL,MBUF
        LD DE,MBUF+1
        LD BC,127
        LD (HL),255
        LDIR
        DS 5,0
'''+s[b:]
        return s
    return change
def buildrc(zipfile,out,n):
    with ZipFile(zipfile) as z:
        name=next(x for x in z.namelist() if x.endswith('/Banked-Boot.img'))
        raw=z.read(name)
    a=bytearray(raw[:8519680])
    print('raw-input-sha',hashlib.sha256(raw).hexdigest())
    with TemporaryDirectory() as temp:
        w=Path(temp)
        def guest(name,s,origin=0xc000):
            data=assemble(w,'z80asm',name,s,origin)[0]
            if origin==0xc000:data=bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(data))+bytes.fromhex('edb0c300c0')+data
            put(a,name.upper().ljust(8).encode()+b'COM',data)
        guest('mmsfree',(SRC/'free.mac').read_text(),256)
        if n:
            old=system_commands(w,rc=True)
            for key,v in old.items():
                assert read(a,key.split('.')[0].upper().ljust(8).encode()+b'COM')[:len(v)]==v
            t=cap(n) if n<4 else None
            if t:
                cmd=system_commands(w,rc=True,transform=t)
                put(a,b'MMSINIT COM',cmd['mmsinit.com'])
            _,r=module(w,'resident',924,rc=True,transform=t)
            managed=n*32768 if t else 253952
            free=managed-8960
            peak=free-256
            vals={k:r[k] for k in 'CREATE SELECTX GRANTX REVOKE OCCUPIED BROKEN HISTORY BIND SMALLIO ERROR LIVING HIGHEST EDGES SESSIONX'.split()}
            vals.update(PORT=120,APP=52,META=49)
            prefix=''.join(f'{k} EQU {v}\n' for k,v in vals.items())
            for name in ('blocks','limits','high','lifetime','leak','abandon'):
                s=(SRC/(name+'.mac')).read_text()
                if name in ('high','lifetime'):s=prefix+s
                if name=='high':
                    s=s.replace('DW 0E000H,3,0BD00H,3,256,0',f'DW {managed%65536},{managed//65536},{free%65536},{free//65536},256,0')
                    if n==1:s=s.replace('LD DE,LARGE\n        CALL OK','LD DE,LARGE\n        CALL TRY\n        CP 9\n        JP NZ,FAIL\n        JP AFTLARGE').replace('        LD DE,CLEAR\n        CALL OK\n        LD DE,INFOB','AFTLARGE: LD DE,CLEAR\n        CALL OK\n        LD DE,INFOB')
                guest(name,s)
            s=(SRC/'rc/sweep.mac').read_text().replace('LD DE,3\n',f'LD DE,{peak//65536}\n',1).replace('LD DE,0BC00H',f'LD DE,{peak%65536}')
            guest('sweep',s)
    out.write_bytes(ide_header(a)+a)
    print('private ide',hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':buildrc(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
