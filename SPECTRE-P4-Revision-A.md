# SPECTRE-P4 — Revision A engineering baseline

**25 September 2026 · Preliminary design, with build-tested bring-up firmware**

## 1. Decision and release status

Build around the **Waveshare ESP32-P4-Module-DEV-KIT**, a **5-DSI-TOUCH-A**, **M5Stack CardKB2 U215**, **two Ebyte E22-900M22S SX1262 modules**, **SparkFun MAX-M10S GPS-18037**, and the carrier's onboard microSD socket. Use **ESP-IDF v5.5.5**, LVGL 9, and Waveshare BSP 2.0.1. Begin with USB power; develop the replaceable two-cell battery assembly after measuring the working electronics.

This is an evidence-backed architecture and first firmware package, not a claim of a completed handheld. No physical device was connected during this work. The owner's PCB revision and silicon revision cannot be established from a product name. Phase 0 therefore remains conditional on a front/back board photograph, module markings, and the ROM chip-identification output described in SETUP.md. Do not purchase the radio carrier or battery hardware until the respective gates below are closed.

### Concrete choices

| Subsystem | Revision A choice | Reason / boundary |
|---|---|---|
| Main controller | Waveshare ESP32-P4-Module-DEV-KIT, base SKU 30560 | Required platform; 16 MB flash, 32 MB PSRAM; actual unit must match schematic |
| Connectivity | Onboard ESP32-C6 through vendor ESP-Hosted SDIO configuration | Optional management connectivity; disabled in first firmware; P4 itself has no Wi-Fi/BLE |
| Display | Waveshare 5-DSI-TOUCH-A, SKU 31669 | BSP-supported HX8394 + GT911; native 720×1280, software-rotated 1280×720 |
| Keyboard | M5Stack CardKB2 U215, UART raw-key mode | Available, inexpensive, press/release events; leaves USB host for expansion |
| Continuous LoRa | 2 × Ebyte E22-900M22S | Independent SX1262 receivers on one shared SPI bus; one fixed profile per receiver |
| GNSS | SparkFun GPS-18037 MAX-M10S | 3.3 V UART + PPS, external SMA antenna |
| Storage | Onboard microSD, 4-bit SDMMC slot 0 | Avoids consuming radio SPI bandwidth |
| Field power | Proposed 2S1P removable matched 21700 cartridge | 32.4 Wh nominal using two P45B cells; charger/protection assembly still to engineer |
| Research expansion | USB-connected ESP32-C5; separate SPI sensor pod later | C5 adds 5 GHz; coprocessors absorb timing and GPIO demand |

The 5-inch DSI panel is preferred over an arbitrary 800×480 RGB panel because its board-specific driver path exists. Its higher pixel count costs RAM and rendering bandwidth. Daylight readability is **unverified**: no verified luminance figure was found. It must pass an outdoor readability test before enclosure freeze. [S1–S5]

## 2. Mainboard capabilities and revision control

Published hardware identifies an **ESP32-P4NRW32**, **16 MB NOR flash**, **32 MB PSRAM**, and an **ESP32-C6** connectivity processor. The carrier provides MIPI-DSI display, MIPI-CSI camera, microSD, Ethernet, audio, USB interfaces and a 40-pin expansion connector. The P4 is a dual-core RISC-V application processor; do not treat the C6 as a second arbitrary expansion board or assume that the P4 has a native radio. C6 connectivity is 2.4 GHz, not 5 GHz. [S1]

**Three different revisions must be recorded:** carrier PCB revision, plug-in module revision, and P4 silicon revision. Retail suffixes A/B/C refer to accessory bundles, not a reliable silicon identifier. Current Waveshare source distinguishes pre-v3 and v3.x builds. Its CI lists IDF **5.5.5 and 6.0.2**; this baseline pins 5.5.5 rather than claiming it is the latest release. Production and legacy binaries are not interchangeable. [S2]

Evidence snapshot:

- Waveshare example repository commit: `6f78fa810ec505048c1941e3d09cefc9f29129bd`.
- ESP-IDF v5.5.5 commit: `b774170ff46c393eeb5e495ea37936038d3f4f4f`.
- BSP: `waveshare/esp32_p4_platform` **2.0.1**; package dependency lock included with display project.
- Carrier schematic SHA-256: `9c0d24ff8f68ad32621f0a07a799ddfb9abc424959cca0ce331bad4acbc173fe`.
- Ebyte manual SHA-256: `2a330a5ccd7b139aba2268350c5e7fbd74f9caa87edebdc1cd16be208c37ea83`.

### Pin allocation — GPIO names are authoritative

**P6 numbers below are electrical pin numbers printed in the vendor schematic. They are not Raspberry Pi header numbering. Do not count physical holes from an assumed orientation. Confirm silkscreen and continuity before connecting.** All digital signals below are 3.3 V logic. A 5 V supply pin does not imply 5 V-tolerant GPIO.

