# Synchronous record transfers on expanded cpmsim

[Results and raw traces](RESULTS.md) · [EXX control](../mmsexx/README.md) · [Gateway](../mmsgateway/README.md)

This is an isolated emulator extension for the 63 KiB experiment. It models a synchronous DMA-style device. The guest programs a transfer and the emulator completes it before the next instruction. There is no concurrency, interrupt, physical bus simulation or production port assignment.

## Scope and alternatives

The EXX control and two accelerated guest images use one instrumented executable. All three retain the checked 16-bit unit resolver, the 512-byte Bank 0 slot with XSUB displaced, the six-byte switcher entry, temporary workspace restoration and the 30-byte private request. The client retains a common stack and disabled interrupts.

- **exx** uses the approved eight-byte register loop with temporary SP redirection. It issues no device commands.
- **record** replaces only the gateway copy. It takes 32 device commands per aligned 4096-byte read and 64 per write because the old service reads each record before merging and writing it back.
- **direct** also bypasses staging for complete READ and WRITE records. The service still checks ownership, range and clipping. Each record is resolved separately, preserving the ability to follow nonconsecutive units. A complete overwrite skips the preliminary read. Both directions require 32 commands. Partial records, FILL, COPY and RESIZE keep their existing service logic and use the record device underneath. The helper starts immediately after the 1811-byte image at 0F13h. An earlier padded test placed it at 0F40h. Results describe the compact build.

Both accelerated loops leave SP on the common stack and keep the current mapping. Neither requires a new payload buffer. The existing service staging records remain. No changes were made to the RomWBW path or the reference profile's NMI assumptions.

## Experimental interface

Output the physical unit low and high bytes on decimal ports 32 and 33 and the peer address low and high bytes on 34 and 35. Output 0 for read or 1 for write on 36. Input on 36 returns zero on success. A command consumes the configuration. A new low byte starts a fresh configuration.

The high unit byte selects expanded page 256–511 and the low byte selects a 128-byte record. The peer is either the existing bank 3 STAGE at 0BA5h or a 128-byte span wholly in common B000h–BFFFh. The device requires bank 0 selected, protection off, the 9000h split and allocated pages. These checks protect host array bounds under the expanded study's MMU. Bank selection conveys no application authority. Direct guest port access can bypass MMS ownership, as can the experimental raw paging port. A general task-image DMA engine would need a wider interface. No arbitrary guest pointers, asynchronous protocol or automatic capability discovery were tested.

## Timing and verification

The first table reports whole guest calls without additional device waits. The second adds an illustrative six T-states per byte (768 per record) to the emulator clock. This sensitivity test is not a hardware prediction. The earlier EXX loop has no device charge. The report checks exact deltas, operation counts and three identical uncharged timings per profile. Host times are medians of those three runs, including normal emulator instrumentation and scheduling between markers. Host copy timings include clock overhead. No absolute throughput claim is intended.

Each profile completes the previous service suite, two boot cycles, 32 live descriptors, BIG to FCFFh, intervening storage operations, sentinel and switcher checks, a 512-region probe, physical comparison and inversion at the top of 8 MiB, and a deliberate 4 MiB alias control. The additional 258-byte transfer begins at 7F7Fh and combines a one-byte head, two full records across a 32 KiB boundary and a one-byte tail. The device clients also check incomplete setup, an overrun, an invalid command and the wrong current bank. Each must return failure. The report checks exactly four rejections per normal page client.

## Reproduction

In a clean scratch copy with sibling studies, prepare the expanded audited runtime per mmsreside. Copy that runtime directory here before adding any other instrumentation. Use the same environment and assertions. Run bash build.sh followed by bash test.sh. From lab run python3 ../report.py to recheck results. The host port hook is confined to the disposable runtime.

## Remaining work

Keep EXX available for compatible software-only builds. Before integration choose detection or matched packaging, review port collisions and authority, qualify error propagation and resets, and measure representative short and fragmented requests. The experiment does not establish the benefit for whole task switches or physical hardware.
