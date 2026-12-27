# Try a shared inline and expanded Banked console

Subject: Banked web console
Category: Website interaction
History: Experimental
Implementation: Experimental
Assessment: Unassessed
Record: 27 December 2026, Banked 1.3 website preview, owner requested trial

## Context

The opening panel showed a sample session. The interactive machine ran only in a dialog. The owner asked to try a working console in the existing frame while preserving its appearance.

## Decision

For the preview, start the existing 63K emulator at page load without moving keyboard focus. Run VER and RSX LIST at successive idle prompts on the first boot. At the owner’s request, the main Try It Live button and the Explore shortcuts focus the inline terminal. Only Expand moves that terminal into the larger view. Closing that view returns to the inline session. These implementation choices are provisional. Keep both factory images as in EDR-0235.

## Alternatives

Starting only on click saves the initial download but leaves a static first view. A second emulator in the dialog would have unrelated temporary files and command history.

## Reason

Using the guest's own output keeps the example accurate. Sharing one machine lets a visitor continue work in the larger view.

## Consequences

The page loads a compressed disk and emulator even for readers who only want documentation. The two commands enter guest history. Closing the dialog no longer pauses execution. Profile changes and resets still discard temporary changes. Review actual loading time, focus behavior and legibility before adoption.

## Evidence

The Banked website preview uses website/index.html and website/live/console.js. A JavaScriptCore run of the 63K browser disk showed that queuing commands before startup completed could interrupt directory loading. Sequential commands after idle returned the ROOT prompt, Banked version, NDR entry and 63K TPA. Device testing remains open.