| Function | P4 GPIO | P6 schematic pin | Direction at P4 | Status |
|---|---:|---:|---|---|
| SPI2 SCLK | 20 | 14 | Out | Both LoRa radios |
| SPI2 MOSI | 21 | 12 | Out | Both LoRa radios |
| SPI2 MISO | 22 | 11 | In | Both LoRa radios |
| LoRa 1 NSS | 23 | 8 | Out | Dedicated |
| LoRa 1 DIO1 | 4 | 17 | In / IRQ | Dedicated |
| LoRa 1 BUSY | 5 | 15 | In | Dedicated |
| LoRa 1 NRST | 6 | 16 | Out | Dedicated |
| LoRa 2 NSS | 26 | 32 | Out | Dedicated |
| LoRa 2 DIO1 | 27 | 37 | In / IRQ | Dedicated |
| LoRa 2 BUSY | 32 | 25 | In | Uses I3C expansion pin |
| LoRa 2 NRST | 33 | 30 | Out | Uses I3C expansion pin |
| GNSS UART1 TX → GNSS RX | 46 | 35 | Out | Optional configuration output |
| GNSS UART1 RX ← GNSS TX | 47 | 38 | In | 38400 baud initially |
| GNSS PPS | 48 | 34 | In / IRQ | Timestamp discipline |
| Keyboard UART2 RX ← G25 | 2 | 22 | In | 115200 baud; forfeits header JTAG use |
| Keyboard UART2 TX → G26 | 3 | 20 | Out | Leave disconnected unless needed |
| Future power telemetry I2C1 SDA/SCL | 0 / 1 | 24 / 21 | Bidirectional | Reserved; forfeits header JTAG use |
| BSP I2C0 SDA/SCL | 7 / 8 | 4 / 6 | Bidirectional | Shared display/touch/audio bus; do not create competing driver |
| UART0 console TX/RX | 37 / 38 | 7 / 9 | Out / In | Reserve for board programming/debug |
| SD power gate | 45 | 39 | Out | **Reserved: active low SD supply control** |
| Amplifier enable | 53 | 36 | Out | **Reserved: onboard audio** |
| Hosted C6 reset | 54 | 31 | Out | Reserve; confirm actual ESP-Hosted module configuration |
| USB full-speed D−/D+ | 24 / 25 | 28 / 27 | USB | Reserve for onboard USB routing |
| Strapping-related exposed pin | 36 | 23 | — | Leave unused during initial design |
| 3.3 V | — | 2, 18 | Power | Board rail; spare current not established |
| 5 V | — | 1, 3 | Power | Existing board rail; not an approved battery injection point |
| Ground | — | 5,10,13,19,26,29,33,40 | Ground | Common reference |

Other occupied signals: SD slot 0 uses **CLK43, CMD44, D0=39, D1=40, D2=41, D3=42**. The current module/host arrangement reserves **GPIO14–19** for C6 SDIO (14–17 data, 18 clock, 19 command); check module and host config together before enabling. Audio occupies 9–13. Ethernet occupies its dedicated carrier signals including 28–31 and 49–52. GPIO35 is the boot control. Do not repurpose onboard buses merely because a signal is also exposed. [S3, S4]

The carrier schematic shows a nominal 3 A 3.3 V buck converter. That is **total converter capability**, not 3 A available for attachments. Measure remaining capacity and temperatures. The RTC backup connector is not a main battery charger. The schematic's H5 `5VOUT` connector is not assumed to be an externally protected power input. [S3]

## 3. Initial electrical block diagram

```mermaid
flowchart TD
  USB["USB-C input"] --> PD["PD sink + BQ25798 power path"]
  Cells["2S 21700 cartridge"] --> Protect["Fuse, NTC, BQ40Z50-R2 + FETs"]
  Protect <--> PD
  PD --> Buck["5 V buck and source isolation"]
  Buck --> P4["Waveshare P4 mainboard"]
  Buck --> Screen["5-inch DSI touchscreen"]
  Buck --> Keys["CardKB2 keyboard"]
  P4 -->|"DSI + I2C0"| Screen
  Keys -->|"UART2"| P4
  P4 <-->|"SPI2"| Radio1["SX1262 Meshtastic RX"]
  P4 <-->|"SPI2"| Radio2["SX1262 MeshCore RX"]
  GNSS["MAX-M10S + PPS"] -->|"UART1 + IRQ"| P4
  P4 <-->|"SDMMC slot 0"| SD["microSD"]
  P4 <-->|"SDIO slot 1"| C6["Onboard C6 connectivity"]
  P4 -.->|"USB host"| Pod["Future C5 and radio pod"]
```

The battery portion is a functional topology, **not a fabrication-ready charger schematic**. First bench power substitutes a single USB supply for the upper power section. Radios and GNSS require a common, measured 3.3 V supply with local decoupling; no raw cell voltage reaches a peripheral. Final rail switching, charger components, fuse coordination and USB source isolation remain a separate schematic release.

### Bus, interrupt and resource plan

| Resource | Owner / initial operating point | Conflict control |
|---|---|---|
| MIPI-DSI | BSP owns panel and its regulator configuration | Native panel timing from BSP; rotate in LVGL adapter |
| I2C0, GPIO7/8 | BSP, 400 kHz | Single shared bus handle; touch address discovered at 0x5D or 0x14 |
| SPI2, GPIO20/21/22 | One radio service, mode 0; start 2 MHz, validate then 8 MHz | Per-device CS, timeout on BUSY, separate packet buffers |
| SDMMC slot 0 | FATFS; initial 4-bit 20 MHz | LDO4 + GPIO45 power; no format-on-failure |
| SDIO slot 1 | ESP-Hosted / C6, later | Shared host/system bandwidth with SD; test together |
| UART0 | Console only | Do not consume for accessory |
| UART1 | GNSS 38400 8N1 | UART ring buffer; parse outside interrupt |
| UART2 | Keyboard 115200 8N1 | Raw events, bounded parser, resynchronize on 0xAA |
| GPIO interrupts | LoRa1 DIO1, LoRa2 DIO1, GNSS PPS | ISR timestamps/queues only; no SPI, SD, GUI or allocation in ISR |
| I2C1, GPIO0/1 | Reserved power controller / gauge | 3.3 V pull-ups; verify SMBus details before gauge integration |
| USB host | Future C5 CDC and/or S3 radio pod | Independently fused/limited VBUS; enumerate actual descriptors |
| SPI DMA | SPI_DMA_CH_AUTO, internal DMA-capable buffers | One short transaction at a time; never hold bus during packet airtime |
| SD / display DMA | Driver-managed engines | Measure memory bandwidth and worst write latency; no hard-coded shared DMA channel |

