# SPECTRE-P4 HAT A2 — connector and firmware contract

This is a board-specific Waveshare ESP32-P4-Module-DEV-KIT carrier, not a Raspberry Pi HAT. Physical keyboard omitted. The P4, touch display and onboard microSD are existing assemblies.

## Mainboard interface

J1 is a 40-contact 2.54 mm socket mounted on the **bottom**. Numbers refer to Waveshare P6 electrical pin numbers. The top-view board coordinates put odd pins on the row nearer the mainboard's upper edge. Inspect the mating orientation before power.

| Signal | P4 GPIO | J1/P6 pin |
|---|---:|---:|
| SPI clock | 20 | 14 |
| SPI MOSI | 21 | 12 |
| SPI MISO | 22 | 11 |
| LoRa 1 NSS | 23 | 8 |
| LoRa 1 DIO1 | 4 | 17 |
| LoRa 1 BUSY | 5 | 15 |
| LoRa 1 reset | 6 | 16 |
| LoRa 2 NSS | 26 | 32 |
| LoRa 2 DIO1 | 27 | 37 |
| LoRa 2 BUSY | 32 | 25 |
| LoRa 2 reset | 33 | 30 |
| GNSS TX from P4 | 46 | 35 |
| GNSS RX into P4 | 47 | 38 |
| GNSS PPS | 48 | 34 |
| Expansion UART TX | 3 | 20 |
| Expansion UART RX | 2 | 22 |
| Expansion I2C SDA | 0 | 24 |
| Expansion I2C SCL | 1 | 21 |

5 V input: J1 pins 1 and 3. Ground: 5, 10, 13, 19, 26, 29, 33, 40. The P4 3.3 V pins 2 and 18 are unconnected to the HAT's independently regulated rail. Other unused J1 pins remain unconnected. Do not infer Raspberry Pi pin functions from connector shape.

## PicoBlade harnesses

Pin numbers follow KiCad pad numbers / Molex manufacturer drawings, **not** wire colors or an arbitrary left-to-right view. Confirm pin 1 from the assembled connector before crimping. These are genuine Molex PicoBlade 1.25 mm connectors; JST-GH and other 1.25 mm products are not assumed compatible.

| Ref | PCB connector | Mating housing | Pin order |
|---|---|---|---|
| J2 | Molex 53047-0510 | 51021-0500 | 1 GND; 2 3.3 V GNSS; 3 P4 TX → GNSS RX; 4 P4 RX ← GNSS TX; 5 PPS |
| J3 | Molex 53047-0610 | 51021-0600 | 1 GND; 2 NC; 3 P4 TX; 4 P4 RX; 5 NC; 6 GND |
| J4 | Molex 53047-0410 | 51021-0400 | 1 GND; 2 3.3 V AUX; 3 SDA; 4 SCL |

J2 terminates at the SparkFun MAX-M10S GPS-18037 breakout's GND, 3V3, RX, TX and PPS pads. The breakout does not natively have this custom five-pin socket. This requires a short, explicitly wired harness. Use suitable premade PicoBlade leads or the housing's specified terminals for the chosen wire gauge.

J3 provides **signals only**. A future radio hub or C5 needs a separately engineered power supply and coordinated power sequencing. Do not drive an unpowered endpoint. J4 is a custom I2C connector, not the Qwiic pinout. R21/R22 4.7 kΩ pull-ups are DNP; fit only after checking the bus's existing pull-ups. GPIO0/1's former reservation for power telemetry is now the optional expansion I2C interface.

Display/touch stays on the mainboard's vendor DSI/FFC connection. Radio antennas use each E22 module's coax connector; the carrier's ANT pads remain open. Antenna pigtails require external strain relief.

## Power and radio behavior

Host 5 V → F1 0.25 A PTC → TPS7A2033PDBVR → 3V3_AUX. The preliminary aggregate continuous AUX budget is 150 mA, including both receivers, GNSS, active antenna load and any J4 device. This is a design limit to verify, not measured capability. At 150 mA the LDO dissipates approximately 0.255 W; check temperature and PTC derating.

R7/R11/R20 are removable 0 Ω branch links for measurement. Remove or fit only with all power disconnected. They do not provide GPIO isolation or hot-plug support. No battery charger or external power injection is implemented.

The E22 RXEN pins have 10 kΩ pull-ups; TXEN is grounded. NSS and reset have 10 kΩ pull-ups. Firmware must use the matching receive configuration, disable automatic DIO2 RF-switch control, and apply the module's documented TCXO setup. These connections are not a claim of certified RF isolation.
