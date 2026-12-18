#!/usr/bin/env python3
"""
Scalar level / noise / leakage budget for the 10.4 GHz I/Q transceiver (rev2 BOM, RF_board_REV1/BOM_rev1.md).

This is a sanity check to run BEFORE AWR. It ignores mismatch, ripple and stability.
Every number in PARAMS is either a datasheet value or a labelled assumption: edit them.

Usage:  python3 rf_cascade.py [--amp-mv 150] [--lmx-dbm -1.5] [--pad-db 0] [--distance 100]

Rev2 (2026-12-18): both amplifiers are Mini-Circuits AVA-183A+, no LO pad; LO level set by LMX2594 OUTA_PWR.
"""
import argparse
import math

SCEN = ("weak", "typ", "strong")   # weak = pessimistic levels/performance, strong = optimistic

# name: (weak, typ, strong)   source in the comment
PARAMS = {
    # --- LO chain ---
    "lo_amp_gain":   (12.2, 13.4, 14.6),   # AVA-183A+ datasheet 13.4 dB typ, +-1.2 dB flatness used as spread
    "lo_amp_nf":     (4.5, 4.5, 4.5),      # AVA-183A+ datasheet, 10 GHz
    "lo_amp_p1db":   (17.0, 19.0, 19.0),   # AVA-183A+ datasheet +19 dBm typ; 17 in the weak case is an ASSUMPTION
    "lo_trace_out":  (0.8, 0.5, 0.3),      # amp -> mixer LO port, ASSUMPTION (trace + any pad footprint)
    # --- mixer (HMC1056, 10-12 GHz column) ---
    "mixer_cl":      (11.0, 8.0, 8.0),     # conversion loss: 8 typ, 11 max as I read the datasheet table
    "lo_rf_iso":     (33.0, 40.0, 40.0),   # LO->RF isolation: 33 min, 40 typ
    # --- TX path ---
    "sw_il":         (1.5, 1.0, 0.7),      # MASW-008322, ~1 dB at 10 GHz per your diagram; spread ASSUMED
    "bpf_il":        (3.5, 2.5, 1.8),      # BFCN-1052+ insertion loss: NOT CONFIRMED, ASSUMPTION
    "pa_gain":       (12.2, 13.4, 14.6),   # AVA-183A+ (same part as the LO amp)
    "pa_nf":         (4.5, 4.5, 4.5),      # AVA-183A+ datasheet, 10 GHz
    "pa_p1db":       (17.0, 17.0, 17.0),   # AVA-183A+ +19 typ; 2 dB below typ used to stay conservative
    "hop_loss":      (1.0, 0.5, 0.3),      # SMA + trace at the board edge, ASSUMPTION (EM sim replaces this)
    # --- RX path ---
    "lna_gain":      (18.0, 21.0, 22.0),   # 21 dB @ 10 GHz per your diagram; spread ASSUMED
    "lna_nf":        (3.0, 2.5, 2.5),      # BOM: 2.5 dB
    "lna_p1db":      (13.0, 13.0, 13.0),   # third-party summary of the datasheet: +13 dBm typ. VERIFY
}

A_TRACE_IN = 0.2        # dB, LMX2594 -> amplifier input trace (ASSUMPTION)
LO_MIN_DBM = 10.0       # HMC1056 specified at +10 dBm LO
LO_ABS_MAX = 17.0       # HMC1056 absolute maximum LO input (at -10 dBm RF)
PSAT_OVER_P1DB = 2.0    # amp output saturates ~2 dB above P1dB: ASSUMPTION, only for the max-power check
LMX_MAX_10G5 = ((3.2, "50 ohm resistor pull-up"), (7.8, "inductor pull-up"))  # LMX2594 Fig. 18, 10.5 GHz, OUTx_PWR=50
LO_BACKOFF_MIN = 6.0    # dB below LO-amp P1dB: your "don't saturate it" rule, tune as you like
MIXER_IN_P1DB = 7.0     # dBm at the IF ports: ASSUMPTION (roughly IP3 17-18 dBm minus 10 dB). VERIFY
R_IF = 50.0             # ohm, equivalent IF termination: ASSUMPTION (diode ports are not really 50 ohm)
C = 299792458.0


