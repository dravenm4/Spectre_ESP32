# SPECTRE-P4 HAT A1 — design definition

**24 September 2026, America/Chicago. Status: schematic/layout input, not a PCB fabrication release.**

## Build objective

Produce a touchscreen-only bench assembly: Waveshare ESP32-P4-Module-DEV-KIT + its DSI screen + one custom module carrier HAT. Establish reliable firmware and measured hardware behavior before designing the handheld case. This is a board-specific carrier; a similar 40-pin header does not imply Raspberry Pi HAT electrical compatibility.

### What goes where

| Assembly | Proposed implementation | Placement / connection |
|---|---|---|
| Mainboard | Existing Waveshare P4 carrier | Under HAT, supported by matched standoffs |
| HAT connection | Mating 2×20 socket | Exact pitch, orientation, height and part number verified against carrier drawing and actual board |
| LoRa RX1 | E22-900M22S soldered module | HAT edge; independent CS/BUSY/DIO1/RESET |
| LoRa RX2 | Second E22-900M22S | Opposite available edge; separate antenna connection |
| GNSS | SparkFun MAX-M10S GPS-18037 breakout | Mounted daughterboard with short socket/header connection; mounting and pad positions checked before footprint release |
| Peripheral supply | Local 5 V → 3.3 V low-noise LDO | HAT supply isolated from the P4's 3.3 V output |
| Radio antennas | Module RF connectors → short pigtails → SMA bulkheads | Supported at a temporary antenna bracket, later the enclosure |
| GNSS antenna | Breakout SMA connection | Away from display switching noise and LoRa antennas |
| Touchscreen | Existing P4 MIPI-DSI connection and vendor cable | Direct to mainboard; preserve FFC access and bend radius |
| microSD | Existing onboard socket | No second SD socket on HAT |
| Keyboard | Omitted | On-screen text entry when needed |
| Power for first tests | USB through approved mainboard input | Battery/charger assembly comes after measured load tests |

Mounting a proven GNSS breakout avoids adding a new GNSS RF layout to the first PCB revision. The two LoRa modules can be fitted by a PCB assembly service or soldered during assembly; they are not socketed replacements. The HAT removes the need for two separate generic radio adapter boards.

## Electrical contract

The existing dual-radio/GNSS GPIO plan is retained. `pinmap.json` is the machine-readable design input; `spectre_hat_a1_pins.h` supplies the corresponding firmware constants. Both are **proposed** until the physical board is matched. P6 numbers refer to electrical numbering in the Waveshare schematic, not an assumed physical pin-count direction.

- SPI2: SCLK20, MOSI21, MISO22, shared by both radios.
- Receiver 1: CS23, DIO1=4, BUSY5, RESET6.
- Receiver 2: CS26, DIO1=27, BUSY32, RESET33.
- GNSS UART1: P4 TX46, RX47; PPS48.
- GPIO2/3 and UART2: free after removing the keyboard; optional unpopulated expansion pads, not another active device in A1.
- GPIO0/1: remain reserved for later power telemetry.
- Do not load GPIO45 (SD power), GPIO53 (amplifier), GPIO54 (reserved C6 control), GPIO7/8 (BSP I2C), GPIO24/25 (USB), GPIO36 (strapping), or GPIO37/38 (console) with HAT circuitry.

### Supply proposal

Take the existing **5 V rail outward from the powered P4 header**, through a current-measurement link to a local 3.3 V regulator. This is not an external 5 V injection port. Do not connect the regulator output to P6's 3.3 V pins. Common ground is required.

Candidate regulator: **TPS7A20 family, fixed 3.3 V, SOT-23-5**, rated up to 300 mA; exact orderable suffix, enable wiring, capacitor values and thermal layout must be checked in the schematic. Initial peripheral design budget is **150 mA maximum continuous**, receive-only. At that budget, a 5-to-3.3 V linear regulator dissipates `(5−3.3)×0.15 = 0.255 W`, so package temperature must be measured. This supply is not sized for simultaneous high-power radio transmission or an added C5 processor. Use the vendor-required effective ceramic output capacitance, accounting for DC bias. [H3]

Give each radio and GNSS branch an individually labeled removable measurement link, local decoupling and accessible ground test point. Change links only with power removed. An unpowered module must not be driven through SPI/UART GPIO; supply isolation links are measurement aids, not independent hot-plug controls. Future firmware-controlled rail switching requires an explicit I/O isolation and sequencing design.

Populate NSS pull-ups at each radio and make passive receive the reset/default state. Keep RXEN/TXEN consistent with the verified module manual and existing receive-only plan. **Resolve the Ebyte pad-12 discrepancy before releasing the footprint:** the newer manual identifies pad12 as GND and pad15 as NRST; the web pin table conflicts. Do not release a PCB from an unverified third-party footprint. [H2]

