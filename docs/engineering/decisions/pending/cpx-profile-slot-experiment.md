# Move test values with CPX profile entries

Subject: Standard and Banked CPX state
Category: Memory management
History: Proposed
Implementation: Experimental
Assessment: Under review
Record: 2026-12-28, Standard v1.4.1 and Banked 6aebccdb, engineering feasibility study at owner request

## Context

A private counter survived unloading its CPX in the earlier experiment (Banked PR #112). The owner requested joint investigation of state and storage with the existing memory limits.

## Decision

For the experiment, associate one byte with each of four profile entries. Move it when its entry moves and clear the tail after removal. Keep these addresses private to the fixtures. Engineering chose this test under EDR-0861. The owner has not accepted a storage format, ABI, state size or lifetime policy. No prior decision is superseded.

## Alternatives

An unowned byte retained stale values. An MMS-only solution excludes plain builds. The Standard RSX test consumed 1536 bytes of TPA. Larger out-of-line storage remains open.

## Reason

Removing an interior entry distinguishes state that follows a package from state that merely survives a reload at a fixed address. Shortening Banked control code made four bytes available inside the existing allocation.

## Consequences

This demonstrates minimal independent state with no measured TPA cost. Same-name replacement and session isolation still need an ownership mechanism. A real allocation requires checked symbols and an explicit budget reservation. No released file changes.

## Evidence

[Eight guest trials and repeat instructions](../../evidence/cpx-slots-20261228/README.md) include command transcripts reduced to checked markers, probe source and disk hashes.

## Assessment evidence

All eight runs show V5 after the interior removal, U1 on reuse, then Q1 and V8 after the final reload. This supports profile compaction only within the tested layouts. Independent review is pending.