def p(name, i):
    return PARAMS[name][i]


def mw_to_dbm(x):
    return 10 * math.log10(x)


def friis(blocks):
    """blocks = [(gain_dB, nf_dB), ...] -> (total NF dB, total gain dB)."""
    f_tot, g_lin = 1.0, 1.0
    for gain, nf in blocks:
        f_tot += (10 ** (nf / 10) - 1) / g_lin
        g_lin *= 10 ** (gain / 10)
    return 10 * math.log10(f_tot), 10 * math.log10(g_lin)


def lo_chain(p_lmx, pad, i):
    amp_in = p_lmx - A_TRACE_IN - pad
    amp_out = min(amp_in + p("lo_amp_gain", i), p("lo_amp_p1db", i) + PSAT_OVER_P1DB)
    mixer_lo = amp_out - p("lo_trace_out", i)
    return amp_in, amp_out, mixer_lo


def row(label, vals, fmt="{:7.1f}"):
    return f"  {label:<34}" + "".join(fmt.format(v) for v in vals)


def header(title):
    print("\n" + "=" * 72 + f"\n{title}\n" + "=" * 72)


def scen_header():
    print(f"  {'':<34}" + "".join(f"{s:>7}" for s in SCEN))


def section_lo(a):
    header(f"1. LO chain: LMX2594 -> {a.pad_db:.1f} dB pad -> AVA-183A+ -> mixer LO port")
    scen_header()
    res = [lo_chain(a.lmx_dbm, a.pad_db, i) for i in range(3)]
    print(row("LMX2594 output (dBm)", [a.lmx_dbm] * 3))
    print(row("LO amp input (dBm)", [r[0] for r in res]))
    print(row("LO amp output (dBm)", [r[1] for r in res]))
    print(row("LO at mixer (dBm)", [r[2] for r in res]))
    back = [p("lo_amp_p1db", i) - res[i][1] for i in range(3)]
    print(row("LO amp margin below P1dB (dB)", back))
    nfloor = [-174 + p("lo_amp_nf", i) + p("lo_amp_gain", i) - res[i][1] for i in range(3)]
    print(row("Amp own noise floor (dBc/Hz)", nfloor))
    ok_lo = res[0][2] >= LO_MIN_DBM
    ok_bo = back[2] >= LO_BACKOFF_MIN
    print(f"\n  LO >= +{LO_MIN_DBM:.0f} dBm in the weak case:      {'OK' if ok_lo else 'FAIL'}")
    print(f"  Margin >= {LO_BACKOFF_MIN:.0f} dB in the strong case: {'OK' if ok_bo else 'FAIL'}")

    # feasible LMX power window for the chosen pad
    def window(cases):
        good = []
        x = -15.0
        while x <= 15.0:
            lo_ok = all(lo_chain(x, a.pad_db, i)[2] >= LO_MIN_DBM for i in cases[0])
            bo_ok = all(p("lo_amp_p1db", i) - lo_chain(x, a.pad_db, i)[1] >= LO_BACKOFF_MIN for i in cases[1])
            if lo_ok and bo_ok:
                good.append(round(x, 1))
            x += 0.1
        return (min(good), max(good)) if good else None

    wt = window(([1], [1]))
    wa = window(([0], [2]))
    print(f"\n  LMX power window, typical parts only:      {wt if wt else 'none'} dBm")
    print(f"  LMX power window, guaranteed over spread:   {wa if wa else 'none (adjust per board)'} dBm")
    print("  (LMX2594 output power is programmable, so a per-board trim covers the spread.)")

    print("\n  LMX2594 at full power (no software trim), LO at the mixer vs HMC1056 abs. max +17 dBm:")
    for pl, why in LMX_MAX_10G5:
        r = [lo_chain(pl, a.pad_db, i) for i in range(3)]
        flag = "OK" if r[2][2] < LO_ABS_MAX else "OVER ABS MAX"
        print(f"    LMX {pl:+.1f} dBm ({why}): typ {r[1][2]:+.1f} / strong {r[2][2]:+.1f} dBm  {flag}")
    trim = LMX_MAX_10G5[0][0] - a.lmx_dbm
    print(f"  Your --lmx-dbm {a.lmx_dbm:+.1f} dBm = {trim:.1f} dB below full power (resistor pull-up): set with OUTA_PWR.")
    print("\n  Sweep of LMX output power (typical amp, your pad):")
    print(f"  {'LMX dBm':>8}{'amp out':>9}{'LO@mixer':>10}{'margin':>8}   weak LO / strong margin")
    for x in range(-2, 11):
        r = [lo_chain(float(x), a.pad_db, i) for i in range(3)]
        m_typ = p("lo_amp_p1db", 1) - r[1][1]
        m_str = p("lo_amp_p1db", 2) - r[2][1]
        flag = "OK" if (r[0][2] >= LO_MIN_DBM and m_str >= LO_BACKOFF_MIN) else ""
        print(f"  {x:8d}{r[1][1]:9.1f}{r[1][2]:10.1f}{m_typ:8.1f}   {r[0][2]:5.1f} / {m_str:4.1f}  {flag}")
    return res


