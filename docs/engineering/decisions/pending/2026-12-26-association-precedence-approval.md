# Preserve native command priority and search scripts by directory

Subject: Banked file association service
Category: Command resolution
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner accepted the recommended precedence policy and requested the directory lookup comparison. Test design belongs to the study author.

## Context

A script in the working directory can share a name with a native command elsewhere on PATH. Different scripts and documents can also share a stem. This refines the proposal in 80d8d11a541626a26e494790af6892f90ca73480.

## Decision

Preserve normal command handling and complete ordinary COM lookup before a bare name enters association lookup. Search enabled executable associations in the current drive and user area, then in PATH order, applying CONFIG extension priority within each location. Default to ZEX before SUB when enabled and available. Only after a genuine script miss consider a unique eligible document in the working area. Report ambiguity. Explicit extensions restrict type and explicit locations restrict scope after name resolution. Pass an exact client selection through unchanged. Stop on failure of a selected launch.

## Alternatives

Interleaving scripts with native commands could change existing invocations. Searching by extension across PATH first displaces local scripts. A shared document and command PATH risks opening unrelated files. An interactive chooser could stall a batch. An independent document path remains a future possibility.

## Reason

Preserve compatibility and the user's directory priorities. Keep script operation deterministic and permit explicit disambiguation.

## Consequences

Compare repeated exact searches with a stem search and ranked extension filtering. Do not assume directory order represents configured preference. Keep EDR-0359, EDR-0367 and EDR-0370 in force. Selection alone cannot prove cross-user handler behavior or distinguish every search error.

## Evidence

PR 34 demonstrates a remote COM ahead of a local script. The approved policy goes beyond that trial. No production change is authorized.
