"""Check extracted 1.1 media and boot both cpmsim profiles from the packaged launcher."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory

from check_banked_install import files
from check_banked_usb import PROMPT, Terminal, check
from check_banked_tpa import BIG, OVER


def checksums(folder):
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ',1)
        check(hashlib.sha256((folder/name).read_bytes()).hexdigest()==digest,name)


def topics(image, modern=False):
    media = files(image.read_bytes(),16384 if modern else 131072,1024 if modern else 512)
    lib = media[b'\0HELP    LBR']
    titles = {}
    for i in range(32,int.from_bytes(lib[14:16],'little')*128,32):
        if lib[i]:
            continue
        name = lib[i+1:i+9].strip().decode()
        start, length = struct.unpack_from('<HH',lib,i+12)
        body = lib[start*128:(start+length)*128].split(b'\x1a')[0]
        check(body and name not in titles,'duplicate or empty topic '+name)
        titles[name] = body
    refs = set()
    for name, data in media.items():
        if name.endswith(b'COM'):
            check(b'1.0.3 (Banked)' not in data,'old version '+repr(name))
            for cmd in re.findall(rb'For detailed help, see HELP ([A-Z0-9]+)',data):
                refs.add(cmd.decode())
    check(refs and not refs-titles.keys(),'missing HELP '+str(refs-titles.keys()))
    print('PASS',image.name,len(titles),'topics,',len(refs),'utility references',flush=True)
    return sorted(refs|{'CONFIG','MOUNT','REBOOT','DUP'})


def launch(folder, tpa, names):
    args = ['sh','Start.command']+(['62'] if tpa==62 else [])
    term = Terminal(folder/'Start.command',folder,command=args)
    try:
        term.expect(PROMPT,120)
        for cmd,expect in [('ver /v','TPA available: '+str(tpa)+'K'),
                           ('rsx list','TPA available: '+str(tpa)+'K'),
                           ('cpx list','TPA available: '+str(tpa)+'K'),
                           ('config /show','HD512'),
                           BIG if tpa==63 else ('big', '62 KiB COM passed'),OVER,
                           ('config /set m ram','Drive changed')]:
            term.type_command(cmd)
            term.expect(expect,30)
            term.expect(PROMPT,30)
        for drive in ['A','M']:
            if drive=='M':
                term.type_command('m:')
                term.expect(r'M0[^>]*>  \rM0[^>]*> ')
            for name in names:
                line = 'help '+name.lower()
                term.type_command(line)
                term.expect(r'Choice|[Nn]o help|[Nn]ot found',15)
                check(b'Choice' in term.data[-120:],line+' failed on '+drive)
                os.write(term.master,b'Q')
                term.expect(r'\r'+drive+r'0[^>]*>  \r'+drive+r'0[^>]*> ',15)
        term.type_command('a:exit')
        term.expect('System halted',15)
        term.process.wait(timeout=15)
    finally:
        term.close()
    print('PASS launcher',tpa,'KiB, TPA limits, RSX, CPX, CONFIG and HELP from A0 and M0',flush=True)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('archives',type=Path)
    args = p.parse_args()
    checksums(args.archives)
    with TemporaryDirectory() as temp:
        top = Path(temp)
        for kind in ['Slices','Standalone','cpmsim']:
            path, = args.archives.glob('*-'+kind+'.zip')
            subprocess.run(['unzip','-q',path.resolve(),'-d',top],check=True)
            folder = top/path.stem
            checksums(folder)
            if kind=='Slices':
                topics(folder/'hd1k_banked.img',True)
                topics(folder/'hd512_banked.img')
            if kind=='cpmsim':
                for k in (63,62):
                    names = topics(folder/'factory'/str(k)/'drivea.dsk')
                    launch(folder,k,names)