One SPI bus does **not** stop two SX1262 RF receivers operating simultaneously. Both demodulate autonomously; the P4 retrieves their buffers in short transactions. A new packet can still overwrite a receiver buffer if the host falls behind. Track IRQ-to-read latency, FIFO loss and queue drops; do not promise lossless reception. A 255-byte payload at 8 MHz takes roughly 0.26 ms of wire time before command overhead.

Start with radio worker priority 12, logger 6, GNSS 5, keyboard 5 and UI 4 as project tuning values, not proven schedulability. Use bounded queues and a single filesystem writer. Keep radio DMA buffers internal; store map cache and UI assets in PSRAM. Two 720×1280 RGB565 framebuffers consume **3,686,400 bytes**; the supplied triple-buffer display test reserves **5,529,600 bytes** before render buffers and driver allocations. Target ≤20 MB steady PSRAM use and retain a measured internal-memory margin under load.

## 4. LoRa receive design and protocol truth

Use the **E22-900M22S**, not a similarly named UART `T` module or an LLCC68 substitution. The selected module covers 850–930 MHz. The vendor's newer consolidated manual gives a 2.2 V TCXO setting and the pin mapping below. **Its website incorrectly labels pad 12 NRST; the newer PDF says pad 12 GND and pad 15 NRST.** This is a purchase/assembly gate: verify the delivered module revision against that PDF before fabricating a carrier. [S6, S7]

| E22 pad | Function | Receiver 1 | Receiver 2 |
|---:|---|---|---|
| 9 | VCC | 3.3 V | 3.3 V |
| 1–5,10–12,20,22 | GND | Ground plane | Ground plane |
| 6 | RXEN | 10 kΩ to switched 3.3 V | Same |
| 7 | TXEN | 10 kΩ to GND | Same |
| 8 | DIO2 | Unconnected; disable automatic RF-switch control | Same |
| 13 | DIO1 | GPIO4 | GPIO27 |
| 14 | BUSY | GPIO5 | GPIO32 |
| 15 | NRST | GPIO6 | GPIO33 |
| 16 | MISO | GPIO22 | GPIO22 |
| 17 | MOSI | GPIO21 | GPIO21 |
| 18 | SCK | GPIO20 | GPIO20 |
| 19 | NSS | GPIO23 + 10 kΩ pull-up | GPIO26 + 10 kΩ pull-up |
| 21 | RF ANT pad | Follow vendor RF layout; use module coax connector option | Same |

Add 100 nF + 10 µF at each module supply and short SPI connections. These are SMD modules, not breadboard-ready assemblies. The custom carrier must preserve the RF reference layout and mechanically support coax. Do not connect both antenna-pad and coax paths as arbitrary parallel feeds. Confirm the actual microcoax connector family before ordering pigtails. Start with separate 902–928 MHz antennas and strain-relieved SMA bulkheads. Never pull a pigtail by its cable or use the PCB connector as a structural mount.

Hardwired RXEN/TXEN establishes the intended receive path but is not a certified guarantee of zero RF output under arbitrary firmware. The passive driver must reject SetTx and all join/relay/beacon functions. Validate silence with a nearby receiver or analyzer. The C6 and wireless-capable keyboard also need an explicit radio-off default.

| Starting profile | Frequency | Bandwidth | SF | Coding rate | Status |
|---|---:|---:|---:|---|---|
| Meshtastic US LongFast | 906.875 MHz | 250 kHz | 11 | 4/5 | Common default, not every network |
| MeshCore USA FAQ profile | 910.525 MHz | 62.5 kHz | 7 | 4/5 | Published recommendation, not proof of local deployment |

Frequency, SF and BW alone are insufficient. Before Phase 2, export the owned test nodes' complete profile including sync word, explicit/implicit header, CRC, IQ inversion, preamble and frequency correction. Preserve it alongside every capture. Meshtastic source currently uses a 16-symbol default preamble. Do not confuse a library's 8-bit sync-word input with the SX1262's expanded register value. A packet decoder cannot recover a packet the modem never demodulated. These two startup profiles do not monitor all regional traffic. [S8–S10]

Use RadioLib's native ESP-IDF HAL as the first driver candidate; it is not automatically a drop-in Meshtastic application. Freeze a tested RadioLib commit during Phase 2, enforce the selected TCXO configuration, and exclude transmission methods from the public capture interface. The full Meshtastic/MeshCore node firmware is inappropriate as the passive default because normal nodes can transmit or relay. [S11]

Meshtastic exposes useful packet-header identifiers even when application payloads are encrypted. Names and positions require appropriate payload decoding and may never be transmitted during a survey. MeshCore advertisements can contain identity and optional name/location information; current path formats include variable hash widths. Short path hashes can collide and are not globally unique node identities. Keep parser versions and raw packets. Do not treat weak protocol guesses as valid nodes. [S8–S10]

