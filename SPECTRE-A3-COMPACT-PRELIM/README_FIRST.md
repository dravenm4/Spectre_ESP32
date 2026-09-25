# SPECTRE A3 compact engineering prototype (NOT manufacturing-ready)

**Original A2 files are not changed.** This archive includes two new engineering artifacts:

1. `base_core_102x128/hardware/spectre_hat_a3_compact_core.kicad_pro` — a *real KiCad board* that retains the original routed dual-E22/GNSS/P4 connector design, trims away the blank unimplemented right-hand expansion bays, relocates two optional support holes, and preserves both original P4 access windows and the four confirmed P4 mounting holes. It is 102 × 128 mm, down from 212 × 128 mm (51.9% less PCB area). Electrical pads, tracks, vias and the ground zone were preserved byte-for-byte at the expression level. **Not a fabrication release: rerun KiCad DRC/zone refill and check mechanical clearances after cropping.** The original A2's report does not certify A3.

2. `rf_mezzanine_88x62_MECHANICAL_ONLY/spectre_a3_radio_mezz_MECHANICAL_ONLY.kicad_pcb` — an **88 × 62 mm four-layer board-outline and placement study** for the additional modules. It uses A2's existing E22 pad pattern for a third E22, but its remaining rectangles and connector footprints are **envelopes only**. It is deliberately **not routed or an electrically complete PCB**. The SVG and `placement.json` show how a second-level radio board could fit within the compact core board's horizontal footprint. Mount it above the front/top circuit region using suitable stand-offs once hardware clearance is measured. This is not a stack-fit certification.

**Do not send either board to a PCB manufacturer yet.** The A3 core needs an independent DRC plus footprint/connector orientation review. The mezzanine needs its exact remaining parts, real RF reference circuits, complete schematic and routing, power/thermal design, pinout review, ERC/DRC and RF/antenna checks. No Gerbers were generated.

## Why two levels rather than forcing every breakout onto one flat board

The original 212 × 128 layout reserved large 2D rectangles for every *off-the-shelf breakout*, with some module choices not even finalized. A compact carrier keeps the fixed physical mating interface for the Waveshare P4 and the already-routed dual-E22/GNSS core. A small, stacked mezzanine replaces large development boards with verified SMD radio/processor solutions, plus short harnesses and external RF/NFC/LF antennas. The **footprint envelope** is 102 × 128 mm; the 88 × 62 mm mezzanine does **not** add to that footprint but does increase device thickness. Case stacking, connector heights and shield/RF isolation still require testing.

## Module inventory and implementation status

| Subsystem | Proposed A3 location and component | Status |
|---|---|---|
| Waveshare ESP32-P4-Module-DEV-KIT, 5-inch touch and microSD | Original P4 mainboard; A3 core mates through existing P6 2×20 socket | Original interface retained; mechanical mating unmeasured |
| Two E22-900M22S independent receive radios | A3 core original U1/U2 and existing routed nets | Retained unchanged from A2 |
| MAX-M10S GPS-18037 breakout | Offboard via original PicoBlade J2 | Original electrical connection retained |
| Third LoRa/SX1262 radio | Third E22-900M22S pad geometry on mezzanine | Footprint physically placed; *not electrically wired* |
| ESP32-C5 2.4/5 GHz | Replace giant development-board bay with external-antenna ESP32-C5-MINI-1U, 15.4 × 15.4 mm | Envelope placed; actual RF/power/boot/UART circuit missing |
| nRF24 | Prefer nRF24L01+ SMD + qualified RF circuit rather than the old 37 × 29 mm breakout | Engineering envelope; exact variant and matching circuit missing |
| CC1101 433 MHz | 4 × 4 mm TI CC1101 plus complete 433 MHz matching network | RF-stage envelope, no IC or RF circuit laid down |
| CC1101 915 MHz | Independent 4 × 4 mm TI CC1101 plus *different* 915 MHz matching | RF-stage envelope, no IC or RF circuit laid down |
| Radio hub | RP2040 + flash + crystal + local SPI bus; UART uplink to P4 | Engineering envelope and provisional pin plan; not wired |
| NFC 13.56 MHz | PN532-class controller in mezzanine; remote tuned antenna loop | Envelope; exact controller/coil unselected |
| LF RFID 125 kHz | Dedicated small reader/interface and remote tuned coil elsewhere in housing | External 4-pin harness reserved; exact module unselected |
| Battery/power subsystem | Keep a *separate* qualified power module/pack from the densely populated RF mezzanine | Not included here |

