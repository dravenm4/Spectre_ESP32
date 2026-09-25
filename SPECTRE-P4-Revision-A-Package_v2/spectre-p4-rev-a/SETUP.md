# SPECTRE-P4: exact first setup

Use **ESP-IDF v5.5.5**, target **esp32p4**. Run commands in an ESP-IDF environment, not a ComfyUI, vLLM or other existing Python environment. IDF creates and manages its own Python environment. No Linux machine is required at runtime; Ubuntu below is only a development host.

## 1. Install on Ubuntu 24.04

Open a normal terminal outside any existing virtual environment. Install host prerequisites:

```bash
sudo apt update
sudo apt install -y git wget flex bison gperf python3 python3-pip python3-venv cmake ninja-build ccache libffi-dev libssl-dev dfu-util libusb-1.0-0
mkdir -p ~/esp
cd ~/esp
git clone --branch v5.5.5 --recursive https://github.com/espressif/esp-idf.git esp-idf-v5.5.5
cd ~/esp/esp-idf-v5.5.5
./install.sh esp32p4
. ./export.sh
idf.py --version
```

Expected version: `ESP-IDF v5.5.5`. In every new terminal activate it with:

```bash
. ~/esp/esp-idf-v5.5.5/export.sh
```

For a permission error opening the serial port:

```bash
sudo usermod -aG dialout "$USER"
```

Then sign out of the desktop and back in. Do not routinely run flashing as root. Connect the board and identify the new device:

```bash
ls -l /dev/serial/by-id/
```

Use that stable device path if available; `/dev/ttyUSB0` below is an example. A USB-to-UART bridge may instead enumerate differently.

## 2. Install on Windows 11

