"""Product identity shared by the Banked guest, release packer and live media."""
VERSION = '1.5.2'
PRODUCT = 'BetterCP/M Banked ' + VERSION


def startup_banner(linear):
    # Keep all following labels at the released platform-specific offsets.
    width = len('1.4 cpmsim linear' if linear else '1.4 HBIOS study')
    text = VERSION + (' cpmsim' if linear else ' RomWBW')
    if len(text) > width:
        raise ValueError('Banked banner exceeds the released console slot')
    return text.ljust(width)
