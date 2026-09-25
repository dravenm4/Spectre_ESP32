# Build and verification results

Date: 25 September 2026. Compilation ran in an isolated Linux build environment using Python 3.12 and ESP-IDF v5.5.5 at commit `b774170ff46c393eeb5e495ea37936038d3f4f4f`. The Windows and Ubuntu 24.04 host instructions were documented, not executed on the user’s machines.

| Configuration | Compiler result | Application image size | SHA-256 of checked image |
|---|---|---:|---|
| v3.x, core only | PASS | 221,936 bytes | `caa75ab99aac7e19da3362053dc9658659093084031e02ac5eafe01c241e161e` |
| pre-v3, SD enabled | PASS | 326,112 bytes | `ac3f26d6866c2ab3e602a95908b490339872c9cdb94bd0d59772b40216519a33` |

Both builds passed application and bootloader partition-size checks. The first core build exposed a bootloader overflow with INFO logging; the shipped defaults select WARN to fit the standard 0x8000 partition-table boundary. The SD build exposed missing explicit `esp_random.h` and `sdmmc_cmd.h` includes; both are fixed in the shipped source. Final compilation logs contained no C compiler warnings from these applications.

Generated configs were checked for 16 MB flash, PSRAM enabled, correct silicon-family selection, and the intended SD enable state. The source package intentionally excludes generated configs, build folders, binaries and downloaded SDK dependencies; rebuild for the identified physical silicon using SETUP.md.

## Display test status

The display/touch application's component manifest resolved and generated `dependencies.lock`. Dependency acquisition then encountered an execution-environment network policy block for `components-file.espressif.com`. No display executable was produced or claimed as verified. The supplied source must still compile and pass its four-corner hardware test on a development machine with access to the official component service. No alternate endpoint or verification bypass was used.

## Hardware tests not performed

No board, display, keyboard, GNSS, radios, SD card or battery hardware was attached here. In particular, PSRAM PASS and SD PASS in SETUP.md are **expected output**, not measurements obtained from a physical board. Power figures are budget assumptions, not measured currents. Radio concurrency, RF silence, USB source isolation, daylight readability, battery protection and enclosure fit remain acceptance tests listed in the design.

The initial application does not implement GNSS, keyboard parsing, radio capture or Mesh Explorer. Its purpose is to establish a reproducible, narrowly scoped hardware starting point.

## A1 documentation/hardware-contract update

Touchscreen-only HAT design inputs were added. The previously checked firmware source is unchanged; no new firmware or hardware test is claimed. GPIO uniqueness and exclusion of reserved mainboard functions were checked for the proposed HAT net assignments.
