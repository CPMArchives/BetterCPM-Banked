# Using the optional Banked memory manager

The 63K MMS image leaves 64,512 bytes available to a COM program. An application has to use MMS to get additional storage. Software that only uses ordinary CP/M memory keeps the same address space.

## Checking memory

- `CONFIG /SHOW` lists drive assignments and reports whether MMS is active. An active pool shows managed and free bytes. `CONFIG /SAVE` does not save a memory claim.
- `STAT MEM` shows the memory map. Read the last lines for total RAM, the pool managed by MMS and the free portion of that pool. Add `/PAUSE` to read one screen at a time.
- `STAT MEM DETAIL` adds `MAXALLOC`, the largest single request MMS could grant now, and the owners with a charge. Creating an object can require additional records, so MAXALLOC can be smaller than Free. Neither query reserves space. An empty owner table is normal after programs exit.

### Reading the figures

On a fresh Try It Live session, `STAT MEM DETAIL` ends with these figures.

```text
RAM banks: 16 x 36 KiB = 576 KiB banked + 28 KiB shared = 604 KiB total
MMS 1.0 active   Extended memory
Managed   128 KiB (131,072 bytes)
Free      119.375 KiB (122,240 bytes)
Bytes: Metadata 128   Pinned 8704   Reserved 0   Payload 0
MAXALLOC  119.125 KiB (121,984 bytes)
```

Each KiB is 1,024 bytes. The 9000h split gives each cpmsim bank a private 36 KiB region. All 16 banks see the same upper 28 KiB. The 136 KiB core figure near the top covers only three private banks and that shared region. The 63 KiB program area is already included in the core. The total describes distinct memory at this split. It includes banks used for other purposes such as the RAM disk.

Managed is a subset of total RAM. Free, metadata, pinned services, reservations and payload together account for the pool. In this example metadata and pinned services use 8,832 bytes. On RomWBW the total comes from HBIOS. The count of HBIOS application banks is separate from the MMS pool.

Earlier disks included `MMSFREE.COM` on A0. Use `STAT MEM` for interactive checks. Scripts that need the original hexadecimal line can use the SDK example.

Use a matching boot image and user-zero commands. On a missing or invalid early command, MMS stays unavailable and the system continues with normal startup. Restore the complete matching image from a known-good copy and cold boot. A failed recovery does not establish that the RAM disk is safe to use.

## cpmsim

Start the MMS build with 16 banks. It runs A0:MMSINIT before the configured startup script. With 12 banks it declines the pool. The separate RAM256 disk remains available. The tested idle pool has 122,240 free bytes and a largest request of 121,984 bytes.

## RomWBW

**Use a disposable emulated RCZ80_std 3.6.0 system only. Claiming MD0 overwrites RAM disk contents, including potentially recoverable deleted files.** No physical board has been qualified. The supplied ROM is unchanged. Running the 62K layout leaves MMS unavailable.

The 63K image runs A0:MRECOVER before startup. Recovery and activation are separate. Leave MD0 alone to continue using the firmware RAM disk. To test an explicit claim, first inspect `CONFIG /SHOW` and `ASSIGN /L`. Record any binding you intend to change. M can be an IDE slice. Use an expendable drive letter and an empty disposable MD0. On a fresh test image where replacing M is acceptable, use

```
ASSIGN M:=MD0:
ASSIGN M:=
MMSINIT
STAT MEM DETAIL
```

The first two commands initialize the test RAM disk and remove that binding. Any remaining assignment to MD0 blocks activation. Never automate the sequence in a startup script. If the installer declines, leave the pool unused and review the reason. A failed recovery after interrupted activation may require a firmware cold restart. Avoid further disk access until recovery is verified.

MMS excludes the 8 KiB directory region. The remaining 248 KiB include service storage and metadata. The initial free count is 244,992 bytes and the largest allocation is 244,736 bytes. While active, `CONFIG /SET M RAM` reports the conflict and leaves the assignment unchanged. Application exits preserve the pool. Cold restart requires fresh authorization through another explicit command.
