"""Prove that the PTY reader requires the final marker even after exit."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from test_romwbw_system import Terminal


def check():
    with TemporaryDirectory() as tmp:
        for marker in (True, False):
            text = 'trailing data' + (' System halted' if marker else '')
            term = Terminal(None, Path(tmp), command=[
                sys.executable, '-c', 'import sys; print(sys.argv[1])', text])
            try:
                # Force the exact race without timer or scheduling assumptions.
                if term.process.wait(timeout=10) != 0:
                    raise AssertionError('fixture did not finish normally')
                try:
                    term.expect('System halted', 2)
                except AssertionError:
                    if marker:
                        raise
                else:
                    if not marker:
                        raise AssertionError('accepted a missing halt marker')
                if b'trailing data' not in term.data:
                    raise AssertionError('lost queued output')
            finally:
                term.close()
    print('PASS buffered halt marker and missing-marker rejection')


if __name__ == '__main__':
    check()