The original **0.25 A PTC + TPS7A20 LDO and 150 mA AUX budget cannot power the additional C5/radio hub and RF modules**. The mezzanine requires a separate fused 5 V input from the same system power source and a properly dimensioned 3.3 V switching supply. Do **not** power it via A2 J4's 3V3_AUX or drive an unpowered module's UART. A verified common ground and sequencing scheme are required.

## Proposed signal split (not a final schematic)

- Original core: P4 SPI to LoRa 1 and 2. P4 GNSS UART/PPS via J2. No changes.
- P4 `J3` expansion UART **signals only**, PicoBlade pin 3 = P4 TX and pin 4 = P4 RX, pins 1 and 6 = GND. Custom harness to mezzanine RP2040 UART0. Never assume a matching 4-pin connector is pin-for-pin compatible with J3.
- Mezzanine RP2040 local SPI0 to third SX1262, CC1101 433, CC1101 915 and nRF24. Every device has its own active-low CS and event pins. The nRF24 additionally needs CE. PN532-class NFC on a separate local I2C peripheral if the chosen device supports that mode. LF reader on an independent serial/PIO receiver.
- ESP32-C5 on RP2040 UART1, or a separately validated USB connection. The actual C5 pin function/boot-strapping and firmware API must be qualified. The existing P4 USB host port can be used for testing separately.
- External 50-ohm antenna pigtails for all RF transceivers. The ESP32-C5-MINI-1U uses its vendor-specified **W.FL/MHF IV class** connectors; do not substitute U.FL without checking the module.
- Place the 13.56 MHz NFC loop and 125 kHz LF coil off the carrier and away from battery metal, radio antennas and digital current loops. HF/NFC loop tuning must be performed with the actual case.

Provisional RP2040 GPIO reservations are in `RADIO_HUB_PIN_PLAN.json`; **not a claim that the bare RP2040 circuitry has been completed**.

## Fit and DRC checkpoint

- A2 had 40 footprints, 680 track segments and 73 vias. A3 core retains 39 footprints after deleting the redundant outboard H8 mount; it preserves **all 680 track and 73 via expressions unchanged**.
- Original core zone polygon is entirely inside the shortened perimeter. Its fill is inherited; **KiCad must refill and rerun DRC**.
- Original host mounting holes H1–H4 remain in their A2 locations. Optional H6 and H7 are moved to 98 mm from the left edge; H8 removed because it would overlap H7. Optional frame holes are **not** the official host pattern.
- The footprint envelopes on the mezzanine were checked for overlap and board bounds, but no actual RF keepouts, antenna-cable bend radii or stack height checks have been performed.

## Vendor sources used for this design direction

- Waveshare ESP32-P4 mainboard: https://docs.waveshare.com/ESP32-P4-Module-DEV-KIT
- Espressif ESP32-C5-MINI-1(U): https://documentation.espressif.com/esp32-c5-mini-1_mini-1u_datasheet_en.html
- TI CC1101 transceiver and reference RF design: https://www.ti.com/product/CC1101
- Existing A2 project source and mechanical definitions: user's `SPECTRE-P4-HAT-A2` archive.

**Next hard engineering gate:** approve use of *replacement SMD radios and C5 module* rather than retaining unspecified bulky commercial breakouts, then freeze exact part numbers and design the mezzanine electrical schematic. Only after that should the mezzanine be fully routed and manufacturing outputs released.
