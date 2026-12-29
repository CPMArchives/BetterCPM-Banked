"""Check CTCH entry, interrupt, reset and return samples at linked offsets."""
from pathlib import Path
import sys

if not __debug__:
    raise SystemExit('Enable assertions')

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
for size in ('62', 'mms'):
    for mode in ('irq', 'noirq'):
        path = root / (size + '-' + mode)
        log = path.with_suffix('.txt').read_text()
        assert log.endswith('DYNAMIC CTC END\n')
        assert "RUN 'rsx unload ctch'" in log and "RUN 'ticks'\n' FAIL" in log
        lines = iter(path.with_suffix('.trace').read_text().splitlines())
        def sample(offset, im, iff, sp):
            off, pc, i, actual_im, enabled, actual_sp, a, hl = (
                int(x, 16) for x in next(lines).split())
            assert off == offset and pc == 0x3c4c + off
            assert (actual_im, enabled, actual_sp) == (im, iff, sp)
            assert i == (0 if off in (0x22, 0x7c) else 0x3e)
            return a, hl
        expected = [0] * 5
        if mode == 'irq':
            assert 'CONSOLE v RETAINED' in log
            expected = [3] * 5 + [255] + [3] * 5
        for count in expected:
            sample(0x22, 1, 0, 0x73fc)
            assert sample(0x4e, 1, 0, 0x73f8)[0] == 0xa7
            assert sample(0x5a, 1, 0, 0x73fa)[0] in (32, 64, 128)
            if count == 3:
                for off in (0x86, 0x86, 0x89):
                    sample(off, 2, int(off == 0x86), 0x73f8)
            if count == 255:
                sample(0x8d, 2, 0, 0x73f8)
            assert sample(0x6f, 2, 0, 0x73fa)[0] == 3
            assert sample(0x7c, 1, 0, 0x73fc)[1] == count
        assert next(lines, None) is None
        print(size, mode, len(expected), 'CTCH requests verified')
