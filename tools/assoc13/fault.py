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
    # RomWBW installs a longer warm stub than cpmsim. Keep both the
    # comparison and one-shot return entirely outside 12D8h..12FFh.
    compare = bytes.fromhex('3a221dfe') + bytes([phase, 194]) + target + bytes.fromhex('c3f35f')
    fail = bytes.fromhex('e521') + target + bytes.fromhex('222b06e13e01c9')
    assert len(compare) == len(fail) == 11
    assert not any(v[0x5f34:0x5f40]) and not any(v[0x5ff3:0x6000])
    v[0x5f34:0x5f3f] = compare
    v[0x5ff3:0x5ffe] = fail
    v[0x62b:0x62d] = bytes.fromhex('345f')
    def crc(data):return struct.pack('<H',binascii.crc_hqx(data,65535))
    assert crc(d[70528:70528+2432])==d[0x8028:0x802a]==d[0x1428:0x142a]
    d[70528+913:70528+915]=crc(d[0x8080:0xed80])
    d[0x8028:0x802a]=d[0x1428:0x142a]=crc(d[70528:70528+2432])
    path.write_bytes(d)
