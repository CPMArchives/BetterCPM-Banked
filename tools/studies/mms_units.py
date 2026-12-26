"""Synthetic capacity study. Run with python3 tools/studies/mms_units.py.

Payload arena excludes external metadata. Report peak combined bytes, even
when this exceeds arena size. A capacity failure stops the trace, so partial
workloads never appear as savings. First-free order unless a layout ends in "-fit", which tries a single run first.
No timing, platform mapping, reserved holes or boot allocations are modeled.
"""
from itertools import product
from random import Random

K = 1024


def traces(size):
    yield "one", [("a", 16*K)]
    yield "small", list(enumerate([128]*128))
    yield "medium", list(enumerate([256]*128))
    yield "aligned", list(enumerate([32*K]*6))
    yield "many", list(enumerate([128]*160))
    yield "tight", [("base", size-32*K)] + list(enumerate([128]*96))
    # Make 64 holes, then force a single request to span all of them.
    yield "holes", (list(enumerate([size//128]*128))
                    + [(i, 0) for i in range(0, 128, 2)]
                    + [("span", size//2)])
    rng = Random(42)
    ops = list(enumerate([1024]*96))
    for _ in range(1000):
        i = rng.randrange(96)
        ops.extend([(i, 0), (i, rng.randint(1, 3072))])
    yield "churn", ops


def run(size, unit, layout, ops):
    prefer_run = layout.endswith("-fit")
    layout = layout.split("-")[0]
    n = size//unit
    free = bytearray([1])*n
    live = {}
    peak = high_objects = high_runs = 0
    for step, (key, length) in enumerate(ops, 1):
        if not length:
            pages, _ = live.pop(key)
            for p in pages:
                assert free[p] == 0
                free[p] = 1
            continue
        assert key not in live
        count = (length+unit-1)//unit
        if count > free.count(1):
            return "payload"
        pages = []
        start = free.find(b"\x01"*count) if prefer_run else 0
        p = max(0, start)-1
        for _ in range(count):
            p = free.index(1, p+1)
            pages.append(p)
        runs = 1 + sum(b != a+1 for a, b in zip(pages, pages[1:]))
        objects = len(live)+1
        total_runs = runs + sum(v[1] for v in live.values())
        high_objects = max(objects, high_objects)
        high_runs = max(total_runs, high_runs)
        bitmap = (n+7)//8
        if layout == "fixed":
            if objects > 128 or total_runs > 256:
                return f"limit@{step}/{objects}objects/{total_runs}runs"
            meta = bitmap + 128*8 + 256*6
        elif layout == "grow":
            # Optimistic external 512-byte slabs retained at high water.
            # No slab directory, linkage, allocator recursion or alignment.
            meta = bitmap + 512*((high_objects+63)//64 + (high_runs+84)//85)
        else:
            # Three-byte chain entries alone exclude exact byte lengths.
            assert layout == "chain"
            meta = 3*n
        for p in pages:
            free[p] = 0
        live[key] = (pages, runs)
        used = n-free.count(1)
        assert used == sum(len(v[0]) for v in live.values())
        peak = max(peak, used*unit+meta)
    return peak


if __name__ == "__main__":
    print("arena_KiB trace layout peak_B_128 peak_B_256 peak_B_512")
    for size in [256*K, 2*1024*K]:
        for (name, ops), layout in product(traces(size), ["chain", "fixed", "grow", "fixed-fit", "grow-fit"]):
            results = [run(size, u, layout, ops) for u in (128, 256, 512)]
            if layout == "fixed" and name == "small":
                assert results == [128*u+2560+size//(8*u) for u in (128, 256, 512)]
            if name == "tight":
                assert results[-1] == "payload" and all(isinstance(x, int) for x in results[:2])
            if name == "many" and layout == "fixed":
                assert all("129objects" in x for x in results)
            if name == "churn" and layout == "fixed":
                assert all("/96objects/" in x for x in results)
            print(size//K, name, layout, *results)
