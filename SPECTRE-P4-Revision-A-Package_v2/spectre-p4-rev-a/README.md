# SPECTRE-P4 Revision A

Start with [SETUP.md](SETUP.md) for the bare-board test. Read [docs/Revision-A.md](docs/Revision-A.md) for architecture, pin mapping, wiring, preliminary BOM, power estimates, risks and staged acceptance tests.

- `firmware/00_bringup`: ESP-IDF 5.5.5 core and optional onboard SD test.
- `firmware/01_display`: selected 5-inch panel and four-corner touch test source.
- `BUILD-RESULTS.md`: actual compilation results and limitations.
- `LICENSE`: MIT terms for original firmware in this package. External components retain their licenses.

No physical P4 board was connected during preparation. Match silicon revision before building/flashing. Battery circuitry and the SMD LoRa carrier require further electrical release; the architecture diagram is not a ready-to-fabricate power schematic.

## A1 update: touchscreen-only HAT

The keyboard is removed. `hardware/HAT-A1.md` defines the carrier PCB, `hardware/pinmap.json` captures net assignments, and `hardware/spectre_hat_a1_pins.h` exposes firmware constants. Confirm the exact physical mainboard before releasing the PCB. No Gerbers or fabrication-ready KiCad files are claimed in this package.
