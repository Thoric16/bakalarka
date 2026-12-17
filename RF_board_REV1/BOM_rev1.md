# RF board rev1 – Bill of Materials

Revised BOM for the 10.4 GHz RF transceiver board, based on *Bakalarka BOM.xlsx* (RF board sheet). Prices are in CZK for 1 pc from Mouser; totals are for **2 boards**.

## ⚠️ Open items

- **PAT1220-C-10DB-T5 (10 dB LO attenuator):** the part is rated to DC–10 GHz, but the design runs the LO at 10.4 GHz. Check that this variant covers 10.4 GHz (or find a 16 GHz-rated variant) before you order.
- **SMA–SMA cable:** no part number, quantity or price in the source BOM yet. The link points to Mini-Circuits [FL086-12SM+](https://cz.mouser.com/en/ProductDetail/Mini-Circuits/FL086-12SM%2b?qs=ulEaXIWI0c86NNb9A0GEDQ%3D%3D). It is left out of the total.

## Parts

| # | Block / Function | Part # | Description | Manufacturer | Qty / board | Qty (2 boards) | Unit price | Total (2 boards) | Link |
|---|---|---|---|---|--:|--:|--:|--:|---|
| 1 | Synthesizer PLL/VCO | **LMX2594RHAT** | 15 GHz Low-Noise PLL/VCO Synthesizer | Texas Instruments | 1 | 2 | 2 330.00 | 4 660.00 | [Mouser](https://cz.mouser.com/ProductDetail/Texas-Instruments/LMX2594RHAT?qs=u4fy%2FsgLU9MDLiK1aIrqCw%3D%3D) |
| 2 | 100 MHz Reference Oscillator | **ASE-100.000MHZ-LC-T** | 100 MHz CMOS XO (3,3V, 25 ppm) | Abracon | 1 | 2 | 70.00 | 140.00 | [Mouser](https://cz.mouser.com/ProductDetail/Abracon/ASE-100.000MHZ-LC-T?qs=92ilVni64gxcL8bUvKq50g%3D%3D) |
| 3 | LO Buffer & TX Driver Amp | **HMC451LP3E** | GaAs pHEMT MMIC PA (5–18 GHz, 18 dB Gain typ.) | Analog Devices | 2 | 4 | 1 158.91 | 4 635.64 | [Mouser](https://cz.mouser.com/ProductDetail/Analog-Devices/HMC451LP3E?qs=3izLlwrMQ7nyGycoC3xT3w%3D%3D) |
| 4 | 10 dB LO Attenuator | **PAT1220-C-10DB-T5** ⚠️ | 10 dB Thin-Film Attenuator (DC–10/16 GHz) | Susumu | 1 | 2 | 6.04 | 12.08 | [Mouser](https://cz.mouser.com/ProductDetail/Susumu/PAT1220-C-10DB-T5?qs=8831%252BWl9143k2v62rM4wYw%3D%3D) |
| 5 | I/Q Mixer / Modulator | **HMC1056LP4BE** | GaAs MMIC Passive I/Q Mixer (8–12 GHz) | Analog Devices | 1 | 2 | 1 013.00 | 2 026.00 | [Mouser](https://cz.mouser.com/ProductDetail/Analog-Devices/HMC1056LP4BE?qs=pceeu5JH%2FH%252BD3P3b%252BgUoTg%3D%3D) |
| 6 | T/R SPDT Switch | **MASW-008322-TR1000** | SPDT Absorptive Switch (DC–20 GHz) | MACOM | 1 | 2 | 727.00 | 1 454.00 | [Mouser](https://cz.mouser.com/ProductDetail/MACOM/MASW-008322-TR1000?qs=zQS7eqYV0KQ768Cr8FTicQ%3D%3D) |
| 7 | RX Low-Noise Amplifier | **MAAL-011130-TR3000** | GaAs LNA (2–18 GHz, 2,5 dB NF) | MACOM | 1 | 2 | 484.00 | 968.00 | [Mouser](https://cz.mouser.com/ProductDetail/MACOM/MAAL-011130-TR3000?qs=byeeYqUIh0Mgo6fB7YXTZg%3D%3D) |
| 8 | 8–12 GHz Bandpass Filters | **Printed Microstrip** | Coupled-line microstrip filters on PCB | Custom Layout | 2 | 4 | 0.00 | 0.00 | Integrated on PCB |
| 9 | IF Low-Pass Filters (FL1, FL2) | **LFCN-1200+** | 1,2 GHz Low-Pass Filter (1206 SMT) | Mini-Circuits | 2 | 4 | 78.00 | 312.00 | [Mouser](https://cz.mouser.com/ProductDetail/Mini-Circuits/LFCN-1200%2B?qs=xZ%2FP%252Ba9zWqavw6WLGhV%2FNg%3D%3D) |
| 10 | RF End-Launch SMA Connectors | **142-0761-821** | SMA End-Launch (DC–26,5 GHz, 0,51 mm gap) | Johnson / Cinch | 5 | 10 | 332.00 | 3 320.00 | [Mouser](https://cz.mouser.com/ProductDetail/Johnson-Cinch-Connectivity-Solutions/142-0761-821?qs=KmQR6Yc%252BszUNTpdqd2n2zQ%3D%3D) |
| 11 | RF Passives & LDOs (Kit) | **Various SMD (0402/0603)** | High-Q RF caps (10pF/100pF), bypass caps, 3,3V/5V LDOs | Murata / TI / Yageo | 1 | 2 | 250.00 | 500.00 | [Mouser](https://cz.mouser.com/) |
| 12 | PCB Fabrication (Batch of 5) | **Rogers RO4350B** | 0,51 mm (20 mil) Core, ENIG finish, 4-layer | JLCPCB / Custom | - | 1 | 2 422.00 | 2 422.00 | 100 EUR Batch Cost |
| | **TOTAL (2 RF boards)** | | | | | | | **20 449.72** | |

## Changes from the xlsx

- **HMC451LP3E:** gain corrected from 19 dB to **18 dB typ.** (per datasheet).
- **ASE-100.000MHZ-LC-T:** part number typo fixed (the xlsx had a decimal comma: `ASE-100,000MHZ-LC-T`).
- **PAT1220-C-10DB-T5:** flagged for verification at 10.4 GHz (see open items).
- The SMA cable row was moved to open items because it is incomplete.
- The digital board sheet is not part of this file (RF board only).
