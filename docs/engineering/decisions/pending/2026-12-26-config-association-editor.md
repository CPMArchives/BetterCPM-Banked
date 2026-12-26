# Consider CONFIG as the file association editor

Subject: Banked command environment
Category: Configuration interface
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 26 December 2026. The owner raised CONFIG as the natural location. The study author recommends it for consideration. No interface approval is implied.

## Context

Users need to inspect and change the mappings that the shared transient resolver consults. CONFIG already provides a command environment screen for prompt settings.

## Decision

Propose a File associations entry under the CONFIG command environment. Allow inspection, addition, editing, disabling and removal of mappings. Keep runtime resolution in the shared resolver with launch through the CCP. CONFIG would write the shared settings and would not run when a document opens.

## Alternatives

A separate ASSOC.COM would be convenient for scripts but introduces another utility to discover and maintain. Consider command-line options on CONFIG if scripted changes are needed. Revisit a separate tool if measured size or interface constraints justify it.

## Reason

Users can find related settings together, while menus and independent clients continue to use one set of mappings.

## Consequences

The editor needs space and a validated registry writer. Storage location, settings scope, command syntax and build fit remain open. The editor was absent from the TPA trial.

## Evidence

See src/banked/config-menu.inc at PD_MENU and FHEAD, roadmap PR 33 and the resolver qualification direction in PR 34. The trial changed fixture files by renaming them. It did not require an ASSOC executable.