The United States 902–928 MHz rules depend on the actual operating mode, bandwidth and other conditions; a generic “1 W is legal” statement is inadequate. In particular, the digital modulation provisions in 47 CFR 15.247 are not blanket permission for every narrow LoRa profile. Rev A is receive-only; any later transmission mode needs a separately checked regional profile and equipment basis. [S12]

## 5. UI, GNSS, storage and evidence model

**Keyboard:** use CardKB2 `Fn + Sym + 2` UART mode, 115200 8N1. Grove white/G25 is keyboard TX to P4 GPIO2; black is GND, red is 5 V. Yellow/G26 is the optional keyboard RX from GPIO3. Its MCU signals are 3.3 V despite 5 V power. Do not connect its USB power and Grove power indiscriminately. UART frames are `AA 03 KEY_ID STATE CHECKSUM`, with key ID `row*11+column`, press=1, release=2, checksum `(03+KEY_ID+STATE)&0xFF`. Test malformed frames and lost releases. USB is for programming/logs in the supplied firmware, not advertised as USB HID. [S13, S14]

The 42-key layout needs layers for a full desktop-style set. Map Fn+1 Home, Fn+2 Mesh Explorer, Fn+3 Survey, Fn+4 Logs, Fn+Space capture toggle, Fn+M observation marker, Fn+arrow page navigation; define Ctrl/Alt/F-keys through a documented layer. Publish key events to a global input service and an LVGL input device so shortcuts work outside terminals. Avoid assigning a passive shortcut to an active test. Touch remains available if the keyboard disappears.

**GNSS:** power MAX-M10S at 3.3 V, initially read its UART at 38400 8N1, validate NMEA checksums and parse fix/time/accuracy indicators; then add UBX configuration as needed. Connect PPS to GPIO48, with an ISR timestamp and UTC pairing in task context. An external active antenna must match the breakout's antenna-power arrangement. PPS improves the host timebase; UART sentences and radio IRQs still have latency and do not become RF time-of-flight measurements. [S15]

**Persistence:** 32 GB FAT32 microSD is the conservative initial target. Use append-only session files, record length + CRC, periodic fsync, rotation, and a final session manifest. Never autoformat after mount failure. A bounded RAM ring absorbs SD latency; if full, report the exact drop counter and reason. Recover complete records after an interrupted write. Export JSONL/CSV/GeoJSON/GPX; PCAP only where the payload and link-type metadata are actually supported. Do not label invented LoRa bytes as a standard Wi-Fi capture.

Suggested normalized record:

```json
{
  "schema": 1, "session": "uuid", "sequence": 42,
  "source": "lora1", "protocol": "meshtastic", "decode": "header_only",
  "monotonic_us": 123456789, "utc": null, "time_uncertainty_us": null,
  "profile_id": "us-longfast-v1", "rssi_dbm": -107, "snr_db": -7.5,
  "observer_fix": {"lat": null, "lon": null, "valid": false, "age_ms": null},
  "advertised_position": null, "estimated_position": null,
  "identity": {"kind": "protocol_node_id", "value": "example", "verified": false},
  "raw_capture_ref": "session/radio1.bin:2048", "dropped_before": 0
}
```

A handheld position is an **observation point**. A node's advertised coordinate is a separate untrusted claim. An estimated transmitter location must remain null until a documented estimation method, observations and uncertainty exist. RSSI alone never creates a map pin for the transmitter. A relayed packet's RSSI describes the last RF hop, which may not be its logical source. When GPS disappears, continue logging with monotonic time; retain but label the previous fix stale and do not stamp it as a current fix.

For offline maps, start with georeferenced raster tiles stored by zoom/x/y and a bounded tile LRU, not a Linux mapping stack or an unbounded world database. Nine 256×256 RGB565 decoded tiles need about 1.125 MiB. Start with track + observation markers over a local tile set, retain map provider attribution, and obey its offline-download terms. Cross-protocol events can share time/place context but must not automatically merge BLE random addresses, BSSIDs and mesh identities into one person or device.

## 6. Power architecture and budget

### First bench assembly

Use one known-good USB 5 V source. Start with only the P4 board on its USB-to-UART connector. A PC port may suffice for core testing but its current limit is not a full-system power specification. For display/peripheral tests use a supply path rated for the measured load and confirm cable voltage drop. Do not connect an external battery-fed 5 V rail and a PC's VBUS simultaneously until source isolation is implemented and tested.

### Proposed field assembly

Use a **keyed, replaceable 2S1P cartridge containing two matched Molicel INR-21700-P45B cells**. It is 7.2 V nominal, 8.4 V full, 4.5 Ah, **32.4 Wh**, not 9 Ah. Choose a conservative system shutdown before the loaded pack drops below the selected 5 V buck's usable input range. A matched cartridge is more controllable than allowing arbitrary loose cells to be mixed. Replacement should occur with the unit off. [S16]

Proposed circuit families: **TPS25751** USB-PD sink/controller, **BQ25798** buck-boost charger with power path, **BQ40Z50-R2** pack protection/gauging/balancing with its required external FETs, shunt, fuse and cell/temperature connections, and **Pololu D24V50F5 #2851** for prototype 5 V regulation. These are not a list of boards that can simply be wired in series. BQ25798 alone is not a cell balancer or a complete pack protector. The TI USB-PD-CHG-EVM-01 can evaluate the input/charger concept, but is not an enclosure-ready power module. [S17–S19]

