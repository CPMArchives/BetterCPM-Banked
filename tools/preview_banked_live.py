"""Produce a local, offline copy of the Banked site for browser testing."""
from base64 import b64encode
from pathlib import Path

root = Path(__file__).resolve().parents[1]
site = root/'website'
html = (site/'index.html').read_text()
html = html.replace('<link rel="stylesheet" href="live/console.css?v=examples2">',
                    '<style>'+(site/'live/console.css').read_text()+'</style>')
scripts = []
for profile in (63, 62, 'mms', 'rom'):
    for suffix in ('bin', 'raw'):
        path = f'live/banked-1.5.1-{profile}.{suffix}'
        data = b64encode((site/path).read_bytes()).decode()
        scripts.append(f'<script type="application/octet-stream" id="{path}">data:application/octet-stream;base64,{data}</script>')
for name in ('journal', 'romwbw', 'console'):
    scripts.append('<script>'+(site/f'live/{name}.js').read_text()+'</script>')

html = html.replace('<script src="live/console.js?v=151" defer></script>', '\n'.join(scripts))
out = root/'build/Banked-1.5.1-Live.html'
out.parent.mkdir(exist_ok=True)
# Keep the direct-to-console preview and provide a separate site preview.
out.write_text(html.replace('</body>', "<script>document.getElementById('expand-console').click()</script></body>"))
repo = 'https://github.com/CPMArchives/BetterCPM-Banked'
html = html.replace(repo+'/releases/download/banked-v1.5.1/', '1.5.1/')
html = html.replace(repo+'/blob/main/docs/', '../docs/')
html = html.replace('href="disk-guide.html"', 'href="../website/disk-guide.html"')
html = html.replace(repo+'/blob/main/website/live/', '../website/live/')
html = html.replace(repo+'/releases/tag/banked-v1.5.1', '../docs/releases/BANKED-1.5.1.md')
html = html.replace(repo+'/tree/banked-v1.5.1', '../')
site_preview = root/'build/Banked-1.5.1-Website.html'
site_preview.write_text(html)
print(site_preview)
print(out)