def tx_levels(amp_mv, i, a):
    amp = amp_mv / 1000.0
    p_if = mw_to_dbm(2 * amp * amp / R_IF * 1000.0)          # I + Q rails, constant symbol levels
    nodes = [("IF drive, I+Q total", p_if)]
    lvl = p_if - p("mixer_cl", i)
    nodes.append(("Mixer RF out", lvl))
    lvl -= p("sw_il", i); nodes.append(("After switch", lvl))
    lvl -= p("bpf_il", i); nodes.append(("After BPF", lvl))
    lvl += p("pa_gain", i); nodes.append(("After PA", lvl))
    lvl -= p("hop_loss", i); nodes.append(("Antenna port", lvl))
    return nodes


def section_tx(a, lo_res):
    header(f"2. TX chain at {a.amp_mv:.0f} mV per rail (dBm, average)")
    scen_header()
    all_n = [tx_levels(a.amp_mv, i, a) for i in range(3)]
    for k in range(len(all_n[0])):
        print(row(all_n[0][k][0], [n[k][1] for n in all_n]))
    pa_out = [all_n[i][4][1] + p("hop_loss", i) for i in range(3)]
    pa_margin = [p("pa_p1db", i) - (pa_out[i] + a.papr) for i in range(3)]
    mixer_margin = [MIXER_IN_P1DB - (all_n[i][0][1] + a.papr) for i in range(3)]
    print(row(f"PA margin to P1dB, +{a.papr:.1f} dB PAPR (dB)", pa_margin))
    print(row("Mixer IF margin (assumed P1dB) (dB)", mixer_margin))
    leak_lvl = [lo_res[i][2] - p("lo_rf_iso", i) for i in range(3)]
    leak_dbc = [leak_lvl[i] - all_n[i][1][1] for i in range(3)]
    print(row("LO leakage at mixer RF port (dBm)", leak_lvl))
    print(row("LO leakage vs wanted signal (dBc)", leak_dbc))
    print("  Leakage sits AT the carrier (direct conversion) and the PA amplifies it too.")
    print("  A small DC offset on the I and Q inputs can null it: plan an offset trim.")

    print("\n  Baseband amplitude sweep (typical case):")
    print(f"  {'mV/rail':>8}{'IF dBm':>8}{'RF out':>8}{'ant port':>9}{'PA margin':>10}{'mixer mgn':>10}{'leak dBc':>9}")
    for mv in (50, 75, 100, 150, 200, 250, 300):
        n = tx_levels(mv, 1, a)
        pa = n[4][1] + p("hop_loss", 1)
        print(f"  {mv:8d}{n[0][1]:8.1f}{n[1][1]:8.1f}{n[5][1]:9.1f}"
              f"{p('pa_p1db', 1) - (pa + a.papr):10.1f}"
              f"{MIXER_IN_P1DB - (n[0][1] + a.papr):10.1f}"
              f"{leak_lvl[1] - n[1][1]:9.1f}")
    return all_n


