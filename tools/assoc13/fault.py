import binascii,struct
def instrument(path,phase):
    d=bytearray(path.read_bytes())
    v=memoryview(d)[0x7f80:]
    assert v[0x62a]==195
    target=bytes(v[0x62b:0x62d])
    # Intercept only the first BIOS WRITE in the selected queue phase.
    # DQUEUE follows the two saved DU bytes in the active overlay.
    assert v[0x3760:0x3765]==bytes.fromhex('3e0132221d')
    # Private fixture only. Restore WRITE before returning the one failure.
    # End before the MMS warm stub, with no separate latch in BIOS storage.
    stub = (bytes.fromhex('3a221dfe') + bytes([phase, 194]) + target +
            bytes.fromhex('e521') + target + bytes.fromhex('222b06e13e01c9'))
    assert len(stub) == 19 and not any(v[0x12e1:0x12f4])
    v[0x12e1:0x12f4] = stub
    v[0x62b:0x62d] = bytes.fromhex('e112')
    def crc(data):return struct.pack('<H',binascii.crc_hqx(data,65535))
    assert crc(d[70528:70528+2432])==d[0x8028:0x802a]==d[0x1428:0x142a]
    d[70528+913:70528+915]=crc(d[0x8080:0xed80])
    d[0x8028:0x802a]=d[0x1428:0x142a]=crc(d[70528:70528+2432])
    path.write_bytes(d)
