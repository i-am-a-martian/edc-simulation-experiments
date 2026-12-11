# Run Aestimo for several well widths, then plot.
# usage: python sweep_widths.py
import math, os, re, shutil, subprocess, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
PLOTS = os.path.join(HERE, "plots")
os.makedirs(RUNS, exist_ok=True)
os.makedirs(PLOTS, exist_ok=True)
WIDTHS = [3, 4, 5, 6, 8, 10, 12, 15, 20]   # nm

aestimo = shutil.which("aestimo") or os.path.join(os.path.dirname(sys.executable), "aestimo")
template = open(os.path.join(HERE, "qw.py")).read()


def run(L):
    d = os.path.join(RUNS, f"w{L}")
    os.makedirs(d, exist_ok=True)
    name = f"qw{L}"
    src = re.sub(r"^WELL = .*$", f"WELL = {float(L)}", template, flags=re.M)
    src = src.replace('inputfilename = "qw"', f'inputfilename = "{name}"')
    open(os.path.join(d, name + ".py"), "w").write(src)
    subprocess.run([aestimo, "-i", name + ".py"], cwd=d, env={**os.environ, "MPLBACKEND": "Agg"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    out = os.path.join(d, name + "_output")
    e1 = np.loadtxt(os.path.join(out, "states_e_QWR1_equi_cond.dat"), ndmin=2)[0, 1] / 1e3   # eV
    h1 = np.loadtxt(os.path.join(out, "states_h_QWR1_equi_cond.dat"), ndmin=2)[0, 1] / 1e3
    pot = np.loadtxt(os.path.join(out, "potn_eh_equi_cond.dat"))
    return e1, h1, pot, out


res = {L: run(L) for L in WIDTHS}

# band edges from the 10 nm run: centre of the well and the barrier
pot10 = res[10][2]
Ec_w, Ev_w = pot10[len(pot10) // 2, 1], pot10[len(pot10) // 2, 2]
Ec_b, Ev_b = pot10[0, 1], pot10[0, 2]
V0 = Ec_b - Ec_w            # conduction band offset (eV)

# ---- hand check for the electron level ----
hbar2_2m0 = 0.0380998       # hbar^2 / (2 m0) in eV nm^2
mw, mb = 0.067, 0.067 + 0.083 * 0.3   # GaAs well, Al0.3Ga0.7As barrier


def infinite_well(L, m=mw):
    return hbar2_2m0 / m * (math.pi / L) ** 2


def finite_well(L):
    # ground state: (k/mw) tan(kL/2) = kappa/mb, solved by bisection on E in (0, V0)
    f = lambda E: (math.sqrt(E / hbar2_2m0 * mw) / mw) * math.tan(math.sqrt(E / hbar2_2m0 * mw) * L / 2) \
        - math.sqrt((V0 - E) / hbar2_2m0 * mb) / mb
    lo, hi = 1e-6, min(V0, (math.pi / L) ** 2 * hbar2_2m0 / mw) - 1e-9
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0: hi = mid
        else: lo = mid
    return (lo + hi) / 2


lines = [f"band edges (10 nm run): well gap {Ec_w - Ev_w:.3f} eV, barrier gap {Ec_b - Ev_b:.3f} eV, "
         f"dEc = {V0*1e3:.0f} meV, dEv = {(Ev_w - Ev_b)*1e3:.0f} meV", "",
         f"{'L (nm)':>7} {'E1-Ec Aestimo':>14} {'finite well':>12} {'infinite well':>14} {'E1-HH1 (eV)':>12} {'lambda (nm)':>12}"]
lam = []
for L in WIDTHS:
    e1, h1, _, _ = res[L]
    Eph = e1 - h1
    lam.append(1239.84 / Eph)
    lines.append(f"{L:7d} {1e3*(e1-Ec_w):11.1f} meV {1e3*finite_well(L):8.1f} meV {1e3*infinite_well(L):10.1f} meV "
                 f"{Eph:12.3f} {lam[-1]:12.1f}")
open(os.path.join(PLOTS, "results.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- plot 1: the 10 nm well ----
e1, h1, pot, out = res[10]
z = pot[:, 0] * 1e9
wf_e = np.loadtxt(os.path.join(out, "wavefunctions_e_QWR1_equi_cond.dat"))
wf_h = np.loadtxt(os.path.join(out, "wavefunctions_h_QWR1_equi_cond.dat"))
fig, ax = plt.subplots(figsize=(6, 4.5))
ax.plot(z, pot[:, 1], "k", lw=1.2)
ax.plot(z, pot[:, 2], "k", lw=1.2)
s = 0.08 / np.max(wf_e[:, 1] ** 2)
ax.plot(wf_e[:, 0] * 1e9, e1 + s * wf_e[:, 1] ** 2, color="tab:blue")
ax.hlines(e1, 18, 32, color="tab:blue", ls="--", lw=0.8)
s = 0.08 / np.max(wf_h[:, 1] ** 2)
ax.plot(wf_h[:, 0] * 1e9, h1 - s * wf_h[:, 1] ** 2, color="tab:red")
ax.hlines(h1, 18, 32, color="tab:red", ls="--", lw=0.8)
ax.annotate("", xy=(25, h1 + 0.02), xytext=(25, e1 - 0.02), arrowprops=dict(arrowstyle="->", color="0.4"))
ax.text(26, (e1 + h1) / 2, f"light\n{1239.84/(e1-h1):.0f} nm", fontsize=9, color="0.3")
ax.text(1, Ec_b + 0.03, "AlGaAs", fontsize=9); ax.text(21.5, Ec_b + 0.03, "GaAs", fontsize=9)
ax.text(30.5, Ec_b + 0.03, "AlGaAs", fontsize=9)
ax.set_xlabel("z (nm)"); ax.set_ylabel("energy (eV)")
ax.set_title("10 nm well", fontsize=10, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "well_10nm.png"), dpi=130); plt.close(fig)

# ---- plot 2: wavelength against width ----
Lf = np.linspace(2.8, 21, 200)
lam_inf = [1239.84 / ((Ec_w - Ev_w) + infinite_well(L) + infinite_well(L, 0.34)) for L in Lf]
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.plot(WIDTHS, lam, "o-", label="Aestimo")
ax.plot(Lf, lam_inf, ":", color="0.5", label="particle in a box (too blue)")
ax.axhline(1239.84 / (Ec_w - Ev_w), color="0.7", lw=0.8)
ax.text(16, 1239.84 / (Ec_w - Ev_w) - 9, "bulk GaAs", fontsize=9, color="0.4")
ax.annotate("narrower well,\nshorter wavelength", xy=(3.2, lam[0]), xytext=(9, 700),
            arrowprops=dict(arrowstyle="->", color="0.4"), fontsize=9, color="0.3")
ax.set_xlabel("well width (nm)"); ax.set_ylabel("emission wavelength (nm)")
ax.set_ylim(min(lam_inf) - 10, 1239.84 / (Ec_w - Ev_w) + 15)
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "width_sweep.png"), dpi=130); plt.close(fig)
print("plots in", PLOTS)
