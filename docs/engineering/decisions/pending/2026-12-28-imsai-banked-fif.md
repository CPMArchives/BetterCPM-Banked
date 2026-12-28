# Test IMSAI bank selection and FIF transfers before integrating the Banked loader

Subject: IMSAI Z80 on z80pack
Category: Platform bring-up
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 2026-12-28, BetterCP/M Banked development after 1.3, owner requested the port, implementer selected this isolated diagnostic

## Context

The earlier BANKED-PLATFORM-MEMORY-AUDIT.md exercised three banks and a 62 KiB gateway with synthetic services. The current port needs evidence that the disk controller follows the selected bank, including a single transfer spanning private and common RAM. EDR-0855 and EDR-0857 document the Standard boot and controller investigations.

## Decision

Start with imsaisim in Z80 mode using the MPU-A floppy boot, switchable ROM, port 40h and the FIF controller. Run the diagnostic, descriptor and stack above the proposed application area with interrupts disabled. Exercise 63 KiB first and repeat at 62 KiB. Keep the production gateway and the 512-byte MMS resident budget unchanged during this experiment.

## Alternatives

Direct HEX injection skips the ROM handoff. A common bounce buffer would hide the controller's bank behavior. Defer choosing direct DMA or buffering for the OS until BIOS bank ownership and recovery paths are mapped.

## Reason

A loader executing in common memory can select a bank before issuing a request. With bank 0 plus seven additional 48 KiB banks, address C000h begins the shared 16 KiB. A successful transfer in bank 0 alone cannot establish correct operation in other banks.

## Consequences

The diagnostic can be discarded before installing the resident gateway. Its footprint does not establish that the gateway, MMS or recovery code fits. The 400 KiB physical map includes common RAM once. No decision allocates that memory to MMS. A checked core load, recovery, warm entry, full COM execution, disk geometry and an A0 prompt remain open. No physical hardware or interrupt-enabled behavior was tested.

## Evidence

Run python3 tools/check_imsai_banked.py with the path to the serial imsaisim executable and its adjacent roms directory. Tested on Banked e18bb190 with the PlatformLab build of z80pack 91fd28eb04e675c2127df88ed3f40675e15282e2. The 280-byte diagnostic booted on disposable 77 × 26 × 128 media. Each profile loaded 504 or 496 records per bank, tagged private bytes and verified the entire range from 0100h through FCFFh or F8FFh after switching through all eight banks. Each passed 24 write, clear and read cycles at 0200h, BFC0h and the last full record, with exact host comparison of the whole disk. Separate boots detected intentional corruption at BFFFh before any write. The initial development run reversed track and sector in the descriptor. Correcting the field order resolved the failure.