Battery schematic release must include reverse-polarity handling, keyed contacts, fuse placement, independent overcurrent/overcharge/undervoltage protection, cell balancing, temperature limits, charger current limits and input-source priority. A typical “2S BMS board” is not proof of any of those specifications. Gauge calibration and chemistry setup are required before reporting an accurate percentage.

The selected prototype buck is specified from 6 V input, with dropout dependent on load; nominal 5 A capability is thermally conditional. It cannot extract every joule down to the cells' absolute discharge limit. Its present supply status is rationed/backorder, so do not make it a first-phase purchasing dependency. [S19]

### Regulated-load estimates — replace with measurements

| Load | Field planning W | Upper operating allowance W | Basis |
|---|---:|---:|---|
| P4 carrier + optional C6 | 2.00 | 3.50 | Engineering allowance; no measured board current |
| Display | 1.25 | 2.50 nominal full-brightness reference | Vendor 5 V, 0.5 A; dimmed value estimated; startup peak unknown |
| CardKB2 | 0.10 | 0.25 | Vendor standby ~19.31 mA at 5 V; upper estimate |
| 2 × SX1262 receiver assemblies | 0.08 | 0.15 | Includes allowance over module RX current |
| GNSS + antenna | 0.12 | 0.25 | Configuration/startup/antenna dependent |
| SD | 0.15 | 1.00 transient allowance | Card-specific; measure writes |
| Ancillary loads / local losses | 0.25 | 0.50 | Estimate |
| **Core total** | **3.95** | **8.15** | Not measured; coincident startup still to test |
| Future C5 / pod | not fitted | +1.0–2.0 planning | Separate measurement gate |

Design the distributed 5 V rail for **at least 3 A available at the load** with thermal margin, while respecting each USB connector/input path rating. This is capacity, not an instruction to force 3 A from a PC. A USB-PD source that can run the device and charge the pack needs a separate input power budget; a 5 V PC port should not be expected to do both at full rate.

Runtime model: `32.4 Wh × 0.85 usable fraction × 0.90 conversion = 24.8 Wh delivered`. The 15% reserve includes cutoff, aging and conditions; efficiency is an estimate, not a certified value.

| Mode | Assumed average load | Estimated runtime |
|---|---:|---:|
| Field monitoring, dimmed display | 3.5–4.5 W | 5.5–7.1 hours |
| Bright display / heavier research load | 6–8 W | 3.1–4.1 hours |
| Low-activity, screen off | 1.5–2.5 W | 9.9–16.5 hours |

These are planning scenarios. Continuous RF receive, a powered keyboard and dev-board quiescent loads prevent assuming deep-sleep runtimes. Record input current at idle, full brightness, two receivers, SD writes and USB hot-plug; then run a full discharge and charging-under-load thermal test before claiming endurance.

## 7. Preliminary bill of materials

USD prices are snapshots or **explicit allowances**, before tax/shipping. Exact source links are in the references. Availability is not reserved. Mechanical dimensions marked pending must be measured before CAD. No purchase has been made.

| Qty | Exact part / assembly | Price | Supply / interface / size | Purchase state |
|---:|---|---:|---|---|
| 1 | Waveshare ESP32-P4-Module-DEV-KIT, base 30560 | $25–40 allowance | USB 5 V; mainboard outline/mounting dimensions pending verification | Verify owner's exact board first [S1] |
| 1 | Waveshare 5-DSI-TOUCH-A, 31669 | $36.99 listed | 5 V; DSI + I2C touch; 5 inch; published thickness 7.8 mm, full outline pending | Supported selection; use correct supplied P4 FFC [S5] |
| 1 | M5Stack CardKB2 U215 | $9.95 listed, 10+ shown in stock | 5 V input, 3.3 V UART; 84.7×54.3 mm outline; drawing shows 6.15 mm stack height | Suitable for bench [S13, S14] |
| 2 | Ebyte E22-900M22S | $8–15 each allowance | 3.3 V SPI, 14×20 mm module; carrier extra | **Hold carrier purchase/layout until pad conflict and delivered revision checked** [S6, S7] |
| 2 | Custom E22 carrier + RF pigtail + 902–928 MHz antenna | $15–30 each allowance | Exact connector/antenna part pending; 50 Ω RF path | Not released; no generic IPEX substitution |
| 1 | SparkFun MAX-M10S breakout GPS-18037 | $45.95 listed in stock | 3.3 V, UART/PPS; ~44.2×30.5 mm from 1.74×1.20 inch outline | Suitable for bench [S15] |
| 1 | SparkFun GPS-14987 embedded GNSS antenna | $15–25 allowance | SMA cable; confirm current antenna specifications and stock | Recommended by breakout guide; enclosure cable route pending [S15] |
| 1 | 32 GB high-endurance microSD, FAT32 | $10–18 allowance | microSD standard outline 15×11 mm | Exact stocked card SKU remains open; do not claim endurance from capacity |
| 1 set | Data USB cable, 5 V bench supply, wiring, decoupling | $20–35 allowance | Source ratings and wire gauges selected after bench setup | Reuse verified existing equipment |
| 2 | Molicel INR-21700-P45B | $7–12 each allowance | 3.6 V nominal, 4.5 Ah each; exact cell envelope from current datasheet | Phase 7; authentic authorized supply [S16] |
| 1 | Pololu D24V50F5, item 2851 | $32.95 listed | 6–38 V → 5 V; 17.8×20.3×8.9 mm without headers | Rationed/backorder; prototype candidate [S19] |
| 1 | Custom TPS25751 + BQ25798 charger/power board | Not quoted | USB-PD, 2S configured; supporting components/layout required | Engineering hold [S17] |
| 1 | BQ40Z50-R2 protected/gauged cartridge assembly | Not quoted | 2S pack + FETs/shunt/fuse/NTC/balancing | Engineering hold [S18] |

