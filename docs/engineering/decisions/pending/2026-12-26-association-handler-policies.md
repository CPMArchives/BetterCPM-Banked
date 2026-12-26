# Adopt handler-specific policies for associated file launches

Subject: Banked application launch context
Category: Compatibility and working directory
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 26 December 2026. Owner adopted Option F and authorized an isolated comparison of temporary user selection and document directory selection.

## Context

A legacy FCB identifies a drive but lacks a user field. The caller, installed handler and selected document can occupy three different locations.

## Decision

Use a CONFIG-managed policy per association. Preserve the caller where the file is representable, change only the user for a drive-aware handler, select the document directory for a local-name handler, or supply an extended identity to a verified native handler. Treat caller-relative script execution separately. Qualify B and C before assigning defaults.

## Alternatives

Always switching to the document redirects relative work. User-only selection still changes the working user on every drive. Caller-only operation cannot express arbitrary user areas. Defer application-directory mode and file virtualization until demonstrated need.

## Reason

Allow handlers with different file conventions to share a resolver while protecting the caller's working environment and the identity of the file selected.

## Consequences

Keep launch state outside transient memory. Test rollback and warm restoration, independent script queue consumption and resource limits. No particular application profile, API or release is approved.

## Evidence

The proposal in 83bf22a1eabb4082a3af08500e008c24ac86753d distinguishes the three locations. The owner approved policy selection, not qualification of individual handlers.
