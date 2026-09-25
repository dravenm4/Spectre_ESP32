# Mechanical definition and remaining checks

Carrier: 212 × 128 mm, four copper layers, provisional 1.6 mm board thickness. Coordinates below use the HAT top-left corner as (0,0), X right, Y down. KiCad's board origin is offset by (20,20) mm.

The mainboard outline lies at (5,65), 85 × 56 mm. Waveshare's official 20250427 mechanical package supplies the 58 × 49 mm mounting pattern and Ø3 mm holes. HAT holes H1–H4: (8.5,68.5), (66.5,68.5), (8.5,117.5), (66.5,117.5). Extra carrier support holes: (4,4), (208,4), (208,124), (98,124).

J1 pin 1 is at (13.37,67.27), pin 2 at (13.37,69.81); twenty columns on 2.54 mm pitch. Pad center offsets were derived from the published header body position and standard pitch, rather than measured from a purchased board. A 1:1 fit check remains necessary. Candidate socket: Samtec SSW-120-01-G-D. Final standoff length requires the socket's actual mating depth and mainboard pin height; do not assume body height equals board-to-board spacing.

Two routed clearance openings expose the mainboard module/FFC area and tall connectors:

| Opening | X,Y | Width × height |
|---|---|---|
| USB/Ethernet clearance | 70,65 | 22 × 58 mm |
| Module/antenna/FFC access | 12,77 | 50 × 46 mm |

The openings are provisioned from manufacturer geometry. Physical checks must still confirm boot/reset access, SD removal, FFC insertion and bend radius, C6 antenna clearance, component heights and assembly sequence. The remaining PCB frame needs support at the extra holes. No final enclosure is implied.

## Module space

| Module | Envelope X,Y | Space (mm) | Implementation |
|---|---|---|---|
| LoRa 1 | center 18,18 | E22 body 14 × 20 | Actual solder footprint and electrical nets |
| LoRa 2 | center 48,18 | E22 body 14 × 20 | Actual solder footprint and electrical nets |
| GPS-18037 GNSS | 75,5 | 50 × 35 | Harness J2; breakout mounting adapter unresolved |
| LoRa 3 pod | 133,5 | 27 × 29 | Reserved only |
| nRF24 pod | 166,5 | 37 × 29 | Reserved only |
| CC1101 433 | 96,42 | 30 × 30 | Reserved only |
| CC1101 915 | 130,42 | 30 × 30 | Reserved only |
| C5 board | 175,38 | 32 × 85 | Reserved only |
| Radio hub MCU | 96,77 | 30 × 45 | Reserved only |
| HF NFC | 130,73 | 42 × 55 | Reserved only; antenna clearances unqualified |

**Reserved envelopes are not mounting footprints, verified fit or completed electrical interfaces.** The LF reader/interface and coil do not yet have a selected module or qualified bay. NFC/LF antennas may require placement away from the PCB, batteries and other metal. Cable bends and antenna keepouts must be added to each exact part's body dimensions. A replacement module that fits the rectangle may still fail the antenna, connector or mounting requirements.

The present CAD therefore implements the dual-LoRa/GNSS core; it does not yet satisfy a fully wired, all-module carrier. Exact expansion module variants, power architecture, inter-module bus allocation and mounting patterns are required for that release. The layout preserves candidate space while leaving their copper and mounting details open.

## Sources

- [Waveshare hardware resources](https://docs.waveshare.com/ESP32-P4-Module-DEV-KIT/Resources-And-Documents)
- [Official mechanical ZIP, 20250427](https://files.waveshare.com/wiki/ESP32-P4-Module-DEV-KIT/ESP32-P4-Module-DEV-KIT-20250427.zip)
- [Samtec socket](https://www.samtec.com/products/ssw-120-01-g-d)
- [Samtec SSW drawing](https://suddendocs.samtec.com/catalog_english/ssw_th.pdf)
- [TI TPS7A20 datasheet](https://www.ti.com/lit/ds/symlink/tps7a20.pdf)

See prior HAT A1 design definition for system requirements. A2's actual CAD, connector contract and status supersede A1's provisional geometry. Neither revision is a fabrication release.
- [Ebyte E22-900M22S documentation](https://www.cdebyte.com/products/E22-900M22S/4), [consolidated module manual](https://www.cdebyte.com/pdf-down.aspx?id=4216)
- [SparkFun MAX-M10S hardware guide](https://docs.sparkfun.com/SparkFun_u-blox_MAX-M10S/single_page/)
