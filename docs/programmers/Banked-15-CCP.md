# Banked 1.5 command interfaces

This interface applies to the matched 1.5 composition. The absolute entries below belong to this build only. Do not install the manager or reader on an older host. See the [operator guide](../user/CCP-15-TRIAL.md) for commands and recovery.

## Command acquisition

The session host owns command expansion, aliases, variables, directory lookup, PATH, PROMPT, history, both stacks, CPX dispatch and transient return. A replacement runs in Bank 0 at an acquisition boundary. Use the shared reader to acquire the line, transform it if needed and return to the host with RET. Do not bind a second environment or keep a private copy of the history cursor.

The file is a single 128-byte record on A0, with an alphanumeric stem of one through eight characters and extension CCP. DEFAULT selects the built-in reader.

| File offset | Contents |
| --- | --- |
| 0–2 | ASCII BCP |
| 3 | Version 1 |
| 4–125 | Entry at 298Eh, including any data and padding |
| 126–127 | High then low byte of CRC-CCITT, initial FFFFh, over bytes 0–125 |

The working record starts at 298Ah and the staging record at 2A0Ah. CALL 1EB0h uses the current reader services. On return, 3CF7h holds the count and 3CF8h starts the line, up to 127 bytes. Preserve the call stack and the host bank mapping. [MINI](../../tools/ccp15/mini.mac) rewrites SHOW followed by a space. The [media builder](../../tools/ccp15/compose.py) assembles it and appends the check bytes. The loader selects validated code only. There is no isolation from a faulty trusted reader. This interface does not hot-swap the entire offline BCP1 host.

## Reconstructible packages

Use a BCPX2 carrier with the public zero binding or the matched Banked private binding for RCP. A full transient may overwrite all code and data in the assembled chain. Cold start supplies RCP as the first requested name. Reconstruction loads carriers from A0 on demand and reuses a valid chain. The first CPX lookup can therefore perform disk I/O. Keep the files present.

The relocated descriptor contains four little-endian words at offsets 0, 2, 4 and 6. They identify the next module, dispatch, initialization and shutdown respectively. An absent lifecycle entry is zero. Initialization receives HL pointing at the module base. Return A zero for success. Initialize in profile order and release resources in reverse order. If initialization fails, the failing module must have cleaned up its own partial effects. The host rolls back completed initializers. A warm boot from an initializer abandons the call stack. The pending profile can be restored, but external effects cannot be unwound automatically.

A command handler receives DE pointing to the uppercase command and B giving its byte count. Preserve SP, IX, IY and the command buffer. Return carry set to consume it, clear to continue the chain. Normal shutdown runs before reuse of transient space. Reacquire state on every command that needs it.

### Mutable bytes

A cooperating command handler can CALL 3990h with HL pointing to its own eight-byte uppercase, space-padded **file stem**, DE a nonzero schema and B the requested length from 1 through 124. Carry set means failure. Otherwise HL points at the first payload byte. Treat other registers and flags as volatile. The host initializes new records to zero and resets the record if the schema or length changes. Never cache the pointer across dispatch, unload or replacement. Do not call this service during initialization or shutdown.

State belongs to the session profile. An unload retires the record and compacts the remaining entries. Replacement commits a fresh record only after successful initialization. The host does not migrate data between different packages. All four positions have backing even at seven optional RSXs. This interface relies on trusted code using its own stem. See the [executable example](../../tools/ccp15/direct.py) in fixture and the [state service](../../tools/ccp15/state.inc).

### Profile requests

Prefer the matched CPX command for disk, size and binding checks. CALL 5 with C set to 176 and DE addressing a 12-byte request manages the ordered names. Byte 0 holds version 1. Byte 1 selects the operation. Byte 2 holds the zero-based index where applicable. Set byte 3 to zero. Bytes 4–11 hold the padded uppercase stem.

| Operation | Meaning | Result in A |
| --- | --- | --- |
| 0 | Enumerate an index, returning its name in the request | 1 for an entry, 0 at end |
| 1 | Append a name | 0 for accepted or present |
| 2 | Remove a name | 0 for accepted or absent |
| 3 | Exchange one occupied position for a distinct, unlisted stem | 0 for accepted |

FFh denotes refusal. Acceptance describes a profile request. The callbacks run on reconstruction. An append may form a pending suffix. An exchange saves the previous name and requires no other pending change. On callback failure or interrupted callback entry the host reverts the pending change. Keep the prior file until the new package has executed successfully. Overwriting the previous file bypasses recovery. The manager presents one-based SWAP1 through SWAP4. Existing clients can continue to use operations 0–2. The [historical probe](../../tools/ccp15/query.mac) reports the result byte and all twelve request bytes.
