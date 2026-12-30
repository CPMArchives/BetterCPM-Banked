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
    compare = bytes.fromhex('3a221dfe') + bytes([phase, 194]) + target + bytes.fromhex('c3ae0f')
    fail = bytes.fromhex('e521') + target + bytes.fromhex('222b06e13e01c9')
    assert len(compare) == len(fail) == 11
    # Test disk only. This offline association test never invokes raw LIST.
    # Borrow the matched raw reader instead of clobbering its two helpers.
    assert v[0xfa3:0xfc2]==bytes.fromhex('217710cb5e2806cd7e0f3e53c93e02cd4206fe1dc28c0f3e02cd4206c3570f')
    v[0xfa3:0xfae] = compare
    v[0xfae:0xfb9] = fail
    v[0x62b:0x62d] = bytes.fromhex('a30f')
    def crc(data):return struct.pack('<H',binascii.crc_hqx(data,65535))
    assert crc(d[70528:70528+2432])==d[0x8028:0x802a]==d[0x1428:0x142a]
    d[70528+913:70528+915]=crc(d[0x8080:0xed80])
    d[0x8028:0x802a]=d[0x1428:0x142a]=crc(d[70528:70528+2432])
    path.write_bytes(d)
