"""Replace only DISK.FDB on private, already-built Banked disks."""
import argparse
import binascii
from dataclasses import replace
from pathlib import Path
import shutil
import os
import tempfile

from check_banked_hbios_62k import volume_fdb, check, SIZE, catalogue
from check_banked_linear import session
from check_banked_usb import boot
from check_banked_large_usb import sample
from fdf_v1 import serialize, read_fdb


def variant(original):
    forms = [d.format for d in read_fdb(original).descriptors]
    # Same byte count as the original, with a different ID, description
    # and sector permutation. Neither new name occurs in the built code.
    for i, f in enumerate(forms):
        if f.ident == 'MMI008':
            forms[i] = replace(f, ident='TEST800', description='Runtime floppy',
                               sector_ids=tuple(reversed(f.sector_ids)))
        if f.ident == 'Z80HD':
            forms[i] = replace(f, ident='TESTHD', description='Runtime hard disk')
    data = serialize(tuple(reversed(forms)))
    check(len(data)==len(original), 'unexpected fixture size')
    read_fdb(data)
    return data


def editor(sim, w):
    """Exercise the unified editor on a fresh cpmsim linear boot disk."""
    from test_romwbw_system import Terminal
    term = Terminal(sim, w, command=[str(sim)])
    prompt = r'ROOT\]> _ \rA0 \[ROOT\]> '

    def send(pattern, keys=''):
        term.expect(pattern, 10)
        if keys:
            os.write(term.master, keys.encode('ascii'))

    def command(line, marker):
        term.type_command(line)
        send(marker)
        send(prompt)

    def stage_aliases():
        send('Physical device', '02\r')
        send(r'\[A\] Device type +Virtual floppy DSDD 80T')
        send(r'\[1\] Sides +Double')
        send('Apply changes', '+')
        send('Add which', 'B')
        send('Previous', '\x03')
        send(r'Logical drives\r\n    C  IBM 3740 single density\r\n\r\n')
        send('Apply changes', '+')
        send('Add which', 'B')
        for _ in range(2):
            send('Previous', '.')
        send('MMF046', 'J')
        send('Apply changes', '+')
        send('Add which', 'E')
        for _ in range(6):
            send('Previous', '.')
        send('MMI008', 'F')
        send('Apply changes', 'S')
        send('Move drive B', 'Y')

    try:
        send(prompt)
        term.type_command('config')
        send('Your choice', 'C')
        send('Physical device', '04\r')
        send('E  IBM 3740 single density')
        send('Apply changes', '3')
        send('Tracks per side', '40\r')
        send('E  ---SELECT FORMAT---')
        send('Apply changes', 'S')
        send(r'E: Select a compatible format with \[\+\]', '\r')
        send('Apply changes', '3')
        send('Tracks per side', '80\r')
        send('E  IBM 3740 single density')
        send('Apply changes', '\x03')
        send('Physical device', '\r')
        send('Your choice', '\x03')
        send(prompt)

        # Change the device class with E still assigned. Verify the draft,
        # the applied overview and the actual BIOS binding for every choice.
        for key, ident, name in [('A','HD512','RomWBW HD512 slice'),
                                 ('B','HD1K','RomWBW HD1K slice'),
                                 ('C','Z80HD','z80pack HD 4 MB'),
                                 ('D','Z80HDB','z80pack HDB 512 MiB')]:
            term.type_command('config')
            send('Your choice', 'C')
            send('Physical device', '04\r')
            send('Apply changes', 'A')
            send('Disable', 'H')
            send('E  ---SELECT FORMAT---')
            send('Apply changes', '+')
            send('Add which', 'E')
            send('Previous', key)
            send('E  '+name)
            send('Apply changes', 'S')
            send('04: +E +HOST +Virtual hard disk +'+name)
            send('Physical device', '\r')
            send('Your choice', '\x03')
            send(prompt)
            command('config /show', 'E: +'+ident+' +')
            command('config /set e host ibm3740', 'Drive changed')

        term.type_command('config')
        send('Your choice', 'C')
        stage_aliases()
        send('Move drive E', 'N')
        send('Apply changes', '\x03')
        send('01: +B +HOST +Virtual floppy DSDD 80T +IBM')
        send('04: +E +HOST +Virtual floppy DSDD 80T +IBM')
        stage_aliases()
        send('Move drive E', 'Y')
        send(r'02:  B       HOST  Virtual floppy DSDD 80T  Kaypro 2X, 4, & 10\r\n'
             r' {5}C {38}IBM 3740 single density\r\n {5}E {38}MM 80T DS DATA')
        send('Physical device', '02\r')
        # Re-selecting an assigned letter changes its format in place.
        send('Apply changes', '+')
        send('Add which', 'C')
        send('MMF001', 'A')
        send(r'Logical drives\r\n    B  Kaypro 2X, 4, & 10\r\n    C  Access Matrix 40T SS\r\n    E  MM 80T DS DATA')
        send('Apply changes', '-')
        send('Remove which', 'C')
        send(r'Logical drives\r\n    B  Kaypro 2X, 4, & 10\r\n    E  MM 80T DS DATA')
        send('Apply changes', '\x03')
        send('Physical device', '\r')
        send('Your choice', '\x03')
        send(prompt)
        command('config /show', r'(?s)B: +MMF046.*C: +IBM3740.*E: +MMI008')
        for drive in 'DFGHIJKLMNOP':
            command('config /bind '+drive+' 2 ibm3740', 'Drive changed')
        term.type_command('config')
        send('Your choice', 'C')
        send('ENTER continues', '\r')
        send('15: +-- +HOST +Virtual hard disk +--')
        send('Physical device', '02\r')
        send('Logical drives')
        send('Other assignments', '.')
        send(r'P  IBM 3740')
        send('Apply changes', '\x03')
        send('ENTER continues', '\x03')
        send('Your choice', '\x03')
        send(prompt)
        command('big', '62 KiB COM passed')
        print('PASS aligned aliases, transfer cancellation, pagination and BIG')
    finally:
        term.close()


