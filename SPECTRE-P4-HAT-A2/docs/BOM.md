# HAT A2 — engineering BOM

Not a purchasing release. Generic passives require final voltage, tolerance, effective capacitance and supplier selection. Hardware/connector mating and radio revision checks remain open.

| Ref | Value / module | MPN / status | Package | Fit |
|---|---|---|---|---|
| J1 | P4 GPIO - SOCKET ON BOTTOM | SSW-120-01-G-D | P4_P6_Mating_2x20_Bottom | Fit |
| U1 | E22-900M22S | E22-900M22S | E22_900M22S_2026 | Fit |
| U2 | E22-900M22S | E22-900M22S | E22_900M22S_2026 | Fit |
| U3 | TPS7A2033PDBVR | TPS7A2033PDBVR | SOT-23-5 | Fit |
| F1 | 0.25A PTC | MF-NSMF025/30X-2 | Fuse_1206_3216Metric | Fit |
| C1 | 4.7uF | GENERIC_X7R_4.7uF_10V | C_0805_2012Metric | Fit |
| C2 | 4.7uF | GENERIC_X7R_4.7uF_10V | C_0805_2012Metric | Fit |
| C3 | 100nF | GENERIC_X7R_100nF_10V | C_0603_1608Metric | Fit |
| R1 | 33R | GENERIC_0603_33R | R_0603_1608Metric | Fit |
| R2 | 33R | GENERIC_0603_33R | R_0603_1608Metric | Fit |
| R7 | 0R | GENERIC_0603_0R | R_0603_1608Metric | Fit |
| C4 | 10uF | GENERIC_X7R_10uF_10V | C_0805_2012Metric | Fit |
| C5 | 100nF | GENERIC_X7R_100nF_10V | C_0603_1608Metric | Fit |
| R8 | 10k | GENERIC_0603_10k | R_0603_1608Metric | Fit |
| R9 | 10k | GENERIC_0603_10k | R_0603_1608Metric | Fit |
| R10 | 10k | GENERIC_0603_10k | R_0603_1608Metric | Fit |
| R11 | 0R | GENERIC_0603_0R | R_0603_1608Metric | Fit |
| C6 | 10uF | GENERIC_X7R_10uF_10V | C_0805_2012Metric | Fit |
| C7 | 100nF | GENERIC_X7R_100nF_10V | C_0603_1608Metric | Fit |
| R12 | 10k | GENERIC_0603_10k | R_0603_1608Metric | Fit |
| R13 | 10k | GENERIC_0603_10k | R_0603_1608Metric | Fit |
| R14 | 10k | GENERIC_0603_10k | R_0603_1608Metric | Fit |
| R20 | 0R | GENERIC_0603_0R | R_0603_1608Metric | Fit |
| C10 | 10uF | GENERIC_X7R_10uF_10V | C_0805_2012Metric | Fit |
| J2 | GNSS 3V3 UART PPS | 53047-0510 | Molex_PicoBlade_53047-0510_1x05_P1.25mm_Vertical | Fit |
| J3 | EXP UART SIGNAL ONLY | 53047-0610 | Molex_PicoBlade_53047-0610_1x06_P1.25mm_Vertical | Fit |
| J4 | EXP I2C 3V3 | 53047-0410 | Molex_PicoBlade_53047-0410_1x04_P1.25mm_Vertical | Fit |
| R21 | 4.7k | GENERIC_0603_4.7k | R_0603_1608Metric | DNP |
| R22 | 4.7k | GENERIC_0603_4.7k | R_0603_1608Metric | DNP |
| TP1 | 5V_FUSED | PCB feature | TestPoint_Pad_D1.5mm | Fit |
| TP2 | 3V3_AUX | PCB feature | TestPoint_Pad_D1.5mm | Fit |
| TP3 | GND | PCB feature | TestPoint_Pad_D1.5mm | Fit |

External: SparkFun GPS-18037; Waveshare ESP32-P4-Module-DEV-KIT with its display/FFC; appropriate antennas and strain-relieved coax pigtails; J2/J3/J4 mating harnesses; insulating supports. Expansion modules are not included as fitted BOM items.

TPS7A2033PDBVR: IN=1, GND=2, EN=3, NC=4, OUT=5. E22 land geometry follows the consolidated Ebyte module manual; the physical module revision must match.
