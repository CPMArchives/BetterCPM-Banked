# Present Banked release history in a paged website card

Subject: Banked website
Category: Release communication
History: Proposed
Implementation: Experimental
Assessment: Unassessed
Record: 31 December 2026, Banked 1.5 website, owner direction for preview

## Context

Readers need to see how Banked evolved, including maintenance fixes, without leaving the live session or expanding the front page.

## Decision

The owner requested a preview of a card with one page per release from 1.0 through 1.5, a centered version on the first line and no release date. The preview opens at the current version from either the navigation bar or the release announcement. It uses the Explore arrow controls and links to each release’s notes.

## Alternatives

A dated timeline would emphasize release intervals. A single current-release summary would omit maintenance history.

## Reason

The owner wants readers to evaluate changes on their merits as release intervals grow. The version identifies each release and keeps corrective updates visible.

## Consequences

Future releases need a new page and a checked notes link. Dates remain available in the historical sources. Revisit navigation if the list grows difficult to browse. Publication awaits owner review.

## Evidence

See the whats-new dialog and release entries in website/index.html, the Banked notes in docs/releases and the banked-v1.3.1 corrective release.