**Core bench planning total: approximately $210–300**, including the board, display, keyboard, GNSS, two radio assemblies and basic wiring, but excluding battery engineering, PCB fabrication iterations, enclosure and instruments. Do not treat unquoted custom power electronics as a $10 accessory. If the P4 and bench supplies are already owned, subtract them.

Keyboard alternative evaluated: Solder Party's BBQ20 offers an attractive compact keyboard/trackpad arrangement, but its official listing was out of stock at $31.95. It is not the current critical-path choice. CardKB2 has no backlight or trackpad promised in this design. Reserve physical space for a navigation module later rather than consuming the remaining P4 pins now. [S20]

## 8. Expansion and software reuse

| Future subsystem | How it connects | Capability boundary |
|---|---|---|
| ESP32-C5 research board | P4 USB host → native serial/CDC interface, separately tested | 2.4/5 GHz Wi-Fi; not simultaneous capture of every band/channel |
| ESP32-S3 alternative | Same framed USB protocol | More existing firmware targets, but no 5 GHz; not selected merely because a binary exists |
| Third SX1262 | Dedicated S3 radio pod SPI + IRQ | Scans alternatives while primary two receivers stay on-channel |
| CC1101 modules | Pod SPI with individual CS, IRQ and matched RF networks | Separate 433 and 915 MHz matched options; not a broadband SDR |
| nRF24L01+ compatible module | Pod SPI, stable 3.3 V, dedicated CE/IRQ | Compatible proprietary protocols only, not general Wi-Fi/BLE capture |
| 13.56 MHz NFC | Pod SPI front end; evaluate PN532 for initial NDEF, ST25R3916 for deeper front-end work | Controller/protocol-specific capability; no universal card emulation |
| 125 kHz LF RFID | Independent front end and coil → pod | Not supplied by an HF NFC reader |
| Optional IMU | Pod I2C | Motion estimate only; integration drift does not substitute for GNSS |

The pod protocol should contain version, subsystem, sequence, monotonic timestamp, payload length, CRC and bounded credit-based flow control. Report resets, dropped records and unsynchronized clocks. Keep research capture independent of the onboard C6 management link. USB feasibility includes endpoint behavior, data rate and VBUS tests; physical USB presence alone is not an integration result.

### Existing projects reviewed — do not flash these binaries to P4

| Project | Relevant concepts / scope | License found | Integration disposition |
|---|---|---|---|
| Bruce | Unified UI/tool organization, Wi-Fi/BLE and accessory tools on supported ESP32 targets | AGPL-3.0 | Study architecture; substantial P4/IDF port; track obligations before copying |
| ESP32 Marauder | Wi-Fi/BLE discovery and supported capture on its supported boards | MIT in actual LICENSE | Candidate scanner/controller code; Arduino/board assumptions require porting |
| GhostESP Revival | Wireless scan/capture workflows on supported ESP32 hardware | GPL-3.0 | Candidate separate controller or reviewed port; preserve license duties |
| HaleHound-CYD | CYD-focused RF tool organization | **Proprietary, personal non-commercial restrictions** | Do not assume open-source reuse rights; no code imported |
| Meshtastic firmware | Radio profiles and packet handling | GPL-3.0 | Protocol research; any imported code requires compatible distribution plan |
| MeshCore | Packet formats, advertisements and path handling | MIT | Parser candidate with notices and tests |
| RadioLib | SX1262 driver and non-Arduino HAL | MIT | Preferred driver candidate; pin and validate during Phase 2 |

Repositories were inspected on the report date. No claim is made that every feature in those projects supports P4, C5 or the selected radio module. The first firmware here includes none of those applications. BLE advertisement scanning is practical; GATT browsing is an active connection and requires an explicit user action. An ESP32 is not a universal encrypted BLE connection sniffer. [S21–S27]

## 9. Mechanical direction and unresolved risks

Use **230×135×45 mm as an envelope target**, not a completed fit. The keyboard and landscape panel need a measured front-panel layout; the 5-inch diagonal is not the module outline. Do not issue STL files with fabricated mounting-hole coordinates. The CardKB2 manufacturer dimension drawing is more useful than its misleading 1 mm headline product thickness. Carrier outline, display outline, connectors and FFC bend radius remain fit-check inputs.

Plan a replaceable front bezel, rear electronics tray and isolated rear battery cartridge. Use M2.5/M3 brass inserts with measured boss coupons. PETG is appropriate for a first fit prototype; ASA is a candidate for the field enclosure after printer/process validation. Avoid conductive carbon-filled filament around RF antennas. Keep charging components away from cells, GNSS antenna and the user's palms. Put SMA bulkheads on a reinforced rail; start with approximately 80 mm separation where practical (about a quarter wavelength at 915 MHz), but verify actual isolation rather than promising it. Provide a plastic NFC window away from battery metal and ground planes. Keep SD/USB accessible and leave coax service loops and FFC strain relief.

