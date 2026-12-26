# Six-byte MMS switcher entry and direct record movement

[Results and traces](RESULTS.md) · [Storage residence control](../mmsreside/README.md) · [Service definitions](../mmsservices/README.md)

Isolated Z80 feasibility study for the 63 KiB Banked 1.1 images. Use disposable media only. The tests patch copies, including XSUB and three utility blocks. They check the original RCZ80_std 3.6.0 ROM digest. The expanded emulator ports are experimental.

## Memory accounting

| Item | cpmsim | RC2014 |
|---|---|---|
| Application-visible region | FD00h–FFFFh | FD00h–FFFFh |
| Six-byte entry installed after startup | FFEFh–FFF4h | FD8Ch–FD91h |
| Workspace preserved during call | FF4Fh–FFCEh | FE31h–FEB0h |
| Temporary transfer code | FF65h–FFCDh | FE31h–FE92h |
| Storage bank, starting at 0800h | 1,837 bytes | 1,838 bytes |
| Space left before 1000h table | 211 bytes | 210 bytes |
| Bank 0 slot usage | 480 bytes | 458 bytes plus 7 scratch |

The 768-byte upper region includes data and stack. On cpmsim the stub follows the 32-byte entry stack. Its 128-byte WINDOW holds 15 bytes of kernel copy code, seven scratch bytes and 105 bytes of transfer code during a call. On RC2014 the stub uses application padding between the top-page switch and FD92h return. Firmware landing code at the same logical address is on another physical page. FE31h is the application directory view. Both workspaces are copied to a 128-byte shadow in the storage bank and restored before returning. That shadow saves switcher state only. It never stages payload. This design still needs exclusive access even for non-transfer calls.

The service bank includes the previous 1,445 bytes, dispatch, shadow, packet pointer and transfer template. The original stage and saved records remain for unaligned and overlapping operations. The extra record at A800h and the caller bridge at 9003h are gone. The compiled switcher source and ROM in the production tree are unchanged. A disposable installer writes the six bytes into the active switcher after each startup. No permanent system loader is supplied.

## Call and transfer design

The private stub executes DI, loads the storage selector, issues OUT and jumps through HL. A trusted client sets HL to 0DA5h, B to the slot, C to the operation index and DE to its 30-byte request in common RAM. The client in this study uses AA00h and a common stack descending from B000h. Inputs take 18 bytes, INFO uses four result bytes and QUERY can return an eight-byte descriptor. The resident dispatcher saves the workspace, installs the template, dispatches, restores the workspace and returns through the stub's OUT and indirect jump. Carry reports failure and B returns the result. The stub assumes interrupts are disabled on entry and remain disabled. It does not authenticate callers, validate arbitrary pointers, move a low stack or protect against reentry.

size.py derives a private resolver from the earlier allocator. Its former transfer entry resolves an owner, handle and ordinal to a physical unit. The new gateway retains the direction and uses that unit internally. This changes the private kernel contract. Public direct mapping of arbitrary pages to applications is outside this test.

- cpmsim selects the payload bank on port 24 and storage bank 3 on port 21 for each byte. The byte travels through C. The loop is in common memory.
- RC2014 temporarily maps the storage page into the second 16 KiB window, maps payload in the first window and uses one LDIR per record. It restores the system and then application mappings on return.

## Qualification and comparison

Each cycle installs and runs the Q5 suite, holds all 32 descriptors, runs BIG through FCFFh, exercises CONFIG, mounting, reading, verified copying, listing, erasure, unmounting and saving, and checks live data with a separate client. MMSPAGES writes distinct two-byte indices at offset 127 in every 16 KiB region across 8 MiB, then reads them all. This samples every region and crosses 128-byte boundaries. It is not a byte-by-byte sweep of 8 MiB. Cold reset and reinstallation repeat the cycle. Negative controls mirror the top 4 MiB and require the page test to fail after the first two probes pass.

The probes execute below the switch boundary. They fill 9000h–A9FFh with a sentinel after installation, compare that range and compare the original 128-byte workspace before exit. The common snapshot at AB00h is test instrumentation. The access watcher observes storage offsets 0800h–0FFFh between clients. Markers 204, 201 and 202 correspond to kernel initialization, guest entry and exit. There is no coverage of unrelated firmware, arbitrary interrupt handlers, reset during an overlay, or third-party direct BIOS access during a call.

Matched timing runs use the original residence client and the new low-memory client on identical instrumented emulators. Each reads and writes an aligned 4 KiB object. Subtract 18 T-states for one OUT and the closing LD A,marker. Calls include their respective dispatch overhead. Values in milliseconds assume 7.372 MHz without hardware waits. Applying an overlay per call adds overhead, particularly for short requests. Consider measuring a faster cpmsim path before selecting a production gateway.

## Reproduce

In a scratch copy with sibling studies, first prepare the two mmsreside instrumented emulators using its build instructions. Use the same LAB, REPO and PYTHONPATH. Run from mmsgateway with assertions enabled. Boot times and hashes can vary.

~~~sh
set -eu
cp ../mmscompare/core.mac .
cp ../mmsservices/{suite.py,services.mac} .
cp ../mmsreside/{hold.mac,checkclient.mac} .
ln -s ../mmsreside/cpplus
ln -s ../mmsreside/rcplus
python3 suite.py
for m in cp63 rc63; do
  for c in study alias; do
    python3 -B run.py "$m" "$c" >"$c-$m.txt" 2>&1
  done
done
bash time.sh
python3 report.py
~~~
