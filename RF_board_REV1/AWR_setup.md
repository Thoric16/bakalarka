# AWR setup: level budget for the rev2 RF board

A first simulation of the 10.4 GHz transceiver in VSS, the system simulator inside the AWR Design Environment. It shows the power, gain and noise figure after every block. It leaves out mismatch between parts, modulation and the baseband filter (see [Later](#later)).

Open the preview in VS Code with `Ctrl+Shift+V`.

**How sure are the values?**

| Mark | Meaning |
|---|---|
| ✅ | read from the manufacturer's datasheet |
| 📈 | read off a datasheet graph or between two table rows, so approximate |
| ❓ | assumption, not confirmed anywhere |

## 1. Values that differ from `rf_cascade.py`

The datasheets give better numbers than the ones the script and the block diagram use now:

| Parameter | Script now | Datasheet | Source |
|---|--:|--:|---|
| LNA noise figure | 2.5 dB | **1.4 dB** typ, 1.8 max | MAAL-011130, 10 GHz |
| LNA output P1dB | +13 dBm | **+14 dBm** typ | MAAL-011130, 10 GHz |
| BPF insertion loss | 2.5 dB | **1.6 dB** typ, 3.0 max | BFCN-1052+, 9.7–11.95 GHz |
| AVA-183A+ gain | 13.4 dB | **13.6 dB** at 10.5 GHz, 12.0 min at 10 GHz | AVA-183A+ data |

This guide uses the datasheet values, so its results are a bit better than what the script prints today. Section 5 lists both.

The BOM also calls the MASW-008322 switch *absorptive*, but its datasheet says **reflective**. The port that is switched off reflects the signal instead of absorbing it. This doesn't change the budget, but keep it in mind for the layout.

## 2. Create the project

1. Create a new project and add a **System Diagram** (not a circuit schematic). Make one each for `LO`, `RX` and `TX`.
2. Set the units to GHz, dB and dBm.
3. Find each block by name in the Elements browser (or with *Add Element*).

| Block | Use it for |
|---|---|
| `TONE` | signal source |
| `AMP_B` | amplifiers, and the mixer in this first version |
| `RFATTEN` | everything that only loses power: filter, switch, connector, trace |
| `TP` | test point, one at the start and one at the end of the chain |

> I couldn't open the AWR manual while writing this. The block names come from AWR examples and slides, but parameter names may differ slightly in your version. Select a block and press `F1` for its help page.

**Why is the mixer an amplifier here?** In a direct-conversion radio the signal ends up around 0 Hz, and a simple budget simulation can handle that badly. For a level budget only the mixer's loss, noise and compression matter, so an `AMP_B` with **negative gain** is enough. Everything then stays at 10.4 GHz.

## 3. Block values

Connect the blocks in the order shown. "OP1dB" and "OIP3" mean **at the output** of the block. If your `AMP_B` asks for input values, use input P1dB = OP1dB − gain + 1 and IIP3 = OIP3 − gain.

For `RFATTEN`, enter the loss as a positive number. Its noise figure equals its loss. Check that the block adds thermal noise.

### LO chain

Source: `TONE`, 10.4 GHz, **−1.5 dBm** (the LMX2594, lowered with OUTA_PWR)

| # | Part | Block | Gain (dB) | NF (dB) | OP1dB (dBm) | OIP3 (dBm) |
|--:|---|---|--:|--:|--:|--:|
| 1 | Trace | `RFATTEN` | −0.2 ❓ | = loss | – | – |
| 2 | AVA-183A+ | `AMP_B` | +13.6 📈 | 4.6 📈 | +19 📈 | +26.9 📈 |
| 3 | Trace to the mixer LO port | `RFATTEN` | −0.5 ❓ | = loss | – | – |

### RX chain

Source: `TONE`, 10.4 GHz, **−90 dBm** (about what arrives over 100 m with 0 dBi antennas)

| # | Part | Block | Gain (dB) | NF (dB) | OP1dB (dBm) | OIP3 (dBm) |
|--:|---|---|--:|--:|--:|--:|
| 1 | SMA + trace | `RFATTEN` | −0.5 ❓ | = loss | – | – |
| 2 | BFCN-1052+ filter | `RFATTEN` | −1.6 ✅ | = loss | – | – |
| 3 | MAAL-011130 LNA | `AMP_B` | +21 ✅ | 1.4 ✅ | +14 ✅ | +24 ✅ |
| 4 | MASW-008322 switch | `RFATTEN` | −1.0 ✅ | = loss | – | – |
| 5 | HMC1056 mixer | `AMP_B` | −8 ✅ | 8 ❓ | −0.5 📈 | +9 ✅ |

### TX chain

Source: `TONE`, 10.4 GHz, **−0.5 dBm** (150 mV peak on I and on Q, into 50 Ω ❓)

| # | Part | Block | Gain (dB) | NF (dB) | OP1dB (dBm) | OIP3 (dBm) |
|--:|---|---|--:|--:|--:|--:|
| 1 | HMC1056 mixer | `AMP_B` | −8 ❓ | 8 ❓ | −0.5 ❓ | +9 ❓ |
| 2 | MASW-008322 switch | `RFATTEN` | −1.0 ✅ | = loss | – | – |
| 3 | BFCN-1052+ filter | `RFATTEN` | −1.6 ✅ | = loss | – | – |
| 4 | AVA-183A+ | `AMP_B` | +13.6 📈 | 4.6 📈 | +19 📈 | +26.9 📈 |
| 5 | SMA + trace | `RFATTEN` | −0.5 ❓ | = loss | – | – |

**Mixer notes**

- The datasheet gives input values: IIP3 = +17 dBm in the table, and input P1dB ≈ +8.5 dBm at 10.4 GHz from the graph. The tables above convert them to the output.
- It gives no noise figure. For a passive mixer, NF ≈ conversion loss is the usual assumption.
- It was measured as a *down*converter, so all the TX mixer values are assumptions.

## 4. Measurements

Add a rectangular graph for each row, with measurements from the RF budget group under *System*. Run them from the first to the last test point.

| What to plot | Measurement |
|---|---|
| Cascaded gain | `C_GA` (available gain) or `C_GP` (power gain) |
| Cascaded noise figure | `C_NF` |
| Power after each block | node power, `SPWR_node` or similar |

With every block matched to 50 Ω, `C_GA` and `C_GP` should be equal.

## 5. What you should get

Calculated by hand from the values above, with the Friis formula for noise. AWR should agree within about **0.2 dB**.

**RX, −90 dBm in**

| After | Power (dBm) | Total gain (dB) | Total NF (dB) |
|---|--:|--:|--:|
| SMA + trace | −90.5 | −0.5 | 0.5 |
| Filter | −92.1 | −2.1 | 2.1 |
| LNA | −71.1 | +18.9 | 3.5 |
| Switch | −72.1 | +17.9 | 3.5 |
| Mixer | **−80.1** | **+9.9** | **3.7** |

**TX, −0.5 dBm in**

| After | Power (dBm) | Total gain (dB) |
|---|--:|--:|
| Mixer | −8.5 | −8.0 |
| Switch | −9.5 | −9.0 |
| Filter | −11.1 | −10.6 |
| AVA-183A+ | +2.5 | +3.0 |
| SMA + trace | **+2.0** | **+2.5** |

**LO, −1.5 dBm in**

| After | Power (dBm) |
|---|--:|
| Trace | −1.7 |
| AVA-183A+ | +11.9 |
| Mixer LO port | **+11.4** (the mixer is specified at +10, absolute maximum +17) |

**Summary**

| Result | Script now | This guide, typical | This guide, worst case |
|---|--:|--:|--:|
| RX noise figure | 5.6 dB | **3.7 dB** | 5.8 dB |
| Sensitivity (3 Msym/s, 13 dB SNR) | −90.6 dBm | **−92.6 dBm** | −90.4 dBm |
| TX power at the connector | +0.9 dBm | **+2.0 dBm** | −4.0 dBm |
| LO at the mixer | +11.2 dBm | **+11.4 dBm** | +9.8 dBm |

Worst case uses the datasheet limits together: filter loss 3.0 dB, mixer loss 11 dB, LNA gain 19 dB and NF 1.8 dB, AVA-183A+ gain 12.0 dB. The LO then falls just under +10 dBm, so you would raise OUTA_PWR a little on that board.

AWR doesn't plot sensitivity directly. Calculate it from the noise figure:

```text
sensitivity = −174 + 10·log10(3 000 000) + NF + 13
            = −174 + 64.8 + 3.7 + 13 = −92.5 dBm   (−92.6 before rounding)
```

## 6. If the numbers don't match

| You see | Check |
|---|---|
| Gain is off by a whole block | sign of a loss: `RFATTEN` wants +1.6, `AMP_B` for the mixer wants −8 |
| NF is about 2 dB too low in RX | `RFATTEN` isn't adding thermal noise |
| Power drops after an amplifier | P1dB entered as input instead of output |
| Power is about 30 dB off | source set in dBW instead of dBm |

## 7. Experiments for your text

Change one thing at a time, write down the result and explain why it happened.

1. **Swap the filter and the LNA in RX.** What happens to the noise figure, and what do you lose by doing it?
2. **Set the mixer loss to 11 dB.** Why does the RX noise figure hardly move?
3. **Raise the RX input from −90 to 0 dBm in steps.** Which block compresses first?
4. **Raise the LO source from −1.5 to +3 dBm.** How close do you get to the mixer's +17 dBm limit?

## Later

1. **S-parameters.** Replace the blocks with the manufacturers' `.s2p` files (`LIN_S` for passive parts) to see ripple and mismatch. The files aren't in the repo yet.
2. **Real I/Q mixer and QPSK.** This needs the ~3 MHz baseband filter, which isn't designed yet. If you try `MIXER_B` with an IF such as 100 MHz, the noise figure can come out up to about 3 dB higher, because the noise at the image frequency is added too.

## Sources

- `Datasheets/MAAL-011130_LNA.pdf`, `MASW-008322_switch.pdf`, `hmc1056 _IQ_modulator.pdf`
- Mini-Circuits: [AVA-183A+ datasheet](https://www.minicircuits.com/pdfs/AVA-183A+.pdf), [AVA-183A+ measured data](https://www.minicircuits.com/pages/s-params/AVA-183A+_VIEW.pdf), [BFCN-1052+ datasheet](https://www.minicircuits.com/pdfs/BFCN-1052+.pdf)
- AWR block and measurement names: [RFI_Chain example](https://kb.awr.com/display/examples/RFI_Chain), [AWR webinar slides](https://www.microwavejournal.com/ext/resources/Webinars/2014/Slides_AWR_19mar14.pdf), [Cadence forum](https://community.cadence.com/cadence_technology_forums/f/rf-design/51963/awr-vss---discrepancy-between-time-domain-simulator-budget-analysis-in-amp_b-output-power). `C_GP` is from memory.