| Risk | Impact | Close-out evidence |
|---|---|---|
| Unknown owner's hardware revision | Wrong image or wiring | Board photos, markings, ROM revision, schematic continuity |
| Ebyte pad-12 documentation contradiction | Potential short/wrong reset wiring | Delivered module confirmation; pad15 reset continuity and supplier drawing |
| Display rotation/touch transform | Misregistered input or slow UI | Four-corner test, drag test, 30-minute display run, measured frame latency |
| Carrier supply / USB backfeed | Resets or damaged port | Load-step and unplug/replug tests, reviewed power-source schematic |
| Shared SD/host/PSRAM bandwidth | Dropped captures | Two-radio + UI + SD + C6 stress run; logged latency and loss counters |
| Unknown local LoRa settings | Silent receiver mistaken for absent network | Owned known-profile transmitters and exported modem settings |
| Module self-interference | Sensitivity reduction | Receiver baseline with display, SD, GNSS, C6/C5 toggled; compare noise/loss |
| CardKB firmware mode/state | Missed modifiers or unintended RF | Frame trace for all keys, release timeout, RF-off check |
| Battery assembly not designed | Unverified portable power | Schematic review, protection thresholds, thermal/current tests, matched pack |
| Product sizes / antenna placement | Case cannot assemble or RF degrades | Measured stack drawing and printed fit coupons before full enclosure |
| Open-source license mix | Distribution restrictions | File-level dependency inventory and deliberate license decision |

## 10. Bring-up order and reproducible acceptance gates

1. **Identify the bare board.** Photograph both sides and module labels. Connect only a data USB cable to USB-to-UART. Read chip/flash identity. Select the matching silicon profile. Preserve the factory image if useful. Build and flash `00_bringup`; require expected memory sizes, PSRAM PASS, and stable heartbeats for ten minutes. Repeat cold start with serial monitor closed.
2. **Add SD, power off first.** Insert a known FAT32 card into the onboard socket. Confirm the carrier's LDO4/GPIO45 arrangement. Build with SD test enabled. Require create/fsync/read/remove/unmount PASS, no formatting, and no changes to pre-existing files. Test a missing/unformatted card produces an explicit failure rather than reformatting.
3. **Add display.** With all power removed, connect the panel's correct P4 DSI cable in the manufacturer orientation; latch both ends. Build `01_display`. Require 1280×720 logical landscape, all four touch buttons independently count, correct touch edges, no flicker/resets for 30 minutes. Verify the FFC pin count and power routing before attaching; do not assume a generic Raspberry Pi cable is interchangeable.
4. **Add CardKB2.** Set its UART mode. Power through Grove 5 V, wire TX/GND as above. Inspect raw frame traces before adding shortcuts; test press/release/chords and unplug/reconnect. Integrate an LVGL input adapter after the event parser is stable.
5. **Add GNSS.** Wire 3.3 V/GND, GNSS TX→47, optional RX←46 and PPS→48. Test outdoors with its antenna. Require valid checksum/fix data, synchronized PPS where available, and uninterrupted logging for a ten-minute antenna-shielded dropout. The stale fix must never appear current.
6. **Add one LoRa assembly.** Verify the module pin gate, rails, shorts, TCXO value and RF switch levels. Connect only receiver 1. Read status, configure RX, and capture a known owned node's packets. Require zero transmissions from the handheld, reproducible packet metadata and explicit CRC/error counters.
7. **Add receiver 2.** Repeat individual checks then run both while UI refreshes and SD writes. Use sequence-numbered owned test traffic and retain the transmit-side reference logs. A useful initial acceptance target is ≥99% reception relative to each isolated receiver baseline, with every additional host-side loss counted; characterize RF collisions separately. Do not imply that target is already achieved.
8. **Integrate launcher / Mesh Explorer.** Test Home, Mesh, Survey, Logs, Settings; start/stop sessions; SD removal; GPS loss; radio timeout; reboot recovery. No app may silently enable active testing.
9. **Power and case.** Only after current measurements, release battery circuit and measured CAD. Validate full runtime, temperature, charger load sharing, low-voltage shutdown and source changes. Then perform repeatable field surveys.

### Milestone definitions

| Phase | Deliverable | Acceptance |
|---|---|---|
| 0 | This baseline + exact owner's revision closure | No open pin/power contradiction in approved assembly |
| 1 | Launcher, display, keyboard, GNSS, SD and measured supply status | 2-hour bench run; correct hot-unplug/error behavior |
| 2 | Two independent receive-only radios | Known profile packets and concurrent logging test above |
| 3 | Mesh Explorer inventory, sightings, maps | Raw-to-decoded fixtures; no false geographic claims; offline export round-trip |
| 4 | Dedicated Wi-Fi/BLE controller | Approved scan/capture test set; management remains usable; loss quantified |
| 5 | Optional radio/NFC pods | Individual electrical and protocol tests per module |
| 6 | Unified event pipeline | Concurrent load, bounded memory, logged backpressure, recovered sessions |
| 7 | Battery and printable enclosure | Protection/thermal/runtime tests and measured mechanical fit |
| 8 | Field-validated release | Repeated surveys, fault recovery, build manifest and documented limitations |

The supplied test applications implement the first core/SD checks and display/touch check. They do **not** implement the launcher, keyboard driver, GNSS parser or LoRa decoding yet. Those are the next staged firmware work items, with the above measurable completion criteria. Exact development commands and expected output are in **SETUP.md**; actual compiler results are in **BUILD-RESULTS.md**.

