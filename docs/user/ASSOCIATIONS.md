# Opening files from the Banked command prompt

The optional association build includes CONFIG and ECP.COM on A0. Start with `CONFIG /ASSOC` to list the saved mappings. A new installation has an empty list. Use `HELP ASSOC` for a short reference.

## Register a handler

If your editor is installed as A0:EDIT.COM and expects its input in the current directory, enter the following commands.

```text
CONFIG /ASSOC TXT C EDIT
B7:NOTES.TXT
```

EDIT runs in B7 and receives NOTES.TXT. On return the command processor restores your previous drive and user area. A file created with a relative name during the edit stays in B7. The editor must be installed separately. You supply its COM stem without a drive or extension.

| Mode | What the handler receives for B7:NOTES.TXT from A4 | Where a relative output file goes |
|---|---|---|
| B | B:NOTES.TXT in A7 | A7 |
| C | NOTES.TXT in B7 | B7 |

Use B for programs that accept drive-qualified filenames and should keep the caller's drive. Use C for programs that expect their working files beside the document. The caller, the handler and the document can all reside in different directories.

For SUBMIT-compatible scripts, use `CONFIG /ASSOC SUB S SUBMIT`. Typing `B7:JOB.SUB TEST` passes the drive and stem to SUBMIT. The script is read from B7. Its commands run from the caller's original directory. A pending or unfinished queue can produce `QUEUE BUSY`. Let existing work finish before trying again. An existing stage can also survive an interruption. Preserve it for inspection.

## Change a mapping

| Command | Effect |
|---|---|
| `CONFIG /ASSOC` | Show all mappings, including disabled ones |
| `CONFIG /ASSOC TXT B EDIT` | Create or replace the TXT mapping |
| `CONFIG /ASSOC TXT 0` | Disable TXT while retaining its settings |
| `CONFIG /ASSOC TXT 1` | Enable TXT again |
| `CONFIG /ASSOC TXT -` | Remove TXT |

List rows use fixed columns. In `CTXTEDIT    1`, the first character is the mode, the next three hold the extension, the next eight hold the handler name, and the last digit indicates whether the entry is enabled. Short names are space padded. This profile accepts one to three letters or digits for an extension and one to eight for a handler. COM is reserved. Two entries are reserved for ZEX and SUB, with seven additional entries for documents. A ZEX interpreter must be installed separately. Use S only for a processor that accepts the SUBMIT calling convention.

## How the command processor chooses a file

1. Normal commands and COM files retain priority across the entire search path.
2. For a bare name, enabled scripts are tried in the current directory and then along PATH. ZEX precedes SUB within each directory.
3. A single matching document in the working directory opens. If several match, type the extension to resolve `AMBIGUOUS`.

A drive or user qualifier restricts lookup. An explicit extension restricts type. A selected handler that fails to launch ends that lookup. The expanded handler command may occupy at most 123 characters, including the handler name and arguments. A shell's own input limit remains 125 characters.

## Nested commands

A chain of commands can use four resolver or script admissions and two script levels. Native commands can still run when the resolver allowance is spent. If you see `ECP budget`, return to a fresh prompt and run the remaining commands separately. After `SH IO`, check the system disk before restarting the shell. Pending commands are cancelled on that failure.

## Saved settings and recovery

All users of the same system disk share A0:ASSOC.CFG. CONFIG writes a replacement to ASSOC.NEW, closes it, saves the old file as ASSOC.BAK, and renames the replacement. An existing temporary or backup file blocks another edit. If CONFIG reports an association registry error, preserve all three files before recovery. Use a verified good backup if needed. The checksum detects accidental changes. Renames do not guarantee recovery after loss of power.

Keep CONFIG, ECP.COM and the command processor from the same build together. No separate enable command is needed. The optional shell service can be installed with `RSX LOAD SHELL`. File associations also work without an installed shell.
