/* Proposed SPECTRE-P4 HAT A1 pin contract. MIT.
 * NOT a fabrication release. P4 GPIO numbers, not header-hole numbers.
 * This file only defines constants and does not initialize hardware. */
#pragma once
#define SPECTRE_HAT_PROFILE "spectre_hat_a1"
#define SPECTRE_HAT_KEYBOARD_FITTED 0
#define SPECTRE_PIN_SPI_SCLK 20 /* P6 schematic pin 14; P4 out */
#define SPECTRE_PIN_SPI_MOSI 21 /* P6 schematic pin 12; P4 out */
#define SPECTRE_PIN_SPI_MISO 22 /* P6 schematic pin 11; P4 in */
#define SPECTRE_PIN_LORA1_NSS 23 /* P6 schematic pin 8; P4 out */
#define SPECTRE_PIN_LORA1_DIO1 4 /* P6 schematic pin 17; P4 in */
#define SPECTRE_PIN_LORA1_BUSY 5 /* P6 schematic pin 15; P4 in */
#define SPECTRE_PIN_LORA1_NRST 6 /* P6 schematic pin 16; P4 out */
#define SPECTRE_PIN_LORA2_NSS 26 /* P6 schematic pin 32; P4 out */
#define SPECTRE_PIN_LORA2_DIO1 27 /* P6 schematic pin 37; P4 in */
#define SPECTRE_PIN_LORA2_BUSY 32 /* P6 schematic pin 25; P4 in */
#define SPECTRE_PIN_LORA2_NRST 33 /* P6 schematic pin 30; P4 out */
#define SPECTRE_PIN_GNSS_TX 46 /* P6 schematic pin 35; P4 out */
#define SPECTRE_PIN_GNSS_RX 47 /* P6 schematic pin 38; P4 in */
#define SPECTRE_PIN_GNSS_PPS 48 /* P6 schematic pin 34; P4 in */
