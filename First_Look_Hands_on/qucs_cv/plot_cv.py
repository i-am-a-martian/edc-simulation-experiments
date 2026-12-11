# Junction capacitance of a reverse-biased pn diode: C against VR, and 1/C^2 against VR.
# Reads the Qucs-S result junction_cv.dat.ngspice (written next to junction_cv.sch when you press F2).
# If that file is not there yet, it uses the copy made from the command line in runs/gui_dataset/.
# From the straight line 1/C^2 = 2(Vbi + VR)/(q eps N A^2) it reads back Vbi and the doping N.
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLOTS = os.path.join(HERE, "plots")
os.makedirs(PLOTS, exist_ok=True)

# values set in the schematic
F = 1e6          # AC frequency (Hz)
VAC = 0.01       # AC amplitude (V)
CJO = 3.04e-12   # zero-bias capacitance in the diode model (F)
VJ = 0.775       # built-in voltage in the diode model (V)

# the junction these values come from
Q = 1.602e-19            # C
EPS = 11.1 * 8.854e-14   # F/cm
AREA = 1e-4              # cm^2
NA, ND = 1e17, 1e16      # cm^-3
N_EXPECTED = NA * ND / (NA + ND)


def read_qucs(path, name):
    """Return the values of one variable in a Qucs-S dataset as complex numbers."""
    txt = open(path).read()
    start = txt.index("<" + name + " ")
    body = txt[txt.index(">", start) + 1: txt.index("</", start)]
    out = []
    for v in body.split():
        if "j" in v:   # written as a+jb or a-jb
            k = v.index("j")
            out.append(complex(float(v[:k - 1]), float(v[k - 1] + v[k + 1:])))
        else:
            out.append(complex(float(v), 0.0))
    return np.array(out)


path = os.path.join(HERE, "junction_cv.dat.ngspice")
if not os.path.exists(path):
    path = os.path.join(HERE, "runs", "gui_dataset", "junction_cv.dat.ngspice")
vr = read_qucs(path, "indep ac1.v1").real
i_ac = read_qucs(path, "dep ac.i(pr1)")

# capacitor current is I = j 2 pi f C V, so C = Im(I) / (2 pi f V)
c = i_ac.imag / (2 * np.pi * F * VAC)
c_pf = c * 1e12

# straight-line fit of 1/C^2 (in 1/F^2) against VR
y = 1 / c**2
slope, icept = np.polyfit(vr, y, 1)
vbi = icept / slope                         # line crosses zero at VR = -Vbi
n_back = 2 / (Q * EPS * AREA**2 * slope)    # cm^-3

# plot 1: C against VR
fig, ax = plt.subplots(figsize=(5.5, 4))
ax.plot(vr, c_pf, "o-", ms=3)
ax.set_xlabel("reverse voltage VR (V)")
ax.set_ylabel("C (pF)")
ax.set_xlim(0, 5)
ax.grid(alpha=.3)
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "cv.png"), dpi=130)

# plot 2: 1/C^2 against VR, with the fitted line taken back to the axis
scale = 1e-24   # 1/F^2 to 1/pF^2
fig, ax = plt.subplots(figsize=(5.5, 4))
ax.plot(vr, y * scale, "o", ms=3, label="simulated")
vline = np.linspace(-1.2, 5, 50)
ax.plot(vline, (slope * vline + icept) * scale, "-", lw=1, label="straight-line fit")
ax.axhline(0, color="k", lw=.8)
ax.axvline(0, color="k", lw=.8)
ax.annotate("-Vbi", xy=(-vbi, 0), xytext=(-vbi - 0.35, 0.12),
            arrowprops=dict(arrowstyle="->"))
ax.set_xlabel("reverse voltage VR (V)")
ax.set_ylabel("1/C$^2$ (1/pF$^2$)")
ax.set_xlim(-1.2, 5)
ax.set_ylim(-0.05, None)
ax.legend(frameon=False)
ax.grid(alpha=.3)
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "inv_c2.png"), dpi=130)

# check against the textbook formula at every point
c_formula = CJO / np.sqrt(1 + vr / VJ)
worst = np.max(np.abs(c / c_formula - 1))

lines = [
    "Junction capacitance from the Qucs-S / ngspice run",
    f"data file: {os.path.relpath(path, HERE)}",
    f"AC test signal: {VAC * 1e3:.0f} mV at {F / 1e6:.0f} MHz, VR from {vr[0]:.0f} V to {vr[-1]:.0f} V in {len(vr)} steps",
    "",
    "Straight-line fit of 1/C^2 against VR:",
    f"  slope     = {slope:.4e} 1/(F^2 V)",
    f"  intercept = {icept:.4e} 1/F^2 (at VR = 0)",
    "",
    f"Vbi read back = intercept / slope = {vbi:.4f} V   (diode model VJ = {VJ} V, junction Vbi = 0.7749 V)",
    f"N read back   = 2 / (q eps A^2 slope) = {n_back:.3e} cm^-3   (expected NA ND/(NA+ND) = {N_EXPECTED:.3e} cm^-3)",
    f"  difference {abs(n_back / N_EXPECTED - 1) * 100:.2f} %, which comes from rounding CJO to 3.04 pF and VJ to 0.775 V in the model.",
    "  N is close to ND = 1e16 cm^-3: the C-V line measures the lightly doped side, where the depletion region mostly lies.",
    "",
    f"C at VR = 0 V = {c_pf[0]:.4f} pF   (CJO in the model = {CJO * 1e12:.2f} pF)",
    f"C at VR = 5 V = {c_pf[-1]:.4f} pF",
    f"largest difference from C = CJO / sqrt(1 + VR/VJ) over all points: {worst * 100:.2e} %",
    "",
    f"constants used: q = {Q} C, eps = 11.1 x 8.854e-14 F/cm, A = {AREA} cm^2",
]
with open(os.path.join(PLOTS, "results.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
