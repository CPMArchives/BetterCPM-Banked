# Banked TCAP region client

Run `MONITOR DEC` on a DEC Special Graphics host, or select `MONITOR ANSI` or `MONITOR VT52` for ASCII borders. Then run `TDEMO`. Press **T** for Tools, then **Enter** for System information. **D** shows display details. **Esc** uncovers one layer and **Q** exits from any level. At the desk, **F** shows sample file information, **V** shows display details and **H** opens keyboard help. The directory and 63K label illustrate the test profile. The demo leaves files untouched. On BASIC it prints a message and leaves the display alone.

The Z80 example includes [tcap2.inc](../../../src/utilities/common/tcap2.inc) and [regions.inc](regions.inc). Place both files on the assembler include path. The library is synchronous, single-client and non-reentrant. It uses ordinary BDOS output for text. Keep unrelated console output and input echo out of the drawing interval.

## Calling convention

Check **A** after every call. Zero indicates success. Read the byte at TR_ID for the active token after a successful begin, push or pop. Pass the token in A to the other drawing routines. Keep each layer's own token with its event handler. Callers should save registers they need across library calls.

| Routine | Additional inputs | Effect |
| --- | --- | --- |
| TR_BEGIN | None | Discover a paired provider, require 24 × 80, initialize normal rendition, clear the screen and create a full-screen root |
| TR_VIEW | B,C top and left, D,E height and width | Restrict root drawing and scrolling to a screen rectangle without erasing it |
| TR_WRITE | B,C relative row and column, DE text, L byte count, H style | Write at most the visible remainder of the row and leave the cursor at the start of the span |
| TR_SCROLL | None | Scroll the active rectangle up one row, blank the bottom row and preserve the cursor |
| TR_PUSH | B,C absolute top and left, D,E height and width | Save and clear a popup, up to 10 rows by 48 columns, and give it focus |
| TR_POP | None | Restore the covered cells and the previous layer's cursor and focus |
| TR_END | None, no token required | End the entire session, leave normal rendition and retire all tokens |

All coordinates are zero-based. Only the top frame can draw. Only the root can change the viewport. A popup may straddle a viewport edge but must fit on the screen. Two popups can overlap. A zero-length write at a valid location has no effect. Supply a readable source for every visible byte, separate from the library's mutable storage. Bytes outside 20h–7Eh become question marks. A dollar sign prints literally. Style 0 is plain. Style 1 uses strong rendition if advertised, otherwise plain.

Style 2 marks a border span. Use a hyphen and a vertical bar for straight lines, braces for the upper left and right corners, angle brackets for the lower left and right corners, a caret for a downward tee and a tilde for a rightward tee. These tokens remain ordinary punctuation in styles 0 and 1. Other printable characters in a border span are plain text. Controls and high bytes still become question marks. Keep arbitrary file names and user data in text spans.

The client queries the private Banked MCON graphics selector after paired discovery. DEC supplies one bounded stroke per call. ANSI and VT52 fall back to hyphens, bars and plus signs. Screen storage keeps logical strokes across scroll and pop. Applications do not issue terminal escape sequences. The portable TCAP 2.0 facts and operations are unchanged.

Status 1 indicates unavailable or refused access. Status 3 indicates invalid coordinates, style or dimensions. Status 4 indicates a stale or covered token, illegal stack operation or capacity refusal. The root and every successful push consume one of 255 tokens. Popping never recycles one. Restart the client after exhaustion. On an output failure stop drawing and reacquire a fresh screen. The model cannot recover arbitrary external changes.

## Ownership and cost

TR_BEGIN takes over a blank screen. TR_END does not reconstruct what preceded TR_BEGIN. Pop all frames first if their restoration matters. Only the cooperative calls honor viewport and focus rules. They do not intercept direct writes or preserve state between programs.

The assembled library uses 914 bytes of instructions and tables, 34 bytes of metadata, 1,920 bytes for cells and 1,024 bytes for saved regions. The shared helper adds 159 bytes. The demo totals 7,538 bytes before CP/M record padding. All storage belongs to the transient.
