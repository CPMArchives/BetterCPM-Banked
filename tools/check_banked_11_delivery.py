"""Cross-check the three final Banked 1.1 kits with the site and frozen RC3."""
import argparse
import gzip
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'BetterCPM-Banked-1.1-'
URL = 'https://github.com/CPMArchives/BetterCPM-Banked/releases/download/banked-v1.1/'
KITS = {'cpmsim', 'Slices', 'Standalone'}


def require(value, message):
    if not value:
        raise ValueError(message)


def manifest(data):
    items = {}
    for line in data.decode().splitlines():
        digest, name = line.split('  ', 1)
        require(name not in items, 'duplicate entry '+name)
        items[name] = digest
    return items


def inspect(folder, candidate):
    hashes = manifest((folder/'SHA256SUMS').read_bytes())
    stem = PREFIX + ('rc3-' if candidate else '')
    require(set(hashes) == {stem+k+'.zip' for k in KITS} | {'memory-budget.json'},
            'unexpected distribution manifest')
    for name, digest in hashes.items():
        require(sha256((folder/name).read_bytes()).hexdigest() == digest, name)
    return hashes


def members(path):
    prefix = path.stem+'/'
    with ZipFile(path) as package:
        names = package.namelist()
        require(len(names)==len(set(names)) and all(n.startswith(prefix) for n in names),
                'unexpected archive paths in '+path.name)
        expected = manifest(package.read(prefix+'SHA256SUMS'))
        got = {n[len(prefix):]:sha256(package.read(n)).hexdigest()
               for n in names if n != prefix+'SHA256SUMS'}
        require(got == expected, 'manifest mismatch in '+path.name)
    return got


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if 'id' in values:
            self.ids.add(values['id'])
        if 'href' in values:
            self.links.add(values['href'])


def verify(folder, frozen):
    hashes = inspect(folder, False)
    require(hashes == manifest((ROOT/'docs/releases/BANKED-1.1.sha256').read_bytes()),
            'published checksum list differs')
    previous = inspect(frozen, True)
    require(hashes['memory-budget.json']==previous['memory-budget.json'], 'memory report changed')
    for kit in sorted(KITS):
        files = members(folder/(PREFIX+kit+'.zip'))
        rc = members(frozen/(PREFIX+'rc3-'+kit+'.zip'))
        require(files.pop('RELEASE.md') == sha256((ROOT/'docs/releases/BANKED-1.1.md').read_bytes()).hexdigest(),
                'release guide mismatch')
        rc.pop('RELEASE.md')
        require(files == rc, 'payload changed since RC3 in '+kit)
        if kit=='cpmsim':
            for k in (62,63):
                base = ROOT/'website/live'/f'banked-1.1-{k}'
                disk = gzip.decompress(Path(str(base)+'.bin').read_bytes())
                raw = Path(str(base)+'.raw').read_bytes().ljust(8519680,bytes([0xe5]))
                require(raw == disk and sha256(disk).hexdigest()==files[f'factory/{k}/drivea.dsk'],
                        'browser disk mismatch')
        else:
            name, source = ('README.txt','SLICES') if kit=='Slices' else ('INSTALL.txt','ROMWBW')
            require(files[name] == sha256((ROOT/f'docs/user/INSTALL-{source}.md').read_bytes()).hexdigest(),
                    'installation guide mismatch')
        print('PASS',kit,'manifest, guides and RC3 payload')
    page = Links()
    page.feed((ROOT/'website/index.html').read_text())
    readme = (ROOT/'README.md').read_text()
    for name in ['SHA256SUMS'] + [PREFIX+k+'.zip' for k in KITS]:
        require(URL+name in page.links and URL+name in readme, name+' download link')
    for link in page.links:
        if link.startswith('#'):
            require(link[1:] in page.ids, link)
        if '/blob/main/' in link:
            require((ROOT/link.split('/blob/main/')[1]).is_file(), link)
    print('PASS browser disks, local documentation targets and release asset names')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release', type=Path)
    parser.add_argument('rc3', type=Path)
    args = parser.parse_args()
    verify(args.release, args.rc3)
