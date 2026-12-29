"""Replay the renderer subset against all cells, including strong rendition."""
import re
import sys
from pathlib import Path

CSI = re.compile(rb'\x1b\[([0-9;]*)([A-Za-z])')

STROKES = b'qxlkmjwt'
PLAIN = bytes.maketrans(bytes(range(1,9)), b'-|++++++')

def replay(folder, mode, frames=None):
    cells = bytearray([0]*1920)
    row = col = style = 0
    if frames is None:
        frames = {}
    sizes = []
    for action in ('keys','detail','back','end'):
        data = (folder/(mode+'-'+action+'.bin')).read_bytes()
        if action=='keys':
            # Drop command-line echo up through the last reset of scroll margins.
            data = data.rsplit(b'\x1b[r',1)[-1]
        if action=="end": data=data.split(b"\x1b[1;24r")[0]
        sizes.append(len(data))
        pos = 0
        special = 0
        while pos<len(data):
            if data.startswith(b'\x1b(0',pos):
                assert mode=='dec' and special==0
                special = 1
                pos += 3
                continue
            if data.startswith(b'\x1b(B',pos):
                assert special==2
                special = 0
                pos += 3
                continue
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
            if special:
                assert special==1 and ch in STROKES and style==0
                ch = STROKES.index(ch)+1
                special = 2
            cells[row*80+col] = ch | style
            col += 1
            pos += 1
        assert all(cells) and style==special==0
        frames[action] = bytes(cells),row,col,style
    assert frames['end'][1:]==(23,0,0)
    assert frames['keys']==frames['back']
    assert frames['keys'][1:]==(14,16,0)
    text={k:bytes(x&127 for x in v[0]) for k,v in frames.items()}
    assert b'Macro shadows character' in text['keys']
    assert b'Literal definition' in text['detail']
    assert b'Keyboard assignments' in text['end']
    assert all(text['end'][r*80+16:r*80+64]==b' '*48 for r in range(5,15))
    assert (b'\x1b(0' in (folder/(mode+'-keys.bin')).read_bytes())==(mode=='dec')
    if mode=='vt52':assert b'<CR>' in text['detail']
    if mode=='dec':assert b'hello' in text['detail'] and b'Dvorak' in text['keys']
    print(mode,'all cells and cursor restored after detail',sizes)
    for k in ('keys','detail'):
        lines=text[k].translate(PLAIN).decode('ascii')
        (folder/(mode+'-'+k+'.txt')).write_text('\n'.join(lines[a:a+80].rstrip() for a in range(0,1920,80)).strip('\n')+'\n')
if __name__=="__main__":
    for mode in ['ansi','dec','vt52']:replay(Path(sys.argv[1]),mode)
