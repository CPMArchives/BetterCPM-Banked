# Where the Banked CPX path diverged

28 December 2026 · Historical audit and cpmsim reproduction

## Finding

The first Banked launch experiment explicitly left disk reconstruction open. The interactive console followed with an empty CPX profile. A later build supplied PROMPT directly. The December 19 utility exposed a missing service. Replacing that utility alone cannot restore the feature.

The evidence supports an incomplete port in the examined line. No working Banked release with the Standard dynamic management service, commit disabling that service, or authorization to abandon it permanently was located. This cannot exclude a separate unexamined build. The scope limit was explicit for the experiment. The reason it persisted into later releases is not documented by the evidence reviewed.

## Timeline

| Revision | Evidence |
|---|---|
| c682c5b8, parent of the launch experiment | Standard's src/system/extens.mac routed function 176 to configuration control. src/bios/config.mac and src/system/command-stage2.mac were already present. tools/run_validation_cpmsim_managers.py exercised RCP removal, reload and the resident DIR banner. Source and test presence alone do not prove an individual run. |
| f7852861, December 14 | docs/engineering/2.0-CCP-LAUNCH.md records one synthetic shutdown callback. It excluded CPX initialization and disk reconstruction and retained the CCP on restart. |
| 1d33015f, December 14 | docs/engineering/2.0-CONSOLE.md explicitly describes an empty profile. The test targeted interactive launch, history and a 62 KiB transient. |
| 035a7f64, December 16 | src/banked/console.mac resumes the retained CCP. Its empty-profile comment records the original scope. |
| 4d7ccef5, December 17 | tools/build_banked_commands.py inserts P_COLD and initialization at CCP restart. src/banked/prompt.inc supplies the PROMPT descriptor as the prospective head. Independent CCP installation and dispatch work here. No disk-selected CPX chain follows from this. |
| 6611fa77, December 19 | src/banked/cpx-profile.mac reports unavailable operations and warns of false success. Its broad comment about callbacks predates this audit and is not evidence that PROMPT was absent. |
| PR #85 | Separate experimental guest loader with XL and XU, BCPX v1 samples and borrowed TPA. Demonstrates placement. It does not replace the released Standard checked carrier path. |

## Paired control

Use disposable copies. The Standard control is the December 18 v1.4.1 cpmsim kit, a verified reference released **after** the December 14 fork in behavior. Its profile handler and stage-two source match c682c5b8. The archive SHA-256 matched the release checksum, 6ab88a95cf6c4afeb9efc3127048eef3ee272df03cdcaf687edf8a5e066cb8ad. The distribution disk hashed to cdfd13bfc7987592afc533d94f8ee07e4806623630c533e4783256835a5c1d46. A system-tracks-only development image was excluded because it lacked a populated filesystem.

The Banked control is the unmodified plain 63K integration input to PR #85, before replacing the CCP, SHA-256 79d968611e1187cbc516cb6781d3151c32e077fd8614ff16f9b0db9fed03f3de. Its initial disk carried CPX.COM and DIR.COM. This is not a fresh main build. Only test copies received the query programs.

| Test | Standard v1.4.1 | Banked 1.3 integration control |
|---|---|---|
| CPX LIST | RCP.CPX | Fixed profile |
| CPX UNLOAD RCP and LIST | Empty profile | Unavailable |
| CPX LOAD RCP and LIST | RCP.CPX | Unavailable |
| DIR /VER | Resident 021-dev, transient 018-dev after unload, resident 021-dev after reload | Transient 018-dev |

The second comparison used identical COM probes on both machines. CALL 5 with C = 176 and DE pointing to a 12-byte request. The probe prints A, then all twelve returned bytes in hexadecimal. Each row starts a separate transient. The request carries version, operation, index zero, detail zero and an eight-byte stem. Enumerations used eight question marks and mutations used space-padded RCP. The version 2 row deliberately tests an unsupported **request** version, independent of the carrier format.

| Sequence | Standard | Banked |
|---|---|---|
| Version 1, enumerate index 0 | 01h, RCP | 00h, unchanged |
| Version 2, enumerate index 0 | FFh, unchanged | 00h, unchanged |
| Version 1, unload RCP | 00h | 00h |
| Enumerate and DIR /VER | 00h, transient | 00h, transient |
| Version 1, load RCP | 00h | 00h |
| Enumerate and DIR /VER | 01h, RCP, resident | 00h, transient |

The trap is observable. Both mutation results look successful in isolation. The probe confirms a changed entry and dispatch only on Standard. The Banked public function path lacks the Standard 176 handler. Its unsupported-selector fallback returns zero. The fixed utility correctly refuses to present that as a successful load.

## Restoration boundary

| Facility | Disposition |
|---|---|
| Manager requests and inventory | Reuse Standard's versioned name requests, ordered enumeration and idempotent duplicate load and absent unload behavior. Adapt banked request transfer and table ownership. Standard allows four names. The prototype's eight slots and duplicate rejection are not compatibility precedents. |
| Image reconstruction | Start with the checked stage-two loader, carrier validation, relocation and optional failure handling. The extracted Standard RCP starts 42 43 50 58 02 01 01 00. The experimental v1 loader does not establish v2 compatibility. |
| CCP dispatch and lifecycle | Retain working PROMPT. Reuse the shared CPX initialization, rollback, dispatch and reverse shutdown semantics. Verify all actual transfer paths, including GO and JUMP, rather than inferring coverage from shared source. |
| Warm return and state | Preserve the installed selection across a transient and rebuild placement-dependent addresses. Standard stores an ordered name table. Its RCP descriptor has zero init and shutdown entries. No general automatic preservation of arbitrary package variables was established. Treat that as a separate proposal. |
| Memory | Retain the cached placement study, 63K TPA, 62K fallback and 512-byte fixed MMS limit. Standard's flat address and overlay assumptions need adaptation. |

The regression test for a correction must show both membership and handler changes, including a failed load with the previous commands intact. Test on both platforms with the release carrier, verify PROMPT, repeat after the maximum COM, and include the EDR-0257 test with duplicate transient utilities outside the search path. Prove actual capability before reporting success. This audit records a failing control for future restoration. It does not qualify a fix or repeat the historical test on RomWBW.

## Query fixture

Assemble at 0100h. Vary the four request forms as described above and keep the programs on disposable disks.

```asm
        ASEG
        ORG 0100H
        LD DE,REQ
        LD C,176
        CALL 5
        LD HL,RESULT
        LD (HL),A
        LD B,13
LOOP:   PUSH BC
        PUSH HL
        LD A,(HL)
        RRCA
        RRCA
        RRCA
        RRCA
        CALL HEX
        POP HL
        PUSH HL
        LD A,(HL)
        CALL HEX
        POP HL
        POP BC
        INC HL
        DJNZ LOOP
        JP 0
HEX:    AND 15
        ADD A,90H
        DAA
        ADC A,40H
        DAA
        LD E,A
        LD C,2
        JP 5
RESULT: DB 0
REQ:    DB 1,0,0,0,'????????'
        END
```
