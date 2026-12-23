"""Host-only reference model for a parked task. No firmware calls or guest code."""
import argparse
import json
from pathlib import Path

from check_banked_calls import check


class Pool:
    """One allocation spans whole spare pages. Handles never name physical RAM."""

    def __init__(self, spare, excluded, page_size):
        ids = set(spare)
        if len(ids) != len(spare) or ids.intersection(excluded):
            raise ValueError('ambiguous page ownership')
        self.pages = {p: bytearray(page_size) for p in spare}
        self.free = ids
        self.size = page_size
        self.live = {}
        self.serial = 0

    def reserve(self, owner, length):
        if length <= 0:
            raise ValueError('empty reservation')
        count = (length+self.size-1)//self.size
        if count > len(self.free):
            raise MemoryError
        pages = sorted(self.free)[:count]
        self.serial += 1
        self.live[self.serial] = owner, length, pages
        self.free.difference_update(pages)
        return self.serial

    def lookup(self, owner, handle):
        if handle not in self.live or self.live[handle][0] != owner:
            raise PermissionError
        return self.live[handle][1:]

    def release(self, owner, handle):
        _, pages = self.lookup(owner, handle)
        for p in pages:
            self.pages[p][:] = bytes(self.size)
        del self.live[handle]
        self.free.update(pages)

    def transfer(self, owner, handle, offset, buffer, *, save):
        length, pages = self.lookup(owner, handle)
        if offset < 0 or offset > length-len(buffer):
            raise ValueError('transfer outside reservation')
        done = 0
        while done < len(buffer):
            index, pos = divmod(offset+done, self.size)
            page = self.pages[pages[index]]
            n = min(self.size-pos, len(buffer)-done)
            if save:
                page[pos:pos+n] = buffer[done:done+n]
            else:
                buffer[done:done+n] = page[pos:pos+n]
            done += n


def refused(error, action):
    try:
        action()
    except error:
        return
    raise AssertionError('expected refusal')


def exercise(layout, size):
    # Page zero, full TPA, study's 22-byte frame and two 4 KiB screens.
    # Additional BDOS and firmware state still needs a separate audit.
    length = 256 + layout['tpa'] + 22 + 8192
    needed = (length+size-1)//size
    check(not layout['memory']['spare_banks'], 'requalify changed stock profile')
    # Synthetic extra pages, deliberately nonconsecutive. These IDs never
    # go to the hardware. The active system occupies the excluded IDs.
    reserved = range(layout['memory']['ram_bytes']//size)
    ids = [len(reserved)+2*i for i in range(needed+1)]
    refused(ValueError, lambda: Pool([0], reserved, size))
    refused(ValueError, lambda: Pool([ids[0]]*2, reserved, size))
    for n in range(needed):
        pool = Pool(ids[:n], reserved, size)
        refused(MemoryError, lambda: pool.reserve('task', length))
        check(pool.free == set(ids[:n]) and not pool.live, 'partial reservation')

    pool = Pool(ids, reserved, size)
    other = pool.reserve('debugger', size)
    pool.transfer('debugger', other, 0, b'KEEP', save=True)
    expected = bytes((i*13 + i//size) % 256 for i in range(length))
    task = pool.reserve('task', length)
    pool.transfer('task', task, 0, expected, save=True)
    refused(MemoryError, lambda: pool.reserve('extra', 1))
    refused(PermissionError, lambda: pool.release('debugger', task))
    refused(PermissionError, lambda: pool.transfer('task', other, 0, b'X', save=True))
    for offset in (-1, length-1):
        refused(ValueError, lambda: pool.transfer('task', task, offset, b'XX', save=True))
    buf = bytearray(length)
    pool.transfer('task', task, 0, buf, save=False)
    check(buf == expected, 'snapshot mismatch')
    pool.release('task', task)
    new = pool.reserve('task', length)
    refused(PermissionError, lambda: pool.transfer('task', task, 0, b'X', save=True))
    pool.transfer('task', new, 0, buf, save=False)
    check(not any(buf), 'stale data')
    guard = bytearray(4)
    pool.transfer('debugger', other, 0, guard, save=False)
    check(guard == b'KEEP', 'unrelated owner changed')
    pool.release('task', new)
    pool.release('debugger', other)
    check(pool.free == set(ids), 'leaked pages')
    print(f"PASS {layout['tpa']//1024} KiB TPA model, {length} bytes, "
          f"{needed} x {size//1024} KiB, stock refused")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('budget', type=Path)
    budget = json.loads(parser.parse_args().budget.read_text())
    for key in ('62', '63'):
        for page_size in (16384, 32768):
            exercise(budget[key], page_size)
