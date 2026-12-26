# Sizing the partial MMS reservation at initialization

26 December 2026 · BetterCP/M Banked 1.1 · [Checked results](results.txt) · [Fixed-count control](../mmsshare/README.md)

## Finding

All 20 disposable boots passed on expanded cpmsim and emulated RC2014 with unchanged RomWBW 3.6.0. The fixed slot still uses 512 bytes on cpmsim and 499 on RC (492 plus seven scratch). BIG passed twice per boot with 64,512 bytes through FCFFh. The 768-byte switcher remains unchanged in size. The 245-byte transient initializer replaces the previous 152-byte installer routine. It adds 93 temporary bytes and no permanent fixed bytes.

|Loaded tail at 2000h, bytes|Pinned records|Pinned bytes|Returned cpmsim|Returned RC|First MAXALLOC, bytes|
|---|---:|---:|---:|---:|---:|
|Native 68 cp / 76 RC|58|7,424|25,344|8,960|8,372,736|
|127|58|7,424|25,344|8,960|8,372,736|
|128|58|7,424|25,344|8,960|8,372,736|
|129|59|7,552|25,216|8,832|8,372,608|
|1,025|66|8,448|24,320|7,936|8,371,712|

## Mechanism

The initializer receives DE after the guest copies the packed image to C000h. It subtracts the linked address of the packed tail, checks the length against the linked helper minimum, staging ceiling and mapping limit, and copies that many bytes at 2000h. Because the compact layout reserves the span starting at 039Ch, including working tables, buffers and the switcher shadow, the first pinned record is floor(039Ch / 128) = 7. The exclusive last record is ceil((2000h + tail length) / 128). The difference determines the charge. Adding 127 then doubling and taking the high byte works within the checked bounds.

The guest initializes the last bitmap page in MBUF and sets FREEU, the INFO overhead operand and the empty-pool prediction threshold before publishing the service. The live helper writes the prepared page. The original 64 bitmap records and dynamic page charges remain separate from the pinned count. Both donated runs use ordinary allocation. This layout rounds the occupied address range, including any internal padding. It does not sum executable bytes or size from a sector-rounded COM file.

## Tests

Each size ran with the private synthetic interrupt handler and with delivery off. The checker compares initializer, service body and WIDE hashes across sizes within each platform and interrupt mode. The host constructs expected values for clients and audit only. All service count inputs start unset. Extra tail bytes contain 6Dh sentinel data to simulate growth. AUDIT checks them after the workload and verifies every returned byte independently. The 1,025-byte case extends the reservation by a whole bitmap byte relative to native.

Before installation a guest uses the same loader prefix with an available slot. It checks rejection with the end before the tail, at the tail, one byte below the linked minimum, and at FFFFh. RC also tests one byte past its 16 KiB mapping. Each refusal leaves the slot available. The guest then tests an empty manifest. Discovery reports unavailable before real initialization. Inputs are synthetic end pointers. The caller is trusted to supply the correct extent and to stage the image safely before entry.

The [parent checks](../mmsshare/report.py) cover INFO at startup, successful maximum allocation, a rejection above remaining capacity with a live anchor, direct mapping and refusal across the service gap, TICK forwarding, all 15 services, overlapping copies, malformed requests, physical inspection and 1,748,576 WIDE comparison bytes per boot. Each arm matched its fixed-count control on all 27 bulk rows through acknowledgment count. Individual RC acknowledgment delays varied. Sampled interrupt-enabled maximum mask intervals were 3,676 and 3,245 T-states. These measurements give no production interrupt guarantee. The inherited three cpmsim snapshot differences remain. RC had none.

## Limits and next decision

The private selector is supplied by the lab. OS boot precedes this transient initialization. A stock 512 KiB memory grant, production loader contract, rollback after a failed copy, warm restart and real hardware remain open. The staging window and test COM size bound actual growth. The body still has internal boundaries, including 42 and 69 contiguous bytes before the next boundary on IRQ builds. Future services must be linked into the expandable segment or the layout revised. The study does not implement live resizing or qualify the retained extent-cache variant. Direct MAP relies on clients respecting the returned span.

Partial reservation is approved. Automatic sizing is experimental. Neither changes conditional Q10.4 Option D.

## Reproduction

Use the [shared-window setup](../mmsshare/README.md), fresh prefixes, assertions enabled and default Option B. From tools/studies run

~~~sh
set -eu
export SCAN=0 VARIANT=fast FRAG=0
for n in 0 127 128 129 1025
do
  TAIL=$n LOGS="$SAFE/as$n" bash mmsautosize/run.sh "as$n"
done
LOGS="$SAFE" python3 mmsautosize/report.py as
~~~

Require the final PASS and inspect matching bulk row counts. The parallel launcher alone cannot certify a run. TAIL=0 selects the native linked image.