## Primary references

All accessed 25 September 2026. Linked prices/availability can change. Source documents prevail over this proposed wiring if the owner's hardware differs.

- **S1** [Waveshare board documentation](https://docs.waveshare.com/ESP32-P4-Module-DEV-KIT) and [official product](https://www.waveshare.com/esp32-p4-module-dev-kit.htm).
- **S2** [Pinned Waveshare repository](https://github.com/waveshareteam/ESP32-P4-Platform/tree/6f78fa810ec505048c1941e3d09cefc9f29129bd), particularly `docs/CI.md` and `docs/ESP32P4_REVISION_CONFIG.md`.
- **S3** [Official carrier schematic and placement PDF](https://files.waveshare.com/wiki/ESP32-P4-Module-DEV-KIT/ESP32-P4-Module-DEV-KIT.pdf).
- **S4** [Waveshare BSP 2.0.1](https://components.espressif.com/components/waveshare/esp32_p4_platform/versions/2.0.1/readme) and [BSP source snapshot](https://github.com/waveshareteam/Waveshare-ESP32-components/tree/bfeb6e6d5737178cdde78b630c8118074da0a657/bsp/esp32_p4_platform).
- **S5** [5-DSI-TOUCH-A](https://www.waveshare.com/5-dsi-touch-a.htm) and [panel wiki](https://www.waveshare.com/wiki/5-DSI-TOUCH-A).
- **S6** [Ebyte E22-900M22S specifications](https://www.cdebyte.com/products/E22-900M22S/1), [conflicting web pin table](https://www.cdebyte.com/products/E22-900M22S/2), [manufacturer store](https://ebyteiot.com/).
- **S7** [Current E22-M consolidated manual](https://www.cdebyte.com/pdf-down.aspx?id=4216), E22-900M22S pin table and TCXO section; [downloads page](https://www.cdebyte.com/products/E22-900M22S/4).
- **S8** [Meshtastic LoRa configuration](https://meshtastic.org/docs/configuration/radio/lora/) and [packet design](https://meshtastic.org/docs/overview/mesh-algo/).
- **S9** [Meshtastic RadioInterface source](https://github.com/meshtastic/firmware/blob/develop/src/mesh/RadioInterface.cpp), [header](https://github.com/meshtastic/firmware/blob/develop/src/mesh/RadioInterface.h).
- **S10** [MeshCore FAQ](https://github.com/meshcore-dev/MeshCore/blob/main/docs/faq.md) and [packet format](https://github.com/meshcore-dev/MeshCore/blob/main/docs/packet_format.md).
- **S11** [RadioLib native ESP-IDF instructions](https://github.com/jgromes/RadioLib/tree/master/examples/NonArduino/ESP-IDF).
- **S12** [47 CFR 15.247, current eCFR](https://www.ecfr.gov/current/title-47/chapter-I/subchapter-A/part-15/subpart-C/section-15.247).
- **S13** [CardKB2 official shop](https://shop.m5stack.com/products/cardkb2-keyboard-unit-esp32-c61), [protocol documentation](https://docs.m5stack.com/en/unit/Unit_CardKB2).
- **S14** [CardKB2 schematic](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/1225/Unit_CardKB2.pdf), [mechanical drawing](https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/1225/U215-Unit_CardKB2_Dimension_Diagram.pdf).
- **S15** [SparkFun MAX-M10S product](https://www.sparkfun.com/sparkfun-gnss-receiver-breakout-max-m10s-qwiic.html), [hardware/antenna guide](https://docs.sparkfun.com/SparkFun_u-blox_MAX-M10S/single_page/).
- **S16** [Molicel P45B datasheet](https://www.molicel.com/wp-content/uploads/INR21700P45B_1.4_Product-Data-Sheet-of-INR-21700-P45B-80109.pdf).
- **S17** [TI BQ25798](https://www.ti.com/product/BQ25798), [TPS25751](https://www.ti.com/product/TPS25751), [charger evaluation board](https://www.ti.com/tool/USB-PD-CHG-EVM-01).
- **S18** [TI BQ40Z50-R2](https://www.ti.com/product/BQ40Z50-R2).
- **S19** [Pololu D24V50F5 #2851 specifications](https://www.pololu.com/product/2851/specs).
- **S20** [Solder Party BBQ20 keyboard](https://www.solder.party/docs/bbq20kbd/) and [manufacturer shop](https://lectronz.com/stores/solderparty).
- **S21** [Bruce repository/license](https://github.com/pr3y/Bruce).
- **S22** [ESP32 Marauder repository](https://github.com/justcallmekoko/ESP32Marauder) and [MIT license](https://github.com/justcallmekoko/ESP32Marauder/blob/master/LICENSE).
- **S23** [GhostESP Revival](https://github.com/GhostESP-Revival/GhostESP).
- **S24** [HaleHound-CYD](https://github.com/JesseCHale/HaleHound-CYD) and [restrictive license](https://github.com/JesseCHale/HaleHound-CYD/blob/main/LICENSE).
- **S25** [Meshtastic firmware](https://github.com/meshtastic/firmware), [MeshCore](https://github.com/meshcore-dev/MeshCore), [RadioLib](https://github.com/jgromes/RadioLib).
- **S26** [ESP32-C5-DevKitC-1 v1.2 guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c5/esp32-c5-devkitc-1/user_guide.html).
- **S27** [ESP-IDF v5.5.5 ESP32-P4 setup](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32p4/get-started/index.html).
