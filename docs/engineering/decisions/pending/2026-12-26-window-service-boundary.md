# Test cooperative regions above TCAP with bounded repaint

Subject: BetterCP/M Banked single-display windows
Category: Architecture and feasibility
History: Proposed
Implementation: Unimplemented
Assessment: Unassessed
Record: 26 December 2026. Banked 1.x. Owner authorized the study in PR #41. The placement, model and test order below are implementer proposals only.

## Context

The earlier popup-windows-and-screen-regions candidate sets the scope. A serial display can accept positioning without returning the overwritten text. A window owner must know how to reconstruct it. EDR-0108, EDR-0269 and EDR-0101 inform the terminal and virtual-console boundaries.

## Decision

Compare a reusable client library against an optional banked provider using the same cooperative operations. First prove a transient can discover the selected display and draw a bounded span through a bank-safe path on each profile. Test an explicitly configured serial backend separately if needed. Keep route, geometry, positioning, supported emphasis and rendering in the terminal layer. Use BIOS input and existing lifecycle and dispatch mechanisms. Investigate a generic bridge or cleanup hook only if a concrete gap remains. No new core window functions, common allocation, service number or compulsory bank proposed.

Give the service region ownership, local clipping of text, fills, erasure and scrolling, focus and a last-in first-out stack. Clients supply menus and dialogs. Begin with frozen lower layers and deterministic repaint of the uncovered rectangle from client content and remaining overlays. Compare a maintained cell image and saved rectangles for clients unable to repaint. Use optional MMS storage with explicit lifetime where available. Reserve resources before drawing. Reject unauthorized overlaps with reserved bars. Restore focus, cursor and known attributes on close. On loss of route or known content, discard stale state and require repaint or plain recovery. Unobserved raw writes cannot be protected.

Organizational refinement proposed 26 December. Evaluate screen and window services as optional layers of the TCAP facility above the existing terminal provider interface. Share rectangle operations and a cell representation where useful. Keep widgets in client libraries. A future virtual console service would own each logical screen, cursor, attributes and interpreter state as described in the Banked 1.x roadmap under Virtual consoles as a system service. Pass the selected screen to shared operations. Avoid a mandatory global screen image or a second authoritative copy. This permits a cooperative client to supply its own content today without pulling in virtual consoles. Compare with an independently named provider using the same interface. Grouping services under TCAP may simplify discovery but must not require basic terminals to load extra code. No implementation or roadmap change approved.

Study scope proposal, 26 December. The owner suggested widening this investigation to general Banked TCAP. Evaluate what an ordinary COM can discover, request and restore, including whether operations and key decoding are available independently of the selected application-facing terminal personality and actual output renderer. Compare BASIC and ANSI where available, redirection, bank transitions, CCP replacement and failure recovery before extending the interface. Preserve the separate basic qualification scope of EDR-0269. Use the popup demonstration as the first integrated client of optional screen and window operations. A popup-only study could mask missing portable services with private ANSI sequences. Waiting for a comprehensive terminal catalogue would delay the first usable client. This proposal changes no delivery milestone, terminal support claim or public interface.

## Alternatives

Embedding clipping in each terminal provider duplicates policy. Core interception adds permanent cost and still misses direct device output. Physical readback requires explicit device support. Full virtual consoles and arbitrary program suspension remain deferred. Save-under alone needs a reliable source and becomes stale if covered content changes. A library consumes client space. A banked provider adds dispatch and allocation costs and needs a verified binding.

## Reason

Program-owned content can be redrawn without terminal readback. For an illustrative 80 by 24 screen at two bytes per cell, a shadow plus 40 by 12 and 30 by 8 saved areas costs 5,280 bytes before overhead. A known base image plus reproducible overlays can omit 1,440 bytes of saves, and an application redraw can omit the image too. Overlay descriptions and client code still cost memory.

## Consequences

At 9,600 bit/s with ten bits per byte, one ANSI cursor address per row plus plain text costs 304 bytes for a 30 by 8 rectangle starting at row 10 column 26 versus 2,079 bytes for the full screen from 1,1. These are transmission estimates excluding styles, wrap handling, final cursor and execution time. Compare row batches and dirty repaint in the guest. Verify lower-right wrap, redirected output, input handoff, allocation refusal, cancellation, warm return and unload. Require screen replay per EDR-0148 and maximum COM execution with the provider active on cpmsim and emulated RC2014 at 64,512 and 63,488 bytes. Preserve the existing 512-byte MMS constraint where applicable.

## Evidence

Source review at df07b9a3. See also TCAP qualification and expansion in docs/engineering/BANKED-ROADMAP.md and the bank-safe TCAP requirement in docs/engineering/BANKED-1.x-ROADMAP.md. See src/rsx/compact/ansi.mac D_TCAP and D_DESC, ansi-host.inc H_PAIR, src/banked/session.inc PSTYLE, src/banked/system.mac RESOLVE, tools/check_banked_services.py and tools/check_banked_hbios_62k.py. The isolated service fixture and private prompt call do not establish a universal transient interface. The HBIOS layout check excludes the ANSI component.

Exploratory Python model with Random(26) used 1,000 random 80 by 24 backgrounds with values 0 through 511 and three opaque solid rectangles per trial, widths 2 through 60 and heights 2 through 20 within the middle 22 rows. For each pop, recompute only its cells from the topmost remaining covering rectangle or original base. All 3,000 results equalled pre-open snapshots. This tests only logical repaint. No guest demo, linked placement, TPA, terminal behavior, interrupt safety or hardware qualification established.
