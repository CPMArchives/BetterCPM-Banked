"""Produce a local, offline copy of the Banked site for browser testing."""
from base64 import b64encode
from pathlib import Path

root = Path(__file__).resolve().parents[1]
site = root/'website'
html = (site/'index.html').read_text()
html = html.replace('<link rel="stylesheet" href="live/console.css">',
                    '<style>'+(site/'live/console.css').read_text()+'</style>')
scripts = []
for profile in (63, 62):
    for suffix in ('bin', 'raw'):
        path = f'live/banked-1.1-{profile}.{suffix}'
        data = b64encode((site/path).read_bytes()).decode()
        scripts.append(f'<script type="application/octet-stream" id="{path}">data:application/octet-stream;base64,{data}</script>')
for name in ('journal', 'console'):
    scripts.append('<script>'+(site/f'live/{name}.js').read_text()+'</script>')
scripts.append("<script>document.getElementById('try-live').click()</script>")
html = html.replace('<script src="live/console.js?v=1.1" defer></script>', '\n'.join(scripts))
out = root/'build/Banked-1.1-Live.html'
out.parent.mkdir(exist_ok=True)
out.write_text(html)
print(out)
