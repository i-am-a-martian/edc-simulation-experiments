# Abrupt vs linearly graded pn junction, seen through the junction capacitance.
# Reads C against reverse voltage for the two Qucs-S schematics and makes two plots:
#   plots/c_vs_v.png   C (pF) against reverse voltage
#   plots/loglog.png   log C against log(VJ + VR): straight lines with slope -M
# and writes plots/results.txt with the fitted slopes and C at 10 V.
#
# Data source, in this order:
#   1. runs/<name>/spice4qucs.custom1.plot  (ngspice -b on the netlist made by qucs-s -n)
#   2. <name>.dat.ngspice next to the .sch   (written when you press F2 in Qucs-S)
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.ticker
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLOTS = os.path.join(HERE, "plots")
os.makedirs(PLOTS, exist_ok=True)

CJO = 3.04   # pF, zero-bias junction capacitance (same diode as the DEVSIM junction)
VJ = 0.775   # V, junction potential
CASES = [("graded_M050", 0.5, "abrupt"), ("graded_M033", 0.33, "graded")]


def read_raw(path):
    """ngspice binary raw file: header, then for each point one float64 per variable."""
    data = open(path, "rb").read()
    cut = data.index(b"Binary:\n") + len(b"Binary:\n")
    lines = data[:cut].decode().splitlines()
    npts = int([l for l in lines if l.startswith("No. Points:")][0].split(":")[1])
    k = lines.index("Variables:")
    names = [l.split()[1] for l in lines[k + 1:] if l.startswith("\t")]
    vals = np.frombuffer(data[cut:cut + 8 * npts * len(names)], dtype="<f8")
    vals = vals.reshape(npts, len(names))
    return {n: vals[:, i] for i, n in enumerate(names)}


def read_qucs(path):
    """Qucs-S dataset: <dep name ...> blocks of numbers."""
    txt = open(path).read()
    out = {}
    for name in ("cj", "vr"):
        start = txt.index("<dep " + name + " ")
        body = txt[txt.index(">", start) + 1: txt.index("</dep>", start)]
        out[name] = np.array([float(v) for v in body.split()])
    return out


def load(name):
    raw = os.path.join(HERE, "runs", name, "spice4qucs.custom1.plot")
    if os.path.exists(raw):
        d, src = read_raw(raw), "ngspice -b"
    else:
        d, src = read_qucs(os.path.join(HERE, name + ".dat.ngspice")), "Qucs-S dataset"
    return d["vr"], d["cj"], src


results = []
fig1, ax1 = plt.subplots(figsize=(6, 4.2))
fig2, ax2 = plt.subplots(figsize=(6, 4.2))
for name, m, label in CASES:
    vr, c, src = load(name)
    x = VJ + vr
    slope, icpt = np.polyfit(np.log10(x), np.log10(c), 1)
    c10 = np.interp(10.0, vr, c)
    hand = CJO / (1 + 10.0 / VJ) ** m
    results.append((label, m, slope, c10, hand, src))

    ax1.plot(vr, c, label=label)
    line, = ax2.loglog(x, c, label=label)
    note = "slope -1/2" if m == 0.5 else "slope -1/3"
    xm = 4.0
    shift = 1.06 if m < 0.5 else 0.86   # graded note above its line, abrupt note below
    ax2.text(xm, 10 ** (icpt + slope * np.log10(xm)) * shift, note, color=line.get_color(),
             ha="left" if m < 0.5 else "right")

ax1.set_xlabel("reverse voltage VR (V)")
ax1.set_ylabel("C (pF)")
ax1.legend()
ax1.grid(alpha=.3)
fig1.tight_layout()
fig1.savefig(os.path.join(PLOTS, "c_vs_v.png"), dpi=130)

ax2.set_xticks([1, 2, 5, 10])
ax2.set_yticks([1, 1.5, 2, 3])
ax2.xaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
ax2.yaxis.set_major_formatter(matplotlib.ticker.ScalarFormatter())
ax2.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax2.set_xlabel("VJ + VR (V)")
ax2.set_ylabel("C (pF)")
ax2.legend()
ax2.grid(alpha=.3, which="both")
fig2.tight_layout()
fig2.savefig(os.path.join(PLOTS, "loglog.png"), dpi=130)

with open(os.path.join(PLOTS, "results.txt"), "w") as f:
    f.write("Junction capacitance from a 1 MHz, 10 mV AC run at each reverse bias, 0 to 10 V\n")
    f.write("C = Im(I_ac) / (2 pi f V_ac).  Diode: CJO = 3.04 pF, VJ = 0.775 V, IS = 1e-14 A\n\n")
    f.write("Fitted slope of log C against log(VJ + VR):\n")
    for label, m, slope, c10, hand, src in results:
        f.write(f"  {label:7s} M = {m:<4}  fitted slope {slope:.4f}   expected {-m:.2f}\n")
    f.write("\nC at 10 V reverse (simulated vs hand check CJO / (1 + 10/VJ)^M):\n")
    for label, m, slope, c10, hand, src in results:
        f.write(f"  {label:7s} {c10:.4f} pF   hand check {hand:.4f} pF\n")
    f.write(f"\nData read from: {results[0][5]}\n")
    f.write("\nIn a linearly graded junction the charge on each side grows as W^2, so the voltage "
            "across it grows as W^3, which makes W go as (Vbi + VR)^(1/3) and C = eps A / W "
            "go as (Vbi + VR)^(-1/3).\n")
print(open(os.path.join(PLOTS, "results.txt")).read())
