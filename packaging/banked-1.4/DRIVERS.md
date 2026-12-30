# BetterCP/M Banked 1.4 · Optional driver media

The ordinary factory disks, standalone image and slice installers keep their existing boot and memory policies. The separate `drivers` directory contains the matching driver-aware systems for emulator use. Extract to a new folder. Work on copies. Keep the original ZIP and your existing working disks intact.

## Choose the matching system

- `62-basic` provides 62K with the BASIC console and no fixed MMS module.
- `63-basic` provides 63K with MMS and the BASIC console.
- `63-tcap` provides 63K with MMS and terminal selection. It starts in BASIC.

The cpmsim kit includes all three. The RomWBW kits include 62-basic plus 63-basic in the ordinary editions or 63-tcap in the MMS editions. The ordinary factory 63K system and the optional 63-basic driver system differ in MMS support. Selecting a driver-aware image does not load or bind a driver.

In each profile, `complete.img` is the system alone. `providers/drivers.img` is the same bootable system with the matching providers and DVR.COM installed. RomWBW also has an alternate `providers/sio.img`. Start with a copy of the appropriate provider image. Never mix RSX files across profiles. The packaged system maps describe these individual images, not the factory dual-boot layout.

## cpmsim

In a fresh, separate extraction before its first launch, copy the chosen provider image over **that extraction's** factory disk. For example, run these commands from the extracted kit directory for 63K with terminal selection.

```sh
cp drivers/63-tcap/providers/drivers.img factory/mms/drivea.dsk
sh Start.command mms
```

For 62-basic use factory/62/drivea.dsk and the 62 argument. For 63-basic use factory/63/drivea.dsk and the 63 argument. The launcher uses an existing working disk under state if one exists. Keep existing sessions separate. PORT provides file-backed printer and auxiliary output. At the guest prompt try

```text
RSX LOAD PORT
DVR A
PIP LST:=BANKED.TXT
DVR X
RSX UNLOAD PORT
```

## RomWBW emulator

The optional systems are single HD512 volumes, 8,519,680 bytes each. Use the supplied matching .ide file with the RC2014 EmulatorKit IDE emulator. It wraps the provider volume in the 1,024-byte EmulatorKit header. Boot the IDE unit at slice zero. Do not flash an IDE file, substitute these volumes for an HD1K or Combo slice, or use them with the factory installer. Use blank emulated MD0 only for MMS activation and follow MMS.md. The 62K image has no fixed MMS.

- For an ACIA console use drivers.ide with CTC enabled. TIME uses HBIOS GETTIM. CTCH needs exclusive use of the CTC vector register and channel 3.
- **Use sio.ide only on the alternate SIO emulator with both channels configured by firmware and channel A as console. Never use SIOB on an ACIA console. The ports overlap.** On the SIO configuration select B with RSX LOAD SIOB followed by DVR B. DVR A is refused for this provider.
- Load TIME first on the 63K RomWBW system. To use the clock service, run RSX LOAD TIME. It reports BCD seconds or FFh on failure through the service interface.

## Output recovery

DVR A selects printer output, DVR B selects auxiliary output and DVR X returns to the screen. Unbind before unloading. For the raw LIST prompt press Ctrl-] then R to retry or Ctrl-] then S to skip. Use the prefix for each answer. Ordinary letters remain input. Double the prefix for a literal Ctrl-]. The eighth queued key triggers automatic Skip and intended output can be lost.

The limit is seven cumulative admissions per session. Unloading does not restore an admission. The qualified storage path is synchronous, single-caller HD512. Physical devices and 62K TCAP are outside this qualification.
