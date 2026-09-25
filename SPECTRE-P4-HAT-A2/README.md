# SPECTRE-P4 HAT A2

**Editable engineering design — not a fabrication release.**

This package contains a native KiCad schematic and routed 212 × 128 mm four-layer PCB for the Waveshare ESP32-P4-Module-DEV-KIT. It implements two E22-900M22S receivers, a regulated GNSS interface, the bottom-mounted GPIO socket and three PicoBlade connectors. The touch display remains connected directly to the P4; no physical keyboard is included.

The core is routed. **The all-module carrier is not yet complete:** the C5, third LoRa, nRF24, CC1101, radio-hub and HF NFC rectangles are reserved envelopes, not wired modules or qualified mounting footprints. LF hardware/coil placement is unresolved. Do not order this as the finished all-module HAT.

## Open the project

Open `hardware/spectre_hat_a2.kicad_pro` in KiCad 7 or newer. The schematic embeds its symbols. `hardware/Spectre.pretty` and `fp-lib-table` supply the footprints. Open the project before its board so KiCad loads the local library table. Optional standard-library 3D models are not bundled; their absence does not remove the electrical footprints.

- `hardware/spectre_hat_a2.kicad_sch`: editable schematic.
- `hardware/spectre_hat_a2.kicad_pcb`: routed PCB, four layers, 40 footprints and 29 logical nets.
- `hardware/design.json`: component/net and mechanical envelope definitions.
- `review/SPECTRE-P4-HAT-A2-layout.png`: readable placement overview.
- `review/pcb-top.svg`: native KiCad top-layer export.
- `review/spectre_hat_a2.svg`: native schematic export.
- `docs/CONNECTORS.md`: GPIO and PicoBlade harness pinouts.
- `docs/MECHANICAL.md`: geometry, sources and module envelope limits.
- `docs/BOM.md`: engineering BOM with unqualified entries identified.
- `firmware/spectre_hat_a2_pins.h`: matching pin definitions only; not flashable firmware.

## Verification completed

Native KiCad 7.0.11 DRC: **0 violations, 0 unconnected pads, 0 footprint errors**. See `review/board-drc.rpt`. The schematic exported successfully through KiCad. All **132 connected pin/net assignments** match between the exported schematic, PCB and design JSON; see `review/netlist-check.json`.

The checker normalizes the leading slash used by root-sheet schematic labels, then assigns the PCB the same root-sheet net names. Schematic UUID paths are attached to the corresponding PCB footprints. Drill collisions from redundant routing vias were removed before the final DRC.

These are CAD checks. Formal schematic ERC has not been run. No physical board, thermal, RF, firmware-on-HAT or mechanical stack test has been performed. Clean DRC does not verify the correctness of a custom footprint or real-world fit.

## Remaining work before fabrication

1. Lock the exact expansion board variants and whether existing boards must be reused. Finalize their power, bus allocation, footprints, connectors and antenna keepouts. The optional UART connector does not implement the earlier proposed USB expansion architecture.
2. Add qualified GNSS/expansion mounting details, LF interface/coil space, and verify the full stack against the purchased mainboard and socket. Preserve antenna, SD, button and display-cable access.
3. Confirm the E22 module revision against its manual, complete schematic ERC and independent electrical review, and qualify final passive MPNs, fuse derating, LDO effective capacitance and thermal/current budget.
4. Select the fabricator's four-layer stackup, rerun checks on the completed all-module design, and then generate manufacturing and assembly outputs.

Gerbers and drill files are intentionally not released in this package because the requested full carrier is unfinished. The earlier bring-up firmware remains a separate deliverable; this revision adds its pin contract, not a working radio/touch application.

## Source tools

`tools/` contains the generation, routing, cleanup and cross-check scripts used for this iteration. They require a KiCad 7 Python environment with `pcbnew` and NumPy. **Running `create_board.py` overwrites the routed board with fresh placement.** Open the provided CAD for normal editing; do not regenerate merely to inspect it. Regeneration is a development workflow and must be followed by routing, schematic export, cleanup and a fresh DRC. The final board in this archive is authoritative.
