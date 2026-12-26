# Alternate registers with a conventional stack on expanded cpmsim

[Measured results](RESULTS.md) · [Eight-byte control](../mmsexx/README.md) · [Earlier buffered timings](../mmsgateway/RESULTS.md)

The four-byte boundary loop took 19.8% more read time and 25.3% more write time than the eight-byte stack loop. Compared with the earlier buffered design it was within 1% in each direction. That buffered comparison uses the previous study. All four rows in the results were rerun here. No production change or performance threshold was authorized.

## How it works

Each set of HL, DE and BC handles a separate 64-byte half of the record. HL and DE address the source and destination. BC and its alternate each carry two bytes. Thirty-two iterations move 128 bytes with 64 port writes inside the loop. No intermediate payload record returns. Existing service records STAGE and SAVED remain. Setup uses ordinary balanced PUSH and POP to copy addresses on the common stack. Neither new transfer loop loads SP or uses stack operations to move data.

- **byte** switches per byte. **exx** moves eight bytes using a redirected stack.
- **counted** uses full 16-bit pointer increments and a 32-iteration counter. It requires one more storage byte than exx.
- **fixed** holds selectors in A and alternate A. It replaces the counter with a test of the final low-byte increment in the second payload half. For even units, INC L from 7Fh to 80h sets overflow. For odd units, FFh to 00h sets zero. JP PO or JP NZ repeats until the appropriate flag is set. The physical unit always begins at low byte 00h or 80h.

The fixed helper patches the temporary common code. For reads, EX AF,AF' saves the source flags during output and restores them before the jump. For writes, the conditional jump precedes the accumulator exchange and branches back through AGAIN. The second destination half is written first. The subsequent first-half stores use INC HL to preserve the second half's flags. The second STAGE half crosses a 256-byte boundary and needs full pointer increments. The build asserts the tested STAGE address 0BA5h. Changing layout or instruction order requires requalification. Two exploratory variants stalled during the initial service test while developing the flag and pointer handling. The final run rebuilt every profile from scratch.

The fixed loop leaves 61 bytes below 1000h, including the cost of placement padding before the helper at 0F40h. Bank 0 uses 480 of 512 bytes in the XSUB slot. The six-byte entry and 99-byte overlay fit the existing 768-byte region with the kernel's 22 workspace bytes. The 63 KiB TPA covers 0100h through FCFFh. XSUB remains displaced.

## Verification and limits

The emulator observes SP before instructions in FFA2h–FFCEh during marked clients, comparing against entry at FF9Bh. Stack rows give marker, entries, samples, changed SP samples and samples below 9000h. This covers the common transfer loop, excluding ordinary helper stack use. The eight-byte control exhibited low SP values. The fixed loop recorded zero deviations across 12,980,072 samples in 14,954 entries over two cycles. No interrupts were injected. The overlay still requires exclusive access, interrupts disabled, a common stack and a convention for volatile alternate registers. A stable SP alone does not protect the current bank mapping or registers during an NMI.

The runner repeats the linked eight-byte study's service, sentinel, switcher restoration, 32-descriptor, storage command, BIG, physical pattern, 512-region and deliberate alias checks. Timing includes complete aligned 4096-byte calls with 18 instrumentation T-states removed. Three samples per direction agreed. Other workloads and hardware may differ.

## Reproduction

Prepare a disposable sibling tree and environment as in mmsreside. Copy its expanded, audit-patched runtime directory into a clean copy of this study. Run bash build.sh once there to add the SP monitor and rebuild cpplus, then bash test.sh with Python assertions enabled. Run python3 ../report.py from lab to recheck the resulting traces. The monitor depends on the tested switcher addresses.
