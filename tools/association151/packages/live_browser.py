"""Exercise the local candidate in Chromium. Serve only staged bytes, without network."""
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
import json
import sys
from playwright.sync_api import sync_playwright
from banked_version import PRODUCT, VERSION

if not __debug__:
    raise SystemExit('Enable Python assertions')
preview = Path(sys.argv[1]).resolve()/'preview'
site = preview/'website'
records = []


def route_local(route):
    url = urlsplit(route.request.url)
    file = (site/url.path.lstrip('/')).resolve()
    if url.netloc != 'localhost' or site not in file.parents or not file.is_file():
        route.abort()
    else:
        route.fulfill(path=file)


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for encoding, width in (('bin',1350),('raw',390)):
        page = browser.new_page(viewport={'width':width,'height':850})
        errors = []
        responses = {}
        page.on('pageerror',lambda error: errors.append(str(error)))
        page.on('dialog',lambda dialog: dialog.accept())
        page.on('response',lambda response: responses.update({response.url:response}))
        page.route('**/*',route_local)
        if encoding == 'raw':
            page.add_init_script('window.DecompressionStream=undefined')
        page.goto('http://localhost/index.html')
        screen = page.locator('#live-screen')

        def ready():
            page.wait_for_function("""document.querySelector('#live-state').textContent.startsWith('Ready')
                && document.querySelector('#live-screen').textContent.trimEnd().endsWith('[ROOT]>')""",
                timeout=120000)

        ready()
        assert PRODUCT in screen.inner_text() and 'TPA available: 63K' in screen.inner_text()
        page.click('#expand-console')
        for profile in ['mms','63','62','rom']:
            if profile!='mms':
                page.select_option('#live-switch',profile)
                ready()
            page.click('#live-reset')
            ready()
            before = screen.inner_text()
            platform = 'RomWBW' if profile=='rom' else 'cpmsim'
            assert PRODUCT+' '+platform in before and f'Banked {VERSION}   A0: system' in before, before
            assert 'HBIOS study' not in before and 'Banked 1.4' not in before
            filename = f'banked-{VERSION}-{profile}.{encoding}'
            image = responses['http://localhost/live/'+filename].body()
            assert image==(site/'live'/filename).read_bytes()
            page.focus('#live-keys')
            commands = [('VER',PRODUCT),('VER /V',PRODUCT),('TYPE BANKED.TXT',PRODUCT+' - '),
                        ('STAT MEM',PRODUCT+' Memory map')]
            outputs = {}
            for command, marker in commands:
                page.keyboard.type(command,delay=55)
                page.keyboard.press('Enter')
                ready()
                text = screen.inner_text()
                assert marker in text.split('> '+command)[-1], text
                outputs[command] = next(line.strip() for line in text.split('> '+command)[-1].splitlines() if marker in line)
            assert not errors,errors
            records.append(dict(profile=profile,encoding=encoding,sha256=sha256(image).hexdigest(),
                                startup=before,checks=outputs))
            print('PASS',filename,flush=True)
        page.close()
    browser.close()
(preview/'browser.json').write_text(json.dumps(records,indent=2)+'\n')
