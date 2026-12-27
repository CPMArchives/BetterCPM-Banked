# Preserve forward history navigation in the browser console

Subject: Try It Live keyboard input
Category: Website interaction
History: Proposed
Implementation: Implemented
Assessment: Unassessed
Record: 27 December 2026, BetterCP/M Banked 1.3 website, proposed correction following an owner report.

## Context

Ctrl+J and Down Arrow both send byte 10 for forward history. The browser adapter normalized that byte to Enter, executing the selected command.

## Decision

Pass keyboard control bytes through unchanged. Convert line endings only for pasted text and text input. Keep guest key bindings intact.

## Alternatives

Changing the guest would affect native consoles. Removing normalization for every input would break multiline pastes.

## Reason

A keyboard command and a pasted line break need different handling even though both can contain the same byte.

## Consequences

Ctrl+J and Down Arrow recall newer commands. Enter remains a separate action. LF and CRLF in pasted text continue to submit commands.

## Evidence

Native cpmsim recalled the newer of two commands after two Ctrl+K presses and Ctrl+J. The same sequence in tools/check_banked_13_live.mjs failed on the original adapter and passed with the change, including both arrow keys and a multiline paste.
