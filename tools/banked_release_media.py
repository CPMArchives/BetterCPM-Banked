"""Build the Banked user-facing files shared by the two TPA profiles."""
from pathlib import Path
import shutil
import struct

from banked_cli import frontend
from banked_version import PRODUCT, VERSION
from build_help import help_library
from check_banked_calls import assemble, check

ROOT = Path(__file__).resolve().parents[1]


def subjects(files, linear):
    # Keep the curated utility topics and their A0-specific examples.
    library = (files/'help.lbr').read_bytes()
    folder = files.parent/'subjects'
    folder.mkdir()
    for i in range(32,128*int.from_bytes(library[14:16],'little'),32):
        if library[i]:
            continue
        name = library[i+1:i+9].decode('ascii').rstrip()
        start, count = struct.unpack_from('<HH',library,i+12)
        text = library[start*128:(start+count)*128].split(b'\x1a')[0]
        (folder/(name+'.HLP')).write_bytes(text.replace(b'\r\n',b'\n'))
    common = ROOT/'src/banked/help'
    for directory in (common,common/('cpmsim' if linear else 'romwbw')):
        for topic in directory.glob('*.HLP'):
            shutil.copyfile(topic,folder/topic.name)
    if not linear:
        (folder/'EXIT.HLP').unlink(missing_ok=True)
    (files/'help.lbr').write_bytes(help_library(folder))


def prepare(work, files, linear):
    import os
    if os.environ.get('BCPM_SHELLS') == '1':
        from banked_shells import payload as add_shells
        add_shells(work, files)
    platform = 'cpmsim' if linear else 'RomWBW HBIOS'
    tree = work/'tree'
    src = tree/'src/banked'
    # Use the current A-P transients instead of the 1.0.3 seed copies.
    for cmd in ('REN', 'ERA'):
        shutil.copyfile(tree/'build/utilities'/(cmd+'.COM'), files/(cmd.lower()+'.com'))
    # The boot seed predates failed-activation cancellation. Build the Banked
    # transient without replacing the bootstrap's pinned SUBMIT or BATCHIO.
    from build_batch import normalized
    from system_layout import expand_layout
    source = (ROOT/'src/utilities/xsub.mac').read_text(encoding='ascii')
    xsub = assemble(work, shutil.which('z80asm'), 'xsub11',
                    expand_layout(normalized(source)), 0x100)[0]
    (files/'xsub.com').write_bytes(xsub)
    for cmd, name in [('VER','ver'),('RSX','rsx-cli')]:
        program = (ROOT/'src/banked'/(name+'.mac')).read_text()
        if cmd == 'VER':
            program = program.replace('cpmsim',platform)
        program = program.replace('        INCLUDE tpa.inc',(src/'tpa.inc').read_text())
        code = frontend(tree,cmd,program).replace('1.0.3',VERSION if cmd == 'VER' else '1.4')
        binary = assemble(work,shutil.which('z80asm'),cmd.lower()+'11',code,256)[0]
        (files/(cmd.lower()+'.com')).write_bytes(binary)
    from banked_cpx import media
    media(tree, files, linear)
    check(b'1.0.3' not in (files/'config.com').read_bytes(),'stale CONFIG version')
    note = [PRODUCT+' - '+platform,'VER /V reports the active TPA. STAT MEM shows memory use.',
            'CONFIG /SHOW lists drives. CONFIG /SAVE saves assignments.',
            'Mount image files again after boot. See HELP MOUNT and HELP DUP.']
    if not linear:
        note += ['Use ASSIGN /L to list devices. See HELP INSTALL and HELP REBOOT.']
    (files/'banked.txt').write_bytes(('\r\n'.join(note)+'\r\n').encode().ljust(384,b'\x1a'))
    # Identify the packaged core in the two inherited help banners.
    # Leave standalone utility versions and the pinned DRI LINK alone.
    for name in ('dir.com', 'copy.com'):
        f = files/name
        data = f.read_bytes()
        check(data.count(b'BetterCP/M 1.3') == 1 and
              data.count(b'Core OS 1.3') == int(name == 'copy.com'), 'unexpected core banner')
        f.write_bytes(data.replace(b'BetterCP/M 1.3', b'BetterCP/M 1.4')
                          .replace(b'Core OS 1.3', b'Core OS 1.4'))
    subjects(files,linear)


def combo_startup(image, directory):
    """Only Combo reserves B for MD0. The standalone IDE profile uses slice 1."""
    entry = image.index(b'\0STARTUP SUB',directory,directory+16384)
    block = struct.unpack_from('<H',image,entry+16)[0]
    offset = directory+block*4096
    original = image[offset:offset+128].rstrip(b'\x1a')
    check(original.endswith(b'A0:INFO\r\n'),'unexpected startup commands')
    commands = original.replace(b'A0:INFO',b'A0:ASSIGN B:=MD0:\r\nA0:INFO')
    check(len(commands)<=128,'startup overflow')
    image[offset:offset+128] = commands.ljust(128,b'\x1a')
