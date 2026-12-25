# NMI exposure of the expanded cpmsim MMS gateway

[Entry traces](RESULTS.md) · [Loop benchmarks](../mmsfixed/RESULTS.md) · [Reference profile](../../../docs/engineering/2.0-BANK-SERVICES.md)

The December 14 Bank Services design for review excludes NMI on reference cpmsim and specifies port 23 at zero. This is a profile assumption. The tested image did not write port 23 during the normal runs. Although src/banked/system.mac includes an explicit zero write, the 63K layout has a startup replacement in profiles/tpa63/linear/layout.patch. Do not rely on a warm restart clearing a guest's earlier protection setting.

## Trigger and consequence

In the expanded runtime before instrumentation, cpmsim/srcsim/simmem.c defines zero-initialized wp_common. simio.c maps decimal port 23 to mmup_out. The CPU memwrt path in simmem.h blocks writes at or above segsize with protection enabled, sets bit 7 and requests NMI if bit 6 is set. This was the only request setter found in the studied runtime. The 10 ms timer asserts int_int. The CPU core in z80core/simz80.c checks int_nmi before maskable interrupt handling, pushes PC under the current mapping and selects 0066h. DI cannot prevent it.

With protection off there is no modeled source identified for a spontaneous NMI. With protection enabled the low-bank data loop itself operates below 9000h. Common stack or overlay writes can fail before that loop starts. The positive control used OUT (23),40h followed by a guest write to B000h. The core entered NMI and the common return-address writes were also rejected.

A separate artificial request at FFB0h during Q5CHECK's read of bank 256 exercised real core entry in both implementations. In exx the push replaced payload bytes 0006h–0007h. In fixed it wrote common stack bytes AFF4h–AFF5h. Both would fetch 5Ah at 0066h from the filled object. The emulator stops before this fetch. No handler, recovery or subsequent corruption was tested. These injections demonstrate consequences and do not estimate incident rates.

## Applicability

The eight-byte algorithm is experimental and uses the expanded emulator's port 24. No production hardware path using it was identified. The RC2014 RomWBW study uses mapped LDIR in ../mmsgateway/rc.mac. These tests do not qualify NMI handling there. A new device, debugger or runtime that can request NMI independently requires fresh review of vector mapping, stack, registers and recovery. Guest changes to port 23 can invalidate the reference conditions. Reserving a universal vector in arbitrary payload would change the storage contract.

## Reproduce

In a disposable sibling tree run the mmsfixed instructions first. Copy its already monitored runtime directory here. With the same environment run bash test.sh once in a clean copy. The script rebuilds cpmsim, runs both normal profiles and checks both expected early exits per profile using report.py. Marker 204 denotes initialization and 201/202 delimit the clients. Injected tests exercise the core up to vector selection only. The normal harness uses a fresh emulator process for each variant.
