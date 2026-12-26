# MMS interface draft checks

26 December 2026. Check the [single review specification](../../../specifications/MMS-Q10-INTERFACE.md) against the existing isolated tail-jump workload. [Results](results.txt).

The initial 343-byte example ran without a fixture on both builds. Before installation it printed MMS unavailable. After installation each prototype returned INFO failed because its dispatch fixture requires an owner at B820h. The second run moves the initial LD SP to a small test launcher and seeds the fixture with 1. It then rejoins the example at 0103h. No other guest instructions or service implementations were changed for the second run. Never require a production application to set this byte.

The final paired boots check the two example messages and run the inherited ABI, stack, route and TPA checks. The checker compares the 14 primary sizes against the actual bytes in both assembled Z80 listings. It checks the field spans in the draft. It does not validate the new public owner form on the guest, the proposed status assignments, SDK, grant semantics or complete interrupt-state contract. The observed 007FC280h is free capacity, not the next guaranteed allocation.

With the mmsirqdirect and mmsirqroutes prerequisites set up, start in tools/studies using a fresh j11 prefix and no inherited variant flags.

```sh
bash mmsq10/run.sh j11
python3 mmsq10/check.py
```
