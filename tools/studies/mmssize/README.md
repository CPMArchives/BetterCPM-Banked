# Marginal storage cost of MMS services

26 December 2026. Offline Z80 assembly against commit cedc89fc26d6b0a0dd4531faac4216f867806cb2. No change to approved services. [Assembler results](results.txt) list the total reduction followed by the included private data reduction in bytes. A baseline tuple gives the linked body including overlay and the DATA0-to-DISPATCH subregion. Excludes fixed-address platform helpers, padding, Bank 0, transient clients and installer code.

| Removed entry or group | Q6 cpmsim | Q6 RC | Q9 cpmsim | Q9 RC |
|---|---:|---:|---:|---:|
| ALLOC | 3 | 3 | 0 | 0 |
| FREE | 4 | 4 | 7 | 7 |
| READ | 18 | 18 | 18 | 18 |
| WRITE | 16 | 16 | 30 | 30 |
| RESERVE | 4 | 4 | 21 | 21 |
| TRANSFER | 21 | 21 | 24 | 24 |
| FREEALL | 36 | 36 | 22 | 22 |
| INFO | 37 | 37 | 62 | 62 |
| QUERY | 20 | 20 | 34 | 34 |
| COPY | 260 | 260 | stub | stub |
| FILL | 22 | 22 | stub | stub |
| RESIZE | 126 | 126 | stub | stub |
| MAP and UNMAP | 172 | 189 | absent | absent |
| MAXALLOC | absent | absent | 377 | 377 |
| Owner report | absent | absent | 46 | 46 |
| COPY and FILL | 289 | 289 | stubs | stubs |
| COPY, FILL and RESIZE | 415 | 415 | stubs | stubs |
| READ and WRITE | unmeasured | unmeasured | 149 | 149 |

Each variant starts over. Preserve operation numbers and existing packet fields. Redirect retired jump slots to ERROR and remove selected branches and private data. The two prototypes implement different subsets. Neither is a full production image. No amount in this table increases the 63 KiB TPA or reduces the 512-byte fixed slot. The benefit is space for other banked code within the reserved region. No bank is released. No estimate of replacement client code is included.

[Q6](../mmsmap/README.md) contains the twelve Q5 operations and the mapping pair. The cpmsim linked body uses 1,989 bytes before the fixed 58-byte helper and pad. RC uses 2,007 bytes. Removing COPY also removes SAVED (128 bytes) and BACK (one byte). Removing FILL with it eliminates seven more shared bytes beyond the two independent cuts. RESIZE alone removes two private words. QUERY still serves internal callers even if the external QCALL wrapper is removed. Mapping is mandatory and the pair measurement is for comparison only.

[Q9](../mmscoexist/README.md) uses 2,998 bytes per profile plus a separate cpmsim helper. Its read and write paths are single-byte probes. It has no mapping pair, and three operation slots already point to ERROR. ALLOC remains reachable through RESERVE. PREDICT implements MAXALLOC and retains shared conversion and scarcity planning when removed. OWNERS shares traversal with FREEALL. The 1 KiB caller buffer is transient. Removing either service alone leaves the traversal. Code and data shared with other operations cannot be counted twice.

Run `bash mmssize/run.sh` from tools/studies with Python 3.11 or later and z80pack z80asm in PATH. The script generates sources in a temporary directory and uses the existing assembly helper. Source line ranges and labels in measure.py are revision-specific. Assembler success verifies linked size only. These variants have no adjusted installer, capability advertisement or runtime qualification. They are not boot images or minimum possible implementations.
