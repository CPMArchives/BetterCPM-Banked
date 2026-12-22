"""Run the offline installer on official RomWBW Combo files, then boot the results.

Use a scratch output directory. Never opens the original image for writing.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import time
from tempfile import TemporaryDirectory

from check_banked_slices import exercise
from check_banked_usb import SIZE, Terminal, check, ide_header


def geometry(kind):
    return (1048576, 8388608) if kind=='hd1k' else (0,SIZE)


def verify(original, installed, kit, kind, index):
    start, length = geometry(kind)
    expected = (kit/(kind+'_banked.img')).read_bytes()
    offset = start + length*index
    check(len(expected)==length and installed.stat().st_size==max(original.stat().st_size,offset+length),
          'output size mismatch')
    with original.open('rb') as src, installed.open('rb') as dst:
        check(src.read(start)==dst.read(start),'prefix changed')
        for n in range(index):
            before=src.read(length)
            check(len(before)==length and before==dst.read(length), f'changed slice {n}')
            if n<6:
                print(kind, 'original slice', n, hashlib.sha256(before).hexdigest(), flush=True)
        check(dst.read(length)==expected,'incorrect inserted image')
        src.seek(offset+length)
        while True:
            chunk=src.read(1<<20)
            check(chunk==dst.read(1<<20),'data after inserted slice changed')
            if not chunk:
                break
    print('PASS',kind,'installer output',index,flush=True)


def install(page, kit, src, dest, kind, index):
    page.goto((kit/'Install-Banked.html').as_uri())
    page.locator('#file').set_input_files(str(src))
    page.wait_for_function("!document.getElementById('file').disabled")
    slot=page.locator('#slot')
    check(slot.input_value()==str(index), page.locator('#status').inner_text())
    with page.expect_download(timeout=60000) as pending:
        page.locator('#save').click()
    pending.value.save_as(dest)
    verify(src,dest,kit,kind,index)


def browser_check(work, kit, source, kind):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        try:
            page=browser.new_page()
            page.on('pageerror',lambda error: print('Page error',error,flush=True))
            page.route('http**',lambda route: route.abort())
            dest=work/(kind+'-installed.img')
            install(page,kit,source,dest,kind,6)
            # Re-open a copy with 6 occupied, 7 blank, 8 occupied.
            # Prove the installer skips 6 and preserves both neighbours.
            expanded=work/(kind+'-expanded.img')
            shutil.copyfile(dest,expanded)
            length=geometry(kind)[1]
            with expanded.open('ab') as f:
                f.write(b'\xe5'*length)
                f.write(b'X'*length)
            install(page,kit,expanded,work/(kind+'-second.img'),kind,7)
        finally:
            browser.close()


def original_os(w,lab,installed,index):
    # Separate copies allow each original OS to perform its own startup writes.
    ide=w/'session.ide'
    with ide.open('xb') as disk, installed.open('rb') as src:
        disk.write(ide_header(bytes(SIZE),116))
        shutil.copyfileobj(src,disk)
        disk.truncate(1024+116*SIZE)
    rc=lab/'rc2014-usb'
    # One hard disk for observing the stock RomWBW letter assignments.
    os.environ.pop('RC2014_USB0',None)
    term=Terminal(rc,w,command=[str(rc),'-b','-a','-f','-r',str(lab/'RCZ80_std.rom'),'-i','session.ide'])
    try:
        term.expect(r'Boot \[H=Help\]:',30)
        for b in f'2.{index}\r'.encode():
            time.sleep(.25)
            os.write(term.master,bytes([b]))
        term.expect(f'Booting Disk Unit 2, Slice {index},',10)
        prompt=r'(?i)A(?:0:SYSTEM(?:\x1b\[[0-9;]*m)*|0)?>'
        term.expect(prompt,55)
        # Word Processing has no local ASSIGN.COM. Use CP/M 2.2 on D:.
        for b in (b'D:ASSIGN\r' if index==5 else b'ASSIGN\r'):
            time.sleep(.18)
            os.write(term.master,bytes([b]))
        term.expect(r'(?i)I:=IDE0:6',30)
        term.expect(prompt,30)
        for b in b'TYPE I:BANKED.TXT\r':
            time.sleep(.14)
            os.write(term.master,bytes([b]))
        term.expect(r'BetterCP/M Banked .*HBIOS',35)
        term.expect(prompt,30)
        print('PASS',index,'ASSIGN and TYPE I:BANKED.TXT',flush=True)
    finally:
        term.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('lab',type=Path,help='RCZ80_std.rom, rc2014-usb, diskdefs and original Combo files')
    p.add_argument('kit',type=Path,help='extracted Banked slice package')
    p.add_argument('output',type=Path)
    p.add_argument('action',choices=['install','banked','original'])
    p.add_argument('kind',choices=['hd512','hd1k'])
    p.add_argument('--os',type=int,choices=range(6),nargs='+',default=range(6))
    args=p.parse_args()
    lab,kit,work=args.lab.resolve(),args.kit.resolve(),args.output.resolve()
    work.mkdir(exist_ok=True,parents=True)
    kind=args.kind
    source=lab/(kind+'_combo.img')
    installed=work/(kind+'-installed.img')
    if args.action=='install':
        browser_check(work,kit,source,kind)
        return
    verify(source,installed,kit,kind,6)
    if args.action=='banked':
        with TemporaryDirectory() as d:
            exercise(Path(d),lab,kind,6,lab/'diskdefs',installed)
    else:
        for n in args.os:
            with TemporaryDirectory() as d:
                w=Path(d)
                try:
                    original_os(w,lab,installed,n)
                finally:
                    shutil.copyfile(w/'transcript.txt',work/f'{kind}-{n}.log')


if __name__=='__main__':
    main()
