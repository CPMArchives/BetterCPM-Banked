from reduced import *
def buildstub(out,control):
    a=bytearray(control.read_bytes())
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        path=Path(__file__).resolve().parent
        code,_=assemble(w,'z80asm','stub',(path/'stub.mac').read_text(),0x5604)
        assert len(code)<=501
        orig=module(w,'fixed',0x5600)[0]
        p=0x7f80+0x5600
        assert a[p:p+512]==orig
        a[p:p+512]=(bytes.fromhex('21002ec9')+code).ljust(505,b'\0')+orig[-7:]
        # Static dispatch for an explicitly selected no-pool profile.
        p=0x7f80+0x13e8
        assert a[p:p+5]==bytes.fromhex('0e26c30060')
        a[p:p+3]=bytes.fromhex('c30456')
        # Disable the startup guard, so no installer/recovery file is needed.
        p=0x7f80+0x12d8
        assert a[p:p+9]==bytes.fromhex('21f83c22811ec3001e')
        a[p+1:p+3]=bytes.fromhex('fc1e')
        assert a[0x11711:0x11713]==struct.pack('<H',binascii.crc_hqx(control.read_bytes()[0x8080:0xed80],65535))
        a[0x11711:0x11713]=struct.pack('<H',binascii.crc_hqx(a[0x8080:0xed80],65535))
        for p in (0x1428,0x8028):a[p:p+2]=struct.pack('<H',binascii.crc_hqx(a[0x11380:0x11d00],65535))
        row=entry(a,b'MMSINIT COM')
        assert row is not None;a[row]=229
        def guest(name,s,origin):
            d=assemble(w,'z80asm',name,s,origin)[0]
            if origin==0xc000:d=bytes.fromhex('f3210f011100c001')+struct.pack('<H',len(d))+bytes.fromhex('edb0c300c0')+d
            put(a,name.upper().ljust(8).encode()+b'COM',d)
        guest('zero',(path/'zero.mac').read_text(),0xc000)
        guest('blocks',(SRC/'blocks.mac').read_text(),0xc000)
        guest('all180',(ROOT/'tools/studies/mms180/all.mac').read_text(),256)
        print('stub linked bytes',len(code)+4+7,'dispatch bytes 3, existing 512-byte slot')
    out.write_bytes(a)
if __name__=='__main__':buildstub(Path(sys.argv[1]),Path(sys.argv[2]))
