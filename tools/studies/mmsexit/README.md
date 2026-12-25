# Q7.7 · Controlled mapped exit through BIOS

This isolated experiment follows [mmsabort](../mmsabort/README.md). See [verified trace excerpts](RESULTS.md). Use the same disposable images, expanded binaries and environment as [mmsfast](../mmsfast/README.md), with assertions enabled. From a fresh disposable tools/studies copy run each once.

~~~bash
bash mmsexit/test.sh cp
bash mmsexit/test.sh rc
~~~

## Path

The test checks for JP at FD06h. After successful mapping validation the dispatcher saves the target word and substitutes a trampoline over the dormant allocation entry. It loads HL and jumps through the existing gate without a push. Normal UNMAP restores the target. An OS-directed exit reaches FD06h either by RET with that address explicitly placed on the stack or by JP with SP set to 0008h. This does not intercept JP 0 or convert an arbitrary RET into an exit.

The banked handler selects the service pages and sets SP to WINDOW+128. Only FREEALL's release path is live. Its common code ends before WINDOW+96. The last 32 bytes overlap dormant transfer code and are disposable. A5h fill measures the deepest changed byte, not a proof of maximum depth. After checking ACTIVE and comparing saved owner with a fixture session byte, the handler refreshes the overlay, calls FREEALL, clears the lock and restores and compares all 128 bytes without further stack use. It restores the saved BIOS target and jumps through the original FD06h vector with application pages restored. The low client landing at 0103h is poisoned with HALT. CCP must accept the next verifier command.

The high client first exercises normal UNMAP, remaps, tests incorrect UNMAP and busy rejection, then overwrites AA00h–BFFFh including the request and previous stack area. Two owner-1 objects disappear on return. At full occupancy 253 owner-1 objects disappear on direct jump. The verifier checks stale handles, a second owner's surviving handle and 128 bytes of value 73. The last cycle within each boot also checks handle 258, releases the survivor's allocations and allocates, queries and releases 8 MiB. This is capacity testing. Storage commands and BIG run before the exit pair on each boot.

## Limits

Only the previously saved BIOS continuation is used. The fixture assumes it is valid, serializes under DI, and represents the OS identity with a fixed byte. STOPX halts on detected inconsistency. Production must define identity provisioning, vector validation and restoration during interrupted transitions, stack bounds, error fallback and interrupt latency. Extension chains, parent shells, NMI, damaged OS state and hardware remain unqualified. XSUB is displaced. No production files or firmware changes are needed for these trials.
