"""Check archived renderer bytes and export a static terminal view."""
from pathlib import Path
import base64
import html
import sys
import tempfile
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[3]/'tools/tcap'))
from replay import replay

def view(cells):
    background,ink = '#102420','#ceefc5'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1008" height="624" viewBox="0 0 1008 624">',
             '<title>TDEMO on Banked, File menu with nested Help</title>',
             f'<rect width="1008" height="624" fill="{background}"/>',
             '<g font-family="monospace" font-size="20" xml:space="preserve">']
    for y in range(24):
        row = cells[y*80:y*80+80]
        i = 0
        while i<80:
            reverse = row[i]&128
            j = i+1
            while j<80 and row[j]&128==reverse:
                j+=1
            x,top,width = 24+i*12,24+y*24,(j-i)*12
            if reverse:
                parts.append(f'<rect x="{x}" y="{top}" width="{width}" height="24" fill="{ink}"/>')
            text = html.escape(''.join(chr(b&127) for b in row[i:j]))
            if text.strip():
                color = background if reverse else ink
                parts.append(f'<text x="{x}" y="{top+19}" fill="{color}" textLength="{width}" lengthAdjust="spacingAndGlyphs">{text}</text>')
            i = j
    return '\n'.join(parts+['</g></svg>',''])

if not __debug__:
    raise SystemExit('Use assertions')
reference = None
for target in ('cp','r'):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        rows = dict(line.split() for line in (HERE/(target+'-frames.txt')).read_text().splitlines())
        for mode in ('ansi','vt52'):
            for action in ('desk','menu','help','back','restore'):
                name = mode+'-'+action+'.bin'
                (folder/name).write_bytes(zlib.decompress(base64.b64decode(rows[name],validate=True)))
            frames = {}
            text = replay(folder,mode,frames)
            if reference is None:
                reference = text
                preview = view(frames['help'][0])
            assert reference==text
if len(sys.argv)==2:
    Path(sys.argv[1]).write_text(preview)
print('PASS both captured displays, both personalities, all frames')