def compare_rows(w, disk, run):
    """Compare every guest-admitted binding against independent FDF arithmetic."""
    run([('config /formats','IBM3740')])
    output = (w/'console.log').read_bytes().rsplit(b'Disk format definitions',1)[1]
    entries = [d.format for d in read_fdb(volume_fdb()).descriptors
               if d.ident != 'ROM384' and b'\n'+d.ident.encode()+b' ' in output]
    check(len(entries)==88,'shipped format coverage changed')
    for i in range(0,len(entries),15):
        group=entries[i:i+15]
        actions=[]
        for j,f in enumerate(group):
            if f.ident == 'RAM256':
                actions.append((f'config /set {chr(98+j)} ram','Drive changed'))
                continue
            kind='hosthd' if f.lba_sectors else 'host'
            actions.append((f'config /set {chr(98+j)} {kind} {f.ident}','Drive changed'))
        run(actions+[('config /save','Drive assignments saved')])
        with disk.open('rb') as stream:
            stream.seek((27+4*((i//15)%2))*512+128)
            for f in group:
                check(stream.read(128)==catalogue(reference=f.ident),'row mismatch '+f.ident)
    print('PASS',len(entries),'normalized format definitions')


def exercise(disk, run, linear):
    old = volume_fdb()
    data = variant(old)
    base = 0 if linear else 1024
    with disk.open('r+b') as f:
        f.seek(base)
        raw = f.read(SIZE)
        check(raw.count(old)==1 and b'TEST800' not in raw, 'need fresh engineering disk')
        pos = base+raw.index(old)
        f.seek(pos)
        f.write(data)
    hd, floppy, prefix = ('hosthd','host','') if linear else ('usbhd','usb0','usb0:/sigm/')
    run([('config /formats',r'(?s)TESTHD +Runtime hard disk.*TEST800 +Runtime floppy'),
         (f'config /set f {hd} z80hd','Incompatible'),
         (f'config /set f {hd} testhd','Drive changed'),
         (f'config /set e {floppy} test800','Drive changed'),
         (f'config /set g {hd} test800','Incompatible'),
         ('config /save','Drive assignments saved'),
         (f'mount f: {prefix}z80hd.dsk','mounted'),
         ('type f:readme.txt','Z80HD USB test disk'),('big','62 KiB COM passed')])
    with disk.open('r+b') as f:
        f.seek(base+41*512)
        m=f.read(512)
        check(m[:4]==b'BDM1' and m[220]==0xdb,'save generation')
        f.seek(base+27*512)
        rows=f.read(2048)
        check(binascii.crc_hqx(rows,65535)==int.from_bytes(m[221:223],'little'),'row checksum')
        r=rows[512:640]
        ids=next(d.format.sector_ids for d in read_fdb(data).descriptors if d.ident=='TEST800')
        expected=bytes(sorted(ids).index(i)*4+j for i in ids for j in range(4))
        check(r[:8]==b'TEST800 ' and r[36:76]==expected,'runtime sector permutation')
        f.seek(pos+14)
        f.write(bytes([data[14]^1]))
    run([('config /show',r'(?s)E: +TEST800 +800 KiB.*F: +TESTHD +4 MiB'),
         (f'config /set f {hd} hd512','invalid framing or CRC'),
         ('config /show',r'F: +TESTHD +4 MiB'),('big','62 KiB COM passed')])
    print('PASS runtime FDB, reordered IDs, changed skew, cold boot and CRC rejection')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('linear_lab',type=Path)
    p.add_argument('rom_lab',type=Path)
    args=p.parse_args()
    os.environ.pop('CPMSIM_WRITABLE',None)
    lab=args.linear_lab.resolve()
    rc=args.rom_lab.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        w=Path(tmp)
        (w/'disks/images').mkdir(parents=True)
        sample(w/'disks/images','Z80HD')
        disk=w/'disks/drivea.dsk'
        shutil.copyfile(lab/'disks/drivea.dsk',disk)
        def run(actions):
            session(lab/'cpmsim',w,actions)
        editor(lab/'cpmsim',w)
        shutil.copyfile(lab/'disks/drivea.dsk',disk)
        compare_rows(w,disk,run)
        shutil.copyfile(lab/'disks/drivea.dsk',disk)
        exercise(disk,run,True)
        shutil.copyfile(rc/'Banked-USB.ide',w/'session.ide')
        shutil.copyfile(rc/'Banked-USB.img',w/'usb.img')
        exercise(w/'session.ide',lambda actions: boot(w,rc,w/'usb.img',actions,timeout=70),False)
