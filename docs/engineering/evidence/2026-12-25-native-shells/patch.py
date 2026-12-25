import binascii,struct
from pathlib import Path
def install(path):
    disk=bytearray(path.read_bytes())
    dual=disk[61833:61837]==b'BCP1' and disk[61824+8702:61824+8704]==bytes.fromhex('0d94')
    if dual:
        offset=239*512
        backup=disk[61824:135*512]+disk[offset:offset+1408]
        assert not binascii.crc_hqx(backup,65535)
        assert backup[0x1ef6:0x1ff6]==b'\x7f'+bytes(255)
    c=memoryview(disk)[61824:61824+8704]
    assert not binascii.crc_hqx(c,65535) and bytes(c[9:13])==b'BCP1'
    assert bytes(c[0x168:0x16f])==bytes.fromhex('cd0917d8cd9024')
    assert bytes(c[0x1ef6:0x1ff6])==b'\x7f'+bytes(255)
    # Reviewed absolute LD operands in 1.1, including RAW+7 for PROMPT.
    moved=[]
    for i in range(1,0x1ef6):
        a=int.from_bytes(c[i:i+2],'little')
        if a in (0x3cf7,0x3cf8,0x3d77,0x3d7e) and c[i-1] in (0x11,0x21,0x32,0x3a):
            struct.pack_into('<H',c,i,a-0x3cf6+0x1d00)
            moved.append(i)
    print('relocated',len(moved),flush=True)
    assert bytes(c[0x4d:0x4f])==b'\x77\x1f'
    c[0x4d:0x4f]=b'\x81\xff' # RAW minus CCPBASE for PW_BIND
    hook=Path('hook.bin').read_bytes()
    system=disk[0x7f80:0x8480]
    if system[0x3c2:0x3c7]==bytes.fromhex('b7ed42281e'):
        for old,new in [('ed4bc103','ed4bc003'),('ed4bc903','ed4bc803'),('cdea04','cde904')]:
            assert hook.count(bytes.fromhex(old))==1
            hook=hook.replace(bytes.fromhex(old),bytes.fromhex(new))
    assert len(hook)<=256
    c[0x16c:0x16f]=bytes.fromhex('c3f63c')
    c[0x1ef6:0x1ef6+len(hook)]=hook
    c[-2:]=struct.pack('>H',binascii.crc_hqx(c[:-2],65535))
    assert len(moved)==93 and not binascii.crc_hqx(c,65535)
    if dual:
        backup[:-1408]=c[:-1408]
        backup[0x1ef6:0x1ef6+len(hook)]=hook
        backup[-2:]=struct.pack('>H',binascii.crc_hqx(backup[:-2],65535))
        assert not binascii.crc_hqx(backup,65535)
        disk[offset:offset+1408]=backup[-1408:]
    path.write_bytes(disk)
