# A four-byte Banked edition marker

26 December 2026 · [Results](results.txt) · [Client](guard.mac) · [Experimental cold repair](restore.mac)

## Placement and costs

Trial assignment only. Read four bytes starting at FFF8h in the ordinary application view. The bytes 42h 43h 50h 42h spell BCPB. They identify a Banked build that implements this convention. They convey neither the release nor the presence of MMS.

| Application-visible region | cpmsim | RC2014 RomWBW |
|---|---|---|
| FD00h–FFFFh | 768 bytes | 768 bytes |
| FFF8h–FFFBh | 4 bytes of previously unused tail | 4 bytes of zero padding |
| Fixed MMS total | 512 bytes | 492 plus 7 scratch |
| TPA exercised by BIG | 64,512 bytes | 64,512 bytes |
| Free storage service space | 527 bytes | 554 bytes |

On cpmsim the original boot LDIR in src/banked/system.mac copied 02CFh bytes starting at FD00h. The study changes that count to 02FCh, copying 45 additional bytes including the marker. The intervening staged bytes were zero. The entry stack and FFEFh–FFF4h MMS stub remain assigned at the same addresses. The experiment changes the copy count independently of the existing stack boundary. Moving BOUND would change the layout. A production builder must reserve the four source bytes and check the gap at build time.

On RC2014 the application image is already copied in full. See profiles/tpa63/rc2014/src/banked/romwbw/app.mac and install.mac. The marker sits after the FFF0h gateway and 57h A8h at FFF6h and before both words pointing to FFF6h at FFFCh and FFFEh. The ROM and the separate firmware mapping are unchanged. The live EDGES check includes those ten bytes. It does not qualify every external utility that reads firmware data.

## Discovery and limits

DETECT.COM checks HL=0022h from Function 12 and JP FD00h at 0005h, then compares all four literal bytes. Only then does it issue the provisional keyed Function 180 query. It still checks the returned signature and major. This client is 323 bytes including messages and a 128-byte stack, down from 357. Changing the entry instruction targets no longer requires updating the two 15-byte patterns. The client still depends on the public vector location and version prerequisites.

The test is a convention for cooperating software. A foreign system could match, a page-zero interceptor could hide it and an application can overwrite it. Read only with ordinary page zero visible. Unmarked releases, including an old system returning an apparently valid version in the fixture, deliberately skip discovery. The separate CHECK harness still exercises 180 directly on known Banked images. The previous keyed-query collision remains a separate compatibility issue.

## Experiments

* sig0 uses the unmarked factory boot region and the previous simulated reply cases. Both the normal and deliberately mismatched clients bypass the query.
* sig1 marks the boot images before MMS installation. Six paired checks cover initial state, installation, workloads, COLD, reinstallation and the second workload. NEG changes the final expected byte. DETECT sees unavailable or API 1.0. The parent checks cover all 15 private services, mapping and recovery, XSUB, FDF, disk images and four BIG passes. The marker was sampled at entry boundaries. No continuous bus monitoring of the four bytes was performed.
* sig2 flips bit zero of each live byte separately, returns through the OS, runs DETECT, restores that byte and repeats. A final unrepaired flip precedes COLD. cpmsim restores the marker. On RC2014, normal COLD retains the damaged marker. The expected discovery message times out with a skipped reply. This failed recovery is required evidence in report.py.
* sig3 repeats the RC2014 fault case with the COLD branch redirected through F603h–F61Ah in the **system** mapping. This uses 24 of the 61 padding bytes before RECORD at F640h, outside the 768-byte application region and outside MMS. It uses the page recorded at F412h, writes the marker through BFF8h and restores page 62 before jumping to the existing cold handler. No general integrity recovery is claimed.
* sig4 repeats the full RC2014 regression with the cold helper. The two approaches should be costed separately. Passive identification requires only the four bytes and boot placement. Recovery after damage uses additional private code.
* The same DETECT binary ran twice on each previous non-Banked control, including Standard's RomWBW engineering image on two emulators. See [input origins and setup](../mmssafe/README.md). These were emulator tests only.

## Reproduction

From tools/studies use the parent mmssafe environment and dis4 controls, with a fresh SAFE directory holding the same inputs. Set STUDIES to the absolute tools/studies directory. Use only disposable media. All edits are to generated study copies. Leave Python assertions enabled.

```sh
set -e
cd "$SAFE"
python3 "$STUDIES/mmssig/make.py"
for target in cp22 cp3 cpstd rc22 rc3 rcstd
do
  python3 "$STUDIES/mmssafe/controls.py" "$target" > "$target.out"
done
FORCE_RC=1 python3 "$STUDIES/mmssafe/controls.py" rcstd >rcstd.rc
cd "$STUDIES"
for v in cp rc
do
  N=sig0 bash mmssig/test.sh "$v" extra >"$SAFE/$v.old" 2>&1
  N=sig1 bash mmssig/test.sh "$v" strict >"$SAFE/$v.log" 2>&1
done
N=sig2 bash mmssig/test.sh cp strict fault >"$SAFE/cp.fault" 2>&1
if N=sig2 bash mmssig/test.sh rc strict fault >"$SAFE/rc.fault" 2>&1
then
  echo "Unexpected repair in passive RC control"
  exit 1
fi
N=sig3 bash mmssig/test.sh rc strict fault restore >"$SAFE/rc.3" 2>&1
N=sig4 bash mmssig/test.sh rc strict normal restore >"$SAFE/rc.4" 2>&1
python3 mmssig/report.py
```
