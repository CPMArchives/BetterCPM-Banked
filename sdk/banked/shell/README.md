# SHLL 1.0 candidate SDK

Build an ordinary Z80 transient at 0100h. Put `INCLUDE shell.inc` after its code and data and before END. The supplied examples assemble with z80asm. Work in a fresh directory with these files together.

```sh
z80asm -fb -oMENU.COM menu.mac
z80asm -fb -oFILES.COM files.mac
z80asm -fb -oservice.bin service.mac
python3 leaf.py pack SHELL SHLL service.bin SHELL.RSX --large --fixup 1
```

The packaged kit includes the service source and packer. From a checkout use src/banked/shell/service.mac and sdk/banked/leaf.py. For the two control commands prepend `OPCODE EQU 133` or `OPCODE EQU 134` to control.mac for WAKE or SHCLEAR, respectively. Install only on the matching shell-enabled CCP and manager.

## Calling convention

| Action | SDK call | Contract |
| --- | --- | --- |
| Register or claim | CALL SHOPEN | Test carry first. Carry means refusal. Z means a new frame with zeroed state. NZ means the CCP reloaded this shell and the call claimed its return. |
| Run | CALL SHRUN | HL points to a byte count followed by 1–125 printable ASCII bytes. Text is copied before transfer. |
| Pause | CALL SHPAUSE | Save SHSTATE and make the ordinary CCP available until WAKE or SHCLEAR. |
| Exit | CALL SHEXIT | Pop this level. The next parent is eligible after earlier command sources drain. |
| Wake | WAKE.COM | Resume the top paused shell. Refused when no shell is paused. |
| Clear | SHCLEAR.COM | Discard all frames and unpublished work. Repetition is harmless. |

SHOPEN performs one lookup through BDOS 182 and chooses REGISTER or CLAIM from the loader phase. Call once at entry, including on re-entry. Successful RUN, PAUSE and EXIT transfer to warm boot and never return. A returned call with carry set failed. Treat registers and flags as volatile. On a transfer error abandon the invocation via JP 0. A bad line detected before staging can be corrected and retried.

SHSTATE holds 26 application bytes. SHDEPTH is one through three. Only SHSTATE should be changed by a client. Copy values, never addresses into transient memory. Use an application format tag for layouts that change between versions. A new activation gets a nonzero sequence, admission page and depth. The SDK checks these before committing the caller’s operation. Treat all tokens as invalid after cold boot. If sequence FFFFh has been used, unload the idle service and load it afresh or cold boot. The RSX budget limits the number of admissions per boot.

A run saves the state, stages text and publishes it last. A claim consumes a single return opportunity. Reload is by qualified DU and basename even when the caller originally used PATH. Normal command processing applies to the published line. The command environment is shared. No application memory snapshot or per-child history rollback is provided.

## Scope

The byte transport, private loader operations and manager state layout are internal. The service assumes cooperative clients. The token catches accidental stale SDK calls and supplies no authentication. Never queue arbitrary service operations as callbacks. The programmed examples demonstrate the lifecycle. They do not implement a full-screen file manager or task switching.
