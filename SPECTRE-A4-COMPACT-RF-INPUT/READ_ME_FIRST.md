# SPECTRE A4 — compact all-module HAT: selected-parts and netplan handoff

**Status:** Electrical architecture input ONLY. Not a finished KiCad schematic, routed board, Quilter-ready job, or fabrication release. The original SPECTRE and A3 projects are unchanged.

## Design decision

One compact PCB above the Waveshare ESP32-P4-Module-DEV-KIT, using its **verified 2×20 P6 GPIO socket at the board edge**. Delete only the unused lower PCB area, not the interface. Put all three SX1262 modules, nRF24, two CC1101 modules, MAX-M10S GNSS, RP2040 controller, PN532 NFC and EM4095 125kHz analog front end on this PCB. Battery charger and external power-conversion boards remain in the enclosure, **not on the PCB**. PicoBlade connects power and remote coil/service harnesses.

**Mechanical outline is NOT frozen:** use a compact footprint around the fitted components and connector; do not reuse the entire 102 × 128 mm carrier or claim 88 × 62 mm until the exact footprints, antenna-plug access, P4 mechanical keep-outs and enclosure height are checked. Start with four copper layers, final stackup set by fab.

## Chosen radio modules

- 3 × Ebyte E22-900M22S, exact **IPEX-fitted module**; current P4 direct wiring for radio #1/#2; #3 from RP2040 SPI0. Vendor documentation has inconsistent pad-12 descriptions: treat latest delivered-module datasheet and physical pinout as a fabrication gate. The current A2 custom footprint is a *starting geometry*, not an independently qualified production footprint.
- 1 × Ebyte E01-ML01SP4 **nRF24L01P, 20 dBm IPEX SMD**, 14.5 × 18 mm, 110–130 mA TX. This is deliberately lower power than E01-2G4M27SX (~720 mA TX) but retains nRF24 + external IPEX and compact construction. User approval required only if 27 dBm is essential.
- 1 × Ebyte E07-400M10S **CC1101 433 MHz IPEX SMD**, 14 × 20 mm.
- 1 × Ebyte E07-900M10S **CC1101 915 MHz IPEX SMD**, 14 × 20 mm (published 855–925 MHz range; do not assume entire 902–928 MHz band).
- MAX-M10S bare LGA RF module with a **PCB-mounted low-profile U.FL** jack, manufacturer-matched 50Ω RF path, ESD and selectable active-GNSS antenna bias. Do not mount the 44 × 30 mm SparkFun breakout on the HAT.

For all four Ebyte part families the **IPEX-populated order variant must be confirmed at purchase**; the exposed RF castellated/stamp option must not be tied in parallel to the on-module IPEX feed.

## NFC and LF are DIFFERENT from the SMA radio whips

- PN532 **bare HVQFN SMT IC on board** with crystal, support capacitors and manufacturer/reference-matched 13.56MHz antenna network. Use a board-level U.FL only with its **matched external NFC loop**. NFC U.FL connector family and coil design are **not** interchangeable with a 915 MHz SMA whip or a raw unmatched loop. Option if this analog matching proves too expensive: mount an Elechouse PN5321 MINI as an offboard pre-tuned module; it is *not* an SMT module for direct PCB reflow.
- EM4095 **SO16 SMT 125kHz analog front end on board**, using a separate remote tuned ferrite/loop coil on PicoBlade. Its required supply is **4.1–5.5 V**, not the 3.3 V RF rail. Its 5 V GPIO signals require protection/level shifting toward RP2040.

## Physical power interface

User-owned 5V/2A USB-C battery/boost board and MECCANIXITY 3.3V/0.8A AMS1117 board stay outside the HAT. Input harness supplies **GND, externally regulated 3.3V and regulated 5V**. Keep the external 3.3V supply isolated from the P4 board's on-header 3.3V output; common ground required. Do not backfeed P4 USB/VBUS through P6. If P4 is powered independently, signal-level isolation/power-on sequencing prevents back-power through GPIO.

An AMS1117 is a **linear regulator**, not a switching buck. At 5 V to 3.3 V it dissipates 1.7 watts per ampere delivered; the module's actual heatsinking and continuous-current rating must be confirmed. At 12 V in the dissipation would be much higher. A **0.8A** supply must NOT be assumed sufficient for unrestricted concurrent transmit operation. The E01-ML01SP4 is less demanding than the 27dBm variant but other radios, the NFC stage, LF front-end and RP2040 also consume power. Validate a receive-only budget then choose a ≥2A verified switching 3.3V supply if simultaneous TX is a requirement.

## Electrical architecture

- P4 GPIO directly drives two E22 modules over shared P4 SPI2, with independent chip select, DIO1, BUSY and reset.
- P4 UART1 communicates with the MAX-M10S and GPIO48 receives PPS.
- P4 GPIO3 TX / GPIO2 RX (UART2) communicate with RP2040 GP1 RX / GP0 TX.
- RP2040 SPI0 (GP2/3/4) handles E22 #3, nRF24 and two CC1101 modules; each has its own chip-select and event/control signals. SPI bus ownership, IRQ servicing and RF coexistence must be handled in firmware.
- PN532 I2C on RP2040 GP18/19 plus IRQ/reset on GP17/16.
- EM4095 LF demod/control tentatively uses RP2040 GP22–25 through appropriate 5V-to-3.3V interface; final timing/interface must be validated against the reader's datasheet.
- RP2040 requires a proper **12 MHz crystal, external QSPI flash, decoupling, SWD and boot access**, all to be included in the finished schematic.

## Fabrication gates — do not skip

1. Measure actual ESP32-P4 carrier and confirm bottom-facing 40-pin socket orientation, mounting hole locations, case thickness, and clearance for DSI/USB/Ethernet/SD and onboard C6 antenna.
2. Obtain manufacturer land patterns for each exact orderable module; confirm the populated IPEX variant and individual connector standard. Check E22 pad-12 discrepancy against the exact delivered revision.
3. Finish GNSS bias/ESD; PN532 antenna tuning to the selected remote loop/coax; EM4095 125kHz coil resonance and 5V logic interface; RP2040 bootstrap/clock/flash/programming circuitry; power sequencing.
4. In KiCad create full electrically linked schematic and unrouted PCB populated with **actual vendor footprints** and a deliberately compact board outline, then run schematic ERC and preliminary PCB DRC. This is the only valid submission stage for Quilter layout/routing.
5. After Quilter, verify stackup-specific RF clearances, 50Ω GNSS/NFC constraints, current and heat, external harnesses and physical fit; rerun ERC/DRC. Do not fabricate solely from a Quilter green check.

Sources are listed alongside each manufacturer part in COMPONENT_SELECTION.csv.
