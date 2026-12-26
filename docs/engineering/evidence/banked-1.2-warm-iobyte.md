# Banked 1.2 warm-start verification

26 December 2026 · [Product revision 81e15c92](https://github.com/CPMArchives/BetterCPM-Banked/commit/81e15c92cdca8c2683b385a98ed7ac6294aecb34)

The pre-fix 62K cpmsim control printed VISIBLE and timed out waiting for the next prompt. The same guest passed after the correction. Each run below checked a direct warm jump, BDOS termination, explicit Function 8 restoration, a direct write of BDh, the next program's inherited byte, a silent exit and the inherited byte again.

| Emulator | Image | Layouts | Result |
|---|---|---|---|
| cpmsim | Factory | 62K, 63K, 63K with MMS | 21/21 |
| RCZ80_std | Ordinary USB | Manual 62K and automatic 63K | 14/14 |
| RCZ80_std | MMS USB | Manual 62K fallback and automatic 63K | 14/14 |

Run these commands from the project root with paths to the emulator and disposable test inputs. Use the same commands for each corresponding image.

```sh
python3 tools/test_banked_warm_iobyte.py "$CPMSIM" "$DRIVE_A"
python3 tools/test_banked_warm_iobyte.py "$RC2014" "$USB_IMAGE" --rom "$ROM" --tpa 62
python3 tools/test_banked_warm_iobyte.py "$RC2014" "$USB_IMAGE" --rom "$ROM" --tpa 63
python3 tools/test_terminal_exit.py
```

## Integrated results

- All 29 MMS integration cases passed on the rebuilt media. All 16 Phase F deployment cases passed, including the C and assembly clients.
- Eight fresh installation and upgrade combinations passed using HD1K and HD512. Interrupting at write 2452 on HD1K and 2420 on HD512 left no boot record on the partial target. Both whole-image restorations matched the original checksums before reboot.
- All 15 cpmsim storage and XSUB probes passed. Both packaged ordinary profiles, the MMS launcher and the 63K to 62K to 63K layout sequence passed.
- One ordinary launcher run exited before the test reader consumed the halt marker. An unchanged retry passed. A separate terminal fixture reproduced loss of queued output after child exit. The revised reader consumed buffered data, still rejected an absent marker and passed the launcher suite.

Two staged builds produced identical hashes for the six packages. Only the release note and manifest changed between the guest-tested archives and the final packages. The product inputs were checked against repository blobs in a reconstructed source tree. Physical hardware and release approval are outside this check.

## Final package SHA-256

```text
7c91ec565cda8dcd00467a4f0a33245373369481b177d7c120fd902af869f7ac  BetterCPM-Banked-1.2-SDK.zip
3d41098ba4c2e2b1dbd3ed78b5986aedc062e87f46c01694cbbd8ff8061ffd66  BetterCPM-Banked-1.2-Slices-MMS.zip
83b94ae390ee194447c6b2fc34979f60f729a2d8c18250779c5b3942a9b5e2ef  BetterCPM-Banked-1.2-Slices.zip
a31c7fc027af7c995228ba3849ebbd8c7ce7d2f9b038224757f9377175549730  BetterCPM-Banked-1.2-Standalone-MMS.zip
3dbd88ad7482262563bfa206d7ba295f3db76c8902a1944f229d1444cd5ac1cd  BetterCPM-Banked-1.2-Standalone.zip
87528d636b2f5a3a1dffe39814aee61cbc02f3b6188529dc3b5503d333f7edac  BetterCPM-Banked-1.2-cpmsim.zip
```
