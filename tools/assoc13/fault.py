import binascii,struct
def instrument(path,phase):
    d=bytearray(path.read_bytes())
    v=memoryview(d)[0x7f80:]
    assert v[0x62a]==195
    target=bytes(v[0x62b:0x62d])
    # Intercept only the first BIOS WRITE in the selected queue phase.
    # DQUEUE follows the two saved DU bytes in the active overlay.
    assert v[0x3760:0x3765]==bytes.fromhex('3e0132221d')
    stub=bytes.fromhex('3a221dfe')+bytes([phase,194])+target+bytes.fromhex('3ae007b7c2')+target+bytes.fromhex('3e0132e007c9')
    assert not any(v[0x7c8:0x7e1]) and len(stub)<24
    v[0x7c8:0x7c8+len(stub)]=stub
    v[0x62b:0x62d]=bytes.fromhex('c807')
    def crc(data):return struct.pack('<H',binascii.crc_hqx(data,65535))
    assert crc(d[70528:70528+2432])==d[0x8028:0x802a]==d[0x1428:0x142a]
    d[70528+913:70528+915]=crc(d[0x8080:0xed80])
    d[0x8028:0x802a]=d[0x1428:0x142a]=crc(d[70528:70528+2432])
    path.write_bytes(d)
