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
    manager(disk,0x8000,70528)
    if dual: manager(disk,184*512,239*512+1408,True)
    path.write_bytes(disk)

def manager(disk,base,rec,split=False):
    # Patch both distinct core copies on dual media. The remapped
    # fallback recovery program shares its final 256 bytes.
    def crc(data):
        return struct.pack('<H',binascii.crc_hqx(data,65535))
    def recovery():
        return disk[rec:rec+2176]+disk[142*512:142*512+256] if split else disk[rec:rec+2432]
    def core():
        return disk[base+128:base+0x6d80]
    assert crc(core())==disk[rec+913:rec+915]
    assert crc(recovery())==disk[base+40:base+42]
    b=memoryview(disk)[base+0x1f80:base+0x2780]
    assert bytes(b[0x96:0x9d])==bytes.fromhex('c2c717dd7e03b7')
    assert bytes(b[0xe0:0xe3])==bytes.fromhex('cac717')
    assert b[0x83]==0x4b and b[0x93]==0x22
    overlay=Path('manager.bin').read_bytes()
    assert len(overlay)==0xdc-0x99 and overlay.count(b'\xcd\xab')==1
    b[0x99:0xdc]=overlay.replace(b'\xcd\xab',bytes(b[0xc2:0xc4]))
    b[0x83]=0x4d
    b[0x93]=0x20
    disk[rec+913:rec+915]=crc(core())
    disk[base+40:base+42]=crc(recovery())
    boot=0x629e if split else 0x1400
    assert disk[boot:boot+40]==disk[base:base+40]
    disk[boot+40:boot+42]=crc(recovery())