1. Download the official **Espressif Installation Manager / ESP-IDF installer** from [Espressif tools](https://dl.espressif.com/dl/esp-idf/).
2. Install **ESP-IDF 5.5.5** with the **ESP32-P4** tools. Include Git, Python, CMake, Ninja and the serial bridge drivers offered by the official installer. Use a short path such as `C:\Espressif`; avoid OneDrive and paths with spaces for the first build.
3. Open the installer's **ESP-IDF 5.5.5 PowerShell** shortcut. Do not use an unrelated Python venv. Run `idf.py --version` and confirm 5.5.5.
4. Extract the supplied ZIP under `C:\esp\spectre-p4-rev-a`. In Device Manager → Ports, identify the COM port appearing when you plug the board's **USB-to-UART** connector in. `COM5` below is an example.

If the installer does not list the pinned release, use its custom/repository release option for the tag `v5.5.5`; do not silently substitute the newest IDF. The version pin is part of the tested baseline. The official [P4 getting-started guide](https://docs.espressif.com/projects/esp-idf/en/v5.5.5/esp32p4/get-started/index.html) covers installer prerequisites and driver recovery.

## 3. Identify the actual hardware before flashing

Initially disconnect display, SD and all expansion peripherals. Connect one USB data/power cable to the carrier's **USB-to-UART** port. Record front/back board photos, PCB text, module text and output from:

Windows ESP-IDF PowerShell:

```powershell
python -m esptool --chip esp32p4 --port COM5 chip_id
python -m esptool --chip esp32p4 --port COM5 flash_id
```

Ubuntu ESP-IDF terminal:

```bash
python -m esptool --chip esp32p4 --port /dev/ttyUSB0 chip_id
python -m esptool --chip esp32p4 --port /dev/ttyUSB0 flash_id
```

ESP-IDF 5.5.5 installs esptool 4.12.0 in the environment used for this package; its command spelling uses underscores. If automatic download mode fails: hold BOOT, tap RESET, release BOOT, then retry. Do not use a force-flash option to bypass a silicon-revision mismatch.

Expected installed flash is 16 MB. Silicon revision determines the build profile:

| ROM reports | Use | Meaning |
|---|---|---|
| v3.x | `rev3` | `SELECTS_REV_LESS_V3=n`, minimum revision 3.00 |
| v1.x or another confirmed supported pre-v3 production part ≥1.00 | `rev1` | `SELECTS_REV_LESS_V3=y`, minimum revision 1.00 |
| Engineering sample v0.x or unclear identification | Stop before flashing | Requires separate documented compatibility profile |

This is **silicon** revision, not accessory kit A/B/C. CPU clock and memory behavior also depend on silicon. The projects use IDF defaults for the selected silicon, rather than hard-coding an unsupported clock.

Optional: preserve the existing full 16 MB flash **after flash_id confirms the size**. This reads the board; it does not erase it:

```powershell
python -m esptool --chip esp32p4 --port COM5 read_flash 0 0x1000000 factory-backup.bin
```

Ubuntu uses the same command with its serial path. Flashing the test project replaces the existing application/partition table. The test code does not explicitly erase NVS or format SD, but a changed partition layout is still a firmware replacement. Keep your backup outside the build directory.

## 4. Build the bare-board core test

From the extracted `firmware/00_bringup` directory, use **one** matching profile.

Windows example, v3.x:

```powershell
cd C:\esp\spectre-p4-rev-a\firmware\00_bringup
idf.py -B build-rev3 -D SDKCONFIG=sdkconfig.rev3 -D "SDKCONFIG_DEFAULTS=sdkconfig.defaults;config/rev3.defaults" set-target esp32p4
idf.py -B build-rev3 -D SDKCONFIG=sdkconfig.rev3 build
idf.py -B build-rev3 -D SDKCONFIG=sdkconfig.rev3 -p COM5 flash monitor
```

Ubuntu example, v3.x (adjust extraction location):

```bash
cd ~/esp/spectre-p4-rev-a/firmware/00_bringup
idf.py -B build-rev3 -D SDKCONFIG=sdkconfig.rev3 -D 'SDKCONFIG_DEFAULTS=sdkconfig.defaults;config/rev3.defaults' set-target esp32p4
idf.py -B build-rev3 -D SDKCONFIG=sdkconfig.rev3 build
idf.py -B build-rev3 -D SDKCONFIG=sdkconfig.rev3 -p /dev/ttyUSB0 flash monitor
```

For supported pre-v3 silicon, replace `rev3` with `rev1` in all three commands, including the defaults filename. Quoting the semicolon-separated defaults is required on both shells. Do not reuse a generated sdkconfig or build directory across silicon profiles. Run `set-target` only for initial configuration, not every incremental build; it can reset configuration.

Expected application output includes:

```text
SPECTRE-P4 bring-up; IDF v5.5.5; silicon rev ...
flash=16777216 bytes (ESP_OK), PSRAM=33554432 bytes
PSRAM 1 MiB pattern test: PASS
SD test disabled; no external GPIO initialized; no radio driver started
BRINGUP PASS
heartbeat=1 uptime_ms=... internal_free=... psram_free=...
```

Exit monitor with **Ctrl+]**. Require ten minutes without panic/reset and stable free-memory readings. Then unplug/replug with monitor closed to ensure it starts independently. This firmware does not blink a guessed LED pin and does not enable the C6, Wi-Fi, BLE or LoRa. It tests a 1 MiB allocated PSRAM block in addition to the enabled IDF startup memory test; it is not a full manufacturing memory qualification.

## 5. Enable the onboard SD check

Only after confirming the carrier matches the documented **LDO4 + GPIO45 active-low** SD supply, power off and insert a FAT32 test card with backed-up contents. No SD wires are added.

Example v3.x (same syntax works in PowerShell with double quotes):

```bash
idf.py -B build-rev3-sd -D SDKCONFIG=sdkconfig.rev3-sd -D 'SDKCONFIG_DEFAULTS=sdkconfig.defaults;config/rev3.defaults;config/sd.defaults' set-target esp32p4
idf.py -B build-rev3-sd -D SDKCONFIG=sdkconfig.rev3-sd build
idf.py -B build-rev3-sd -D SDKCONFIG=sdkconfig.rev3-sd -p /dev/ttyUSB0 flash monitor
```

For pre-v3 replace each `rev3` with `rev1`. On Windows use `-p COM5`.

The program mounts slot 0, 4-bit at 20 MHz; creates a unique `SPxxxxxx.TST` file with exclusive creation, writes and syncs a short payload, reads/compares it, removes it on success and unmounts. It never formats or overwrites an existing named file. A failed test can leave its new probe file for diagnosis. Expected line:

```text
SD create/sync/read/remove/unmount: PASS
```

Do not use this SD mount alongside the BSP's SD mount in the same application. There must be one owner of the SD host and its power-control handle. The card is powered off after this one-shot test.

## 6. Display/touch test

**Status: source supplied; compilation was blocked here during dependency acquisition. Hardware behavior is untested.**

With all power removed, attach only the chosen **5-DSI-TOUCH-A** using the manufacturer's P4 cable and orientation. This project selects the 5-inch panel explicitly; it does not use the BSP's default 10.1-inch selection.

Change into `firmware/01_display`, then run the same silicon-specific three commands from section 4. The first configure needs internet access to the Espressif component registry. `main/idf_component.yml` pins Waveshare BSP 2.0.1 and IDF 5.5.5; the resolved component dependency lock is included if resolution completed. Do not substitute an arbitrary LCD driver or disable dependency verification to make a build pass.

The application requests 90-degree rotation and displays four numbered touch buttons. Each should increment independently and log `TOUCH corner=...`. The logical size should be 1280×720. If touch is mirrored or rotated, record exactly which physical corner activates which label before changing the transform flags; do not guess several flags together. The BSP owns I2C0, display power and touch initialization. Nothing in this project enables SD or external radio pins.

## 7. What comes next

Follow `docs/Revision-A.md`, section 10, in order: touch launcher → GNSS/fix service → first radio → second radio → persistent sessions and Mesh Explorer. First close the exact-board revision and radio-module pin documentation gates. The functional block diagram does not specify complete battery wiring; its detailed circuit is a separate engineering milestone.

## Carrier HAT A1 update

The design now uses touchscreen input only. See `hardware/HAT-A1.md`; use `hardware/pinmap.json` and `hardware/spectre_hat_a1_pins.h` as the proposed shared hardware/firmware pin contract. The files are design inputs, not PCB fabrication output. Existing test applications are unchanged.
