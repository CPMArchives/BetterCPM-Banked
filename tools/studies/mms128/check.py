from pathlib import Path
from hashlib import sha256

def report():
    print('# Isolated 128-byte allocation results\n')
    print('Each row covers a cold start, storage operations and a second cold start. BIG.COM checks the complete TPA through FCFFh. MMS counts include repeated verification of the same allocation.\n')
    print('| Profile | Case | Resident bytes | Spare | MMS passes | BIG passes | TPA bytes |')
    print('|---|---|---:|---:|---:|---:|---:|')
    hashes = []
    for profile, size in [('cp63', 479), ('rc63', 460)]:
        for case in ['normal', 'early', 'wide']:
            tag = 'boot-' + case + '-' + profile
            summary = Path(tag + '.txt').read_text().splitlines()
            log = Path(tag + '.log').read_bytes()
            assert summary[-1] == 'PASS ' + tag
            assert summary[1] == 'size ' + str(size)
            assert b'MMS FAIL' not in log and b'TPA 64512 bytes' in log
            checks = log.count(b'MMS PASS')
            assert checks == (8 if case == 'wide' else 9)
            assert log.count(b'PASS 64512 through FCFFh') == 2
            assert ('config /set m ram' in summary) == (case != 'wide')
            print(f'| {profile} | {case} | {size} | {512-size} | {checks} | 2 | 64512 |')
            hashes.append(sha256(log).hexdigest() + '  ' + tag + '.log')
    print('\n## Original terminal capture hashes\n')
    print('Timing and terminal output can vary between runs.\n')
    print('~~~')
    print(*hashes, sep='\n')
    print('~~~')

if __name__ == '__main__':
    report()
