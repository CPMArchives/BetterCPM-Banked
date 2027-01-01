"""Produce a local, offline copy of the Banked site for browser testing."""
from base64 import b64encode
from pathlib import Path
from banked_version import VERSION

root = Path(__file__).resolve().parents[1]
site = root/'website'
html = (site/'index.html').read_text()
html = html.replace('<link rel="stylesheet" href="live/console.css?v=examples2">',
                    '<style>'+(site/'live/console.css').read_text()+'</style>')
scripts = []
for profile in (63, 62, 'mms', 'rom'):
    for suffix in ('bin', 'raw'):
        path = f'live/banked-{VERSION}-{profile}.{suffix}'
        data = b64encode((site/path).read_bytes()).decode()
        scripts.append(f'<script type="application/octet-stream" id="{path}">data:application/octet-stream;base64,{data}</script>')
for name in ('journal', 'romwbw', 'console'):
    scripts.append('<script>'+(site/f'live/{name}.js').read_text()+'</script>')

cache_key = VERSION.replace('.', '')
script_tag = f'<script src="live/console.js?v={cache_key}" defer></script>'
if script_tag not in html:
    raise ValueError('Missing versioned console script')
html = html.replace(script_tag, '\n'.join(scripts))
out = root/f'build/Banked-{VERSION}-Live.html'
out.parent.mkdir(exist_ok=True)
# Keep the direct-to-console preview and provide a separate site preview.
out.write_text(html.replace('</body>', "<script>document.getElementById('expand-console').click()</script></body>"))
repo = 'https://github.com/CPMArchives/BetterCPM-Banked'
html = html.replace(repo+f'/releases/download/banked-v{VERSION}/', f'{VERSION}/')
html = html.replace(repo+'/blob/main/docs/', '../docs/')
html = html.replace('href="disk-guide.html"', 'href="../website/disk-guide.html"')
html = html.replace(repo+'/blob/main/website/live/', '../website/live/')
html = html.replace(repo+f'/releases/tag/banked-v{VERSION}', f'../docs/releases/BANKED-{VERSION}.md')
html = html.replace(repo+f'/tree/banked-v{VERSION}', '../')
site_preview = root/f'build/Banked-{VERSION}-Website.html'
site_preview.write_text(html)
print(site_preview)
print(out)