### RF and PCB layout

Use a four-layer PCB as the initial layout target, with an uninterrupted ground reference beneath digital signals. Final stackup comes from the chosen fabricator. Keep both radio modules at accessible edges and honor their documented pad/ground requirements. Prefer the modules' provided coax connections so the first HAT does not introduce an unnecessary custom RF transmission line. Antenna cables require strain relief; they must not bear assembly loads through the tiny module connectors.

Keep SPI short, provide optional series-resistor footprints on driven clock/data lines, and place them near the driving source. Do not invent a controlled-impedance trace width before selecting the PCB stackup. Leave the onboard C6 antenna keep-out clear, including HAT copper and components above it. Preserve DSI/CSI connector access, SD insertion, BOOT/RESET access and USB/Ethernet connector clearances. A card outline and mounting holes remain **unreleased** until mechanical evidence is available. [H1]

### Test points and markings

Label: 5V_IN, 3V3_RF, GND, SPI_CLK, SPI_MOSI, SPI_MISO, R1_CS/BUSY/IRQ/RST, R2_CS/BUSY/IRQ/RST, GNSS_TX/RX/PPS. Mark mainboard orientation and connector pin1 on both PCB sides. Include PCB revision and the matching firmware board-profile name. Require continuity inspection before first insertion; never force or offset the 40-pin socket.

## Firmware paired with the HAT

Target ESP-IDF v5.5.5 with board-specific drivers behind one hardware profile. Existing `00_bringup` remains the initial bare-board/SD test. Existing `01_display` is the touchscreen test source, still subject to its documented dependency-build limitation. No additional functional firmware is claimed by this hardware update.

| Order | Firmware deliverable | Bench evidence required |
|---|---|---|
| F0 | Core, display/touch and SD checks | Stable cold starts, correct four-corner touch, SD integrity test |
| F1 | Touch launcher + system diagnostics + GNSS | Home/Diagnostics/Settings screens, fix and stale-state handling, on-screen text entry |
| F2 | First SX1262 receive driver | Status/timeout diagnostics, known-profile packets, no transmission |
| F3 | Second independent receiver + storage worker | Concurrent packets, bounded queues, measured drop counters and saved raw records |
| F4 | Initial Mesh Explorer | Parsed metadata, session controls, observer versus advertised coordinates distinguished |
| F5 | Robustness pass | SD errors, GPS loss, radio timeouts and restart recovery during extended operation |

The display should have large touch actions for Home, Capture Start/Stop, Mark Observation, Radio Profiles, Logs and Settings. Normal operation must not depend on a serial terminal. The board pin header file does not itself initialize hardware or implement these applications.

## Purchase and fabrication sequence

1. Confirm the exact mainboard purchase listing or identify the existing physical board. Obtain its mounting drawing and header orientation; measure stack height/connector interference where the drawing is incomplete.
2. Close radio module pin/footprint and GNSS mounting checks. Finish the KiCad schematic, ERC, PCB, DRC and connector-to-firmware cross-check.
3. Release an orderable BOM, fabrication Gerbers/drill files, assembly drawing and pick-and-place data. Document optional/DNP parts and supplier substitutions. These files are not included in this preliminary definition.
4. Order the HAT and matched parts; assemble a mechanically supported bench stack with the touchscreen and antennas.
5. Execute firmware milestones F0–F5, record currents and temperatures, then design the battery assembly and printable case around the actual tested stack.

The prior $210–300 estimate is superseded: removing the keyboard reduces the earlier electronics estimate by about $10, but the custom HAT fabrication/assembly and its support components need a real quote. No fabricated PCB cost or assembly lead time is asserted here.

**Required physical input before PCB release:** the exact mainboard purchase link, or clear front/back photos showing board/module markings if already owned. This avoids freezing a reversed header, incorrect standoff pattern or insufficient clearance into fabricated boards. It is a compatibility input, not a request to approve routine design work.

## Sources

- **H1:** [Waveshare board documentation](https://docs.waveshare.com/ESP32-P4-Module-DEV-KIT), [schematic and placement](https://files.waveshare.com/wiki/ESP32-P4-Module-DEV-KIT/ESP32-P4-Module-DEV-KIT.pdf).
- **H2:** [Ebyte module documentation](https://www.cdebyte.com/products/E22-900M22S/4), [consolidated manual](https://www.cdebyte.com/pdf-down.aspx?id=4216).
- **H3:** [TI TPS7A20 data and package information](https://www.ti.com/product/TPS7A20).
- **H4:** [SparkFun MAX-M10S hardware guide](https://docs.sparkfun.com/SparkFun_u-blox_MAX-M10S/single_page/).
