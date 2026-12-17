# RF board rev1 – Bill of Materials

Revised BOM for the 10.4 GHz RF transceiver board (carrier 10.40 GHz, amateur band 10.0–10.5 GHz, signal bandwidth ~3–4 MHz). Based on *Bakalarka BOM.xlsx* (RF board sheet) plus the design changes listed below. Prices are in CZK for 1 pc from Mouser unless marked as an estimate; totals are for **2 boards**.

## ⚠️ Open items

- **Price estimates:** the HMC441LP3E (~582 CZK) and BFCN-1052+ (~152 CZK) prices are converted from other distributors (Digi-Key / others), not Mouser. Mouser lists the BFCN-1052+ (139-BFCN-1052+) as *Restricted Availability*, so you may need Digi-Key or LCSC. Check prices and stock.
- **Long lead times:** Digi-Key quoted about 10 weeks for the HMC1056, 11 weeks for the HMC441 and 16 weeks for the BFCN-1052+. Order these early.
- **Baseband low-pass filter (×2 per board, I and Q):** not designed yet. Needs a ~3 MHz cutoff (LC or active). Unpriced.
- **LO drive level:** the LMX2594 alone overdrives the HMC441, so the drive must drop by about 6–7 dB. Either lower the LMX2594 output power in software, or fit a small pad at the HMC441 input. `rf_cascade.py` assumes a 7 dB pad. Leaving an unpopulated pad footprint is the cheap insurance. If you fit one, check it is rated above 10.4 GHz (the old PAT1220-C-10DB-T5 is rated to DC–10 GHz).
- **SMA–SMA cable:** no part number, quantity or price yet. The link points to Mini-Circuits [FL086-12SM+](https://cz.mouser.com/en/ProductDetail/Mini-Circuits/FL086-12SM%2b?qs=ulEaXIWI0c86NNb9A0GEDQ%3D%3D). Left out of the total.
- **Still missing from the BOM:** −5 V rail for the MASW-008322 switch, LNA bias parts, antennas, I/Q connectors to the digital board, control and power connectors.

## Parts

| # | Block / Function | Part # | Description | Manufacturer | Qty / board | Qty (2 boards) | Unit price | Total (2 boards) | Link |
|---|---|---|---|---|--:|--:|--:|--:|---|
| 1 | Synthesizer PLL/VCO | **LMX2594RHAT** | 15 GHz Low-Noise PLL/VCO Synthesizer | Texas Instruments | 1 | 2 | 2 330.00 | 4 660.00 | [Mouser](https://cz.mouser.com/ProductDetail/Texas-Instruments/LMX2594RHAT?qs=u4fy%2FsgLU9MDLiK1aIrqCw%3D%3D) |
| 2 | 100 MHz Reference Oscillator | **ASE-100.000MHZ-LC-T** | 100 MHz CMOS XO (3,3V, 25 ppm) | Abracon | 1 | 2 | 70.00 | 140.00 | [Mouser](https://cz.mouser.com/ProductDetail/Abracon/ASE-100.000MHZ-LC-T?qs=92ilVni64gxcL8bUvKq50g%3D%3D) |
| 3 | LO Buffer Amp | **HMC441LP3E** | GaAs pHEMT MMIC amp (6,5–13,5 GHz, 14 dB gain, P1dB 17 dBm, +5 V) | Analog Devices | 1 | 2 | ~582.00 *(est.)* | ~1 164.00 | [Mouser search](https://cz.mouser.com/c/?q=HMC441LP3E) |
| 4 | TX Power Amp | **HMC451LP3E** | GaAs pHEMT MMIC PA (5–18 GHz, 18 dB gain typ.) | Analog Devices | 1 | 2 | 1 158.91 | 2 317.82 | [Mouser](https://cz.mouser.com/ProductDetail/Analog-Devices/HMC451LP3E?qs=3izLlwrMQ7nyGycoC3xT3w%3D%3D) |
| 5 | I/Q Mixer / Modulator | **HMC1056LP4BE** | GaAs MMIC Passive I/Q Mixer (8–12 GHz) | Analog Devices | 1 | 2 | 1 013.00 | 2 026.00 | [Mouser](https://cz.mouser.com/ProductDetail/Analog-Devices/HMC1056LP4BE?qs=pceeu5JH%2FH%252BD3P3b%252BgUoTg%3D%3D) |
| 6 | T/R SPDT Switch | **MASW-008322-TR1000** | SPDT Absorptive Switch (DC–20 GHz) | MACOM | 1 | 2 | 727.00 | 1 454.00 | [Mouser](https://cz.mouser.com/ProductDetail/MACOM/MASW-008322-TR1000?qs=zQS7eqYV0KQ768Cr8FTicQ%3D%3D) |
| 7 | RX Low-Noise Amplifier | **MAAL-011130-TR3000** | GaAs LNA (2–18 GHz, 2,5 dB NF) | MACOM | 1 | 2 | 484.00 | 968.00 | [Mouser](https://cz.mouser.com/ProductDetail/MACOM/MAAL-011130-TR3000?qs=byeeYqUIh0Mgo6fB7YXTZg%3D%3D) |
| 8 | RF Bandpass Filters (TX + RX) | **BFCN-1052+** | LTCC bandpass filter, 9,7–11,95 GHz passband (3,2×1,6 mm) | Mini-Circuits | 2 | 4 | ~152.00 *(est.)* | ~608.00 | [Mouser search](https://cz.mouser.com/c/?q=BFCN-1052%2B) |
| 9 | Baseband Low-Pass Filters (I, Q) | **TBD** | ~3 MHz reconstruction / anti-alias low-pass (LC or active), to be designed | – | 2 | 4 | TBD | – | – |
| 10 | RF End-Launch SMA Connectors | **142-0761-821** | SMA End-Launch (DC–26,5 GHz, 0,51 mm gap) | Johnson / Cinch | 5 | 10 | 332.00 | 3 320.00 | [Mouser](https://cz.mouser.com/ProductDetail/Johnson-Cinch-Connectivity-Solutions/142-0761-821?qs=KmQR6Yc%252BszUNTpdqd2n2zQ%3D%3D) |
| 11 | RF Passives & LDOs (Kit) | **Various SMD (0402/0603)** | High-Q RF caps (10pF/100pF), bypass caps, 3,3V/5V LDOs | Murata / TI / Yageo | 1 | 2 | 250.00 | 500.00 | [Mouser](https://cz.mouser.com/) |
| 12 | PCB Fabrication (Batch of 5) | **Rogers RO4350B** | 0,51 mm (20 mil) Core, ENIG finish, 4-layer | JLCPCB / Custom | - | 1 | 2 422.00 | 2 422.00 | 100 EUR Batch Cost |
| | **TOTAL (2 RF boards)** | | | | | | | **~19 579.82** | |

The total excludes the baseband low-pass filters, the SMA cable and the missing items above, so it will rise.

## Changes

### Design update (2026-12-17)

- **LO buffer:** one of the two HMC451LP3E per board is replaced by the cheaper, lower-gain **HMC441LP3E**. The remaining HMC451 is the TX PA. Check the pinout when swapping: same 3×3 mm QFN-16, but the bias pins differ.
- **10 dB LO attenuator removed** (PAT1220-C-10DB-T5). Its role moves to the LMX2594 output-power setting or an optional pad (see open items).
- **Bandpass filters:** the printed coupled-line microstrip filters are replaced by **BFCN-1052+** LTCC filters (2 per board).
- **IF filters:** the LFCN-1200+ (1,2 GHz cutoff) is removed, since it cannot band-limit a few-MHz signal. Replaced by a to-be-designed ~3 MHz baseband low-pass.
- **Total:** 20 449.72 → ~19 579.82 CZK (before the still-unpriced items).

### From the original xlsx

- **HMC451LP3E:** gain corrected from 19 dB to **18 dB typ.** (per datasheet).
- **ASE-100.000MHZ-LC-T:** part number typo fixed (the xlsx had a decimal comma: `ASE-100,000MHZ-LC-T`).
- The SMA cable row was moved to open items because it is incomplete.
- The digital board sheet is not part of this file (RF board only).