def section_rx(a, tx_nodes):
    header("3. RX chain: antenna -> board edge -> BPF -> LNA -> switch -> mixer")
    scen_header()
    nf_tot, g_tot, lna_in_p1 = [], [], []
    for i in range(3):
        chain = [(-p("hop_loss", i), p("hop_loss", i)),
                 (-p("bpf_il", i), p("bpf_il", i)),
                 (p("lna_gain", i), p("lna_nf", i)),
                 (-p("sw_il", i), p("sw_il", i)),
                 (-p("mixer_cl", i), p("mixer_cl", i))]      # passive mixer: NF = loss
        nf, g = friis(chain)
        nf_tot.append(nf); g_tot.append(g)
        # input-referred LNA P1dB (output P1dB - gain + 1), moved back to the antenna port
        lna_in_p1.append(p("lna_p1db", i) - p("lna_gain", i) + 1 + p("hop_loss", i) + p("bpf_il", i))
    print(row("Cascaded noise figure (dB)", nf_tot))
    print(row("Gain, antenna to mixer IF out (dB)", g_tot))
    print(row("Antenna-port level at LNA P1dB (dBm)", lna_in_p1))

    rs = a.symbol_rate
    noise = [-174 + 10 * math.log10(rs) + nf for nf in nf_tot]
    sens = [n + a.snr_req for n in noise]
    print(row(f"Noise in {rs/1e6:.1f} MHz incl. NF (dBm)", noise))
    print(row(f"Sensitivity, SNR {a.snr_req:.0f} dB (dBm)", sens))

    print(f"\n  Free-space link, TX gain {a.g_tx:+.0f} dBi, RX gain {a.g_rx:+.0f} dBi, {a.f_ghz:.2f} GHz")
    scen_header()
    eirp = [tx_nodes[i][5][1] + a.g_tx for i in range(3)]
    fspl_d = 20 * math.log10(4 * math.pi * a.distance * a.f_ghz * 1e9 / C)
    pr = [eirp[i] + a.g_rx - fspl_d for i in range(3)]
    print(row("EIRP (dBm)", eirp))
    print(row(f"FSPL at {a.distance:.0f} m (dB)", [fspl_d] * 3))
    print(row("Received power (dBm)", pr))
    print(row("SNR (dB)", [pr[i] - noise[i] for i in range(3)]))
    dmax = []
    for i in range(3):
        fspl_max = eirp[i] + a.g_rx - sens[i]
        dmax.append(10 ** (fspl_max / 20) * C / (4 * math.pi * a.f_ghz * 1e9))
    print(row("Max free-space range (m)", dmax, "{:7.0f}"))
    print("  Antennas are set by --gtx/--grx (default 0 dBi): put in yours.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--amp-mv", type=float, default=150.0, help="baseband peak per rail, mV (default 150)")
    ap.add_argument("--lmx-dbm", type=float, default=-1.5, help="LMX2594 output power at the carrier, dBm")
    ap.add_argument("--pad-db", type=float, default=0.0, help="optional pad between LMX2594 and LO amp, dB (rev2: none)")
    ap.add_argument("--papr", type=float, default=3.5, help="peak-to-average of the shaped QPSK signal, dB")
    ap.add_argument("--symbol-rate", type=float, default=3e6, help="symbols per second")
    ap.add_argument("--snr-req", type=float, default=13.0, help="SNR needed by the demodulator, dB")
    ap.add_argument("--f-ghz", type=float, default=10.4)
    ap.add_argument("--distance", type=float, default=100.0, help="m, for the link line")
    ap.add_argument("--gtx", dest="g_tx", type=float, default=0.0, help="TX antenna gain, dBi")
    ap.add_argument("--grx", dest="g_rx", type=float, default=0.0, help="RX antenna gain, dBi")
    a = ap.parse_args()

    lo_res = section_lo(a)
    tx_nodes = section_tx(a, lo_res)
    section_rx(a, tx_nodes)
    print("\nAssumptions to confirm: BPF/switch/LNA spreads, board-edge loss, mixer input P1dB,")
    print("the 50 ohm IF equivalence, LNA P1dB. See the PARAMS block at the top of the file.")


if __name__ == "__main__":
    main()
