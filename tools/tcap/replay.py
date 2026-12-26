"""Replay the renderer subset against all cells, including strong rendition."""
import re
import sys
from pathlib import Path

CSI = re.compile(rb'\x1b\[([0-9;]*)([A-Za-z])')

def replay(folder, mode, frames=None):
    cells = bytearray([0]*1920)
    row = col = style = 0
    if frames is None:
        frames = {}
    sizes = []
    for action in ('desk','menu','help','back','restore'):
        data = (folder/(mode+'-'+action+'.bin')).read_bytes()
        if action=='desk':
            # Drop command-line echo up through the last reset of scroll margins.
            data = data.rsplit(b'\x1b[r',1)[-1]
        sizes.append(len(data))
        pos = 0
        while pos<len(data):
            m = CSI.match(data,pos)
            if m:
                args,op = m.groups()
                if op==b'H':
                    row,col = [int(x)-1 for x in args.split(b';')]
                elif op==b'E' and not args:
                    row,col = row+1,0
                elif op==b'J' and not args:
                    cells[row*80+col:] = bytes([32|style])*(1920-row*80-col)
                elif op==b'm' and args in (b'0',b'0;7'):
                    style = 128 if args==b'0;7' else 0
                else:
                    raise AssertionError(m.group())
                pos = m.end()
                continue
            ch = data[pos]
            assert 32<=ch<127 and 0<=row<24 and 0<=col<80, (action,pos,row,col,ch)
            cells[row*80+col] = ch | style
            col += 1
            pos += 1
        assert all(cells) and style==0
        frames[action] = bytes(cells),row,col,style
        if action in ('menu','help'):
            top,left,height,width = (1,18,7,26) if action=='menu' else (7,18,10,44)
            before = frames['desk' if action=='menu' else 'menu'][0]
            for i,value in enumerate(cells):
                r,c = divmod(i,80)
                if not (top<=r<top+height and left<=c<left+width):
                    assert value==before[i], (action,r,c)
            assert bool(cells[top*80+left+(81 if action=="menu" else 0)]&128)==(mode=='ansi')
    assert frames['desk']==frames['restore']
    assert frames['menu']==frames['back']
    assert frames['desk'][1:3]==(23,0)
    assert frames['menu'][1:3]==(7,18)
    assert frames['help'][1:3]==(16,18)
    text = {k:bytes(x&127 for x in v[0]) for k,v in frames.items()}
    assert b'DIRECTORY   A0' in text['desk']
    assert b'System status' in text['menu'] and b'System information' in text['help']
    print(mode,'desk/menu/help/back/restore bytes',*sizes)
    return text

def audit(folder):
    raw = (folder/'console.log').read_bytes()
    clean = re.sub(rb'\x1b\[[0-9;?]*[A-Za-z]', b'', raw)
    assert clean.count(b'REGION PASS')==2 and b'FAILED' not in clean
    assert b'64512 through FCFFh' in clean
    assert clean.count(b'A???$')>=2 and b'A???$XYZ' not in clean
    ansi = replay(folder,'ansi')
    assert ansi==replay(folder,'vt52')
    print('PASS all 1920 cells, rendition, cursor, clipping and plain fallback')
    return ansi

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=3:
        raise SystemExit('replay.py CP_CAPTURE ROM_CAPTURE')
    assert audit(Path(sys.argv[1]))==audit(Path(sys.argv[2]))
    print('PASS matching text across platforms')
