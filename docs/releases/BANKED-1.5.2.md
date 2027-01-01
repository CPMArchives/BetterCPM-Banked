# BetterCP/M Banked 1.5.2

This maintenance release corrects the system version shown at startup. In 1.5.1
the console and INFO could display 1.4 even when VER correctly identified the
installed system. The RomWBW banner also carried an old development label.

The boot banner, INFO, VER, VER /V, BANKED.TXT and STAT MEM now identify the
same Banked release. Independently versioned utilities and the underlying core
keep their own versions. The 1.5.1 file-association correction and command-reader
interfaces are unchanged.

Back up your disks and verify the ZIP against SHA256SUMS. Extract a complete
kit into a fresh directory. Do not mix system files or reuse an old cpmsim
working disk to test the new system. Transfer personal files separately.
For a supported RomWBW slice upgrade, use the matching HD512 or HD1K native
installer. Keep MMS away from live MD0 data. The Standalone image replaces
an entire disk layout. The SDK contains development files and cannot boot.

Wait for startup to finish. Check the version with VER /V and the memory
layout with STAT MEM. Independent utilities can still show earlier versions.
The existing timer and paced serial input limits apply. Tests use emulators
and do not establish physical hardware compatibility.
