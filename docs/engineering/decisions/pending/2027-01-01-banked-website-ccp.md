# Retire the command reader demonstration from Banked website examples

Subject: Banked website
Category: Release communication
History: Accepted
Implementation: Experimental
Assessment: Unassessed
Record: 1 January 2027, Banked 1.5 website, owner direction for preview
Related: EDR-1157

## Context

Banked 1.5 shipped CCP MINI and CCP DEFAULT as part of the command reader experiment. The owner reported that the replaceable CCP direction had been abandoned. The announcement, Explore example, documentation summary and proposed release history still promoted the experiment.

## Decision

The owner approved removing that promotion and preserving the original release notes. Highlight Dynamic CPX and the independent environment and directory stacks. Use card 14 to show how to restore settings and location separately.

## Alternatives

Keeping the demonstration would encourage dependence on obsolete commands. Revising the historical notes would obscure what shipped.

## Reason

The website should guide readers toward features they can continue to use while the release notes preserve the history of 1.5.

## Consequences

The browser example test now checks the restored variable in A7 and the return to A0. This website decision leaves released code, disk images and historical documentation intact. It does not authorize removal of commands from any system build.

## Evidence

See the Banked 1.5 release notes in docs/releases/BANKED-1.5.md, website/index.html and case 14.1 in tools/check_banked_13_live.mjs in Banked pull request 138.
