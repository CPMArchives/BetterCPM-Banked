# Banked console follow-up, 26 December 2026

Tested the Banked 1.2 guest built from 81e15c92 with the diagnostic change in this PR. The release branch subsequently added host tests and evidence through b223f7bc. No guest sources changed between those bases. The release branch already includes the monitor routing and warm IOBYTE fixes.

| Capture | Profile | Input SHA-256 |
| --- | --- | --- |
| br62 | cpmsim 62K | ab8aaff0d4fdb79ca2d2aaec569d8f1f84b9c94cdfeb5a988289698d4b77bff2 |
| brplain | cpmsim 63K | c306c7b0f7c87649c4078234002a2ed529bcf8d91faafba669f28ddfe385c0f5 |
| br63 | cpmsim 63K MMS | c48947e40da96806056ef1b00af611245b9ede39c53f2552022d40ea50d9d112 |
| brr62 and brr63 | RC2014 RomWBW dual USB | 6859bee9f688284f838c345bf247ef812bd373b233245ecb57471069618b2ca3 |

The earlier d35c1801 trial returned a leading LF before the question mark. The assertion now checks every byte. Moving padding beyond the message terminators leaves the command buffer and MMS offsets intact. A suppressed LF also made the prompt join XYZ on that trial. The upstream routing correction resolved it on all three cpmsim images. Both silent-output probes used the repository PTY driver because pexpect was unavailable. One plain 63K startup timed out and passed on repeat.

The five captures include warm return tests and direct guest checks. The cpmsim captures include interpreter and renderer checks with an in-memory screen. The Journal emulator previously threw Error: Bank 15 on the 1.2 MMS system disk. The corrected emulator also booted both historical 1.1 images and ran VER without changing their original cursor behavior. No live media or website was deployed. Browser layout, focus and keyboard events remain unverified because local URL navigation was blocked and a local HTTP listener could not be opened. Physical hardware is unavailable and outside the requested scope.

All 16 distribution tests passed. The inherited package metadata describes qualified Standard 1.3 components. The qualification branch checks the frozen heading and all six declared ED targets. Neither the package metadata nor the Banked guest identity changed. The guest reports Banked 1.2. The cpmsim full MMS run passed with 122240 free bytes and verified FDF. Parallel RC2014 emulation exceeded the original startup and maximum-size program timeouts. The longer waits retain the same output comparisons.

The 62K fallback and 63K MMS clean runs both passed on rerun. The former exercised MAX62 and refused the oversized program. The latter checked 64512 bytes before and after cold boot, MD0 recovery and repeated initialization on private media. The release branch retains its existing 512-byte MMS slot. These results cover the console changes and associated regressions only.
