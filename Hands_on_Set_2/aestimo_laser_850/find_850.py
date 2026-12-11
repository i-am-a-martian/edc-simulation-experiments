# Find the GaAs well width that makes E1 -> HH1 light at 850 nm.
# 1) run Aestimo for widths 8 to 13 nm, 2) interpolate to 850.0 nm,
# 3) run Aestimo again at that width, 4) check it by hand with the finite-well formula.
# usage: python find_850.py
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
TARGET = 850.0                                   # nm
WIDTHS = np.arange(8.0, 13.01, 0.5)              # nm
HC = 1239.84                                     # eV nm

aestimo = shutil.which("aestimo") or os.path.join(os.path.dirname(sys.executable), "aestimo")
template = open(os.path.join(HERE, "laser.py")).read()


def run(L, tag):
    d = os.path.join(RUNS, tag)
    os.makedirs(d, exist_ok=True)
    name = "laser_" + tag
    src = re.sub(r"^WELL = [0-9.]+", f"WELL = {L:.2f}", template, flags=re.M)
    src = src.replace('inputfilename = "laser"', f'inputfilename = "{name}"')
    open(os.path.join(d, name + ".py"), "w").write(src)
    subprocess.run([aestimo, "-i", name + ".py"], cwd=d, env={**os.environ, "MPLBACKEND": "Agg"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    out = os.path.join(d, name + "_output")
    se = np.loadtxt(os.path.join(out, "states_e_QWR1_equi_cond.dat"), ndmin=2)
    sh = np.loadtxt(os.path.join(out, "states_h_QWR1_equi_cond.dat"), ndmin=2)
    pot = np.loadtxt(os.path.join(out, "potn_eh_equi_cond.dat"))
    return dict(e1=se[0, 1] / 1e3, h1=sh[0, 1] / 1e3, m_h1=sh[0, 3], pot=pot)   # energies in eV


# ---- 1) sweep ----
res = [run(L, f"w{L:.1f}") for L in WIDTHS]
lam = np.array([HC / (r["e1"] - r["h1"]) for r in res])

# band edges from the first run: barrier at the left end, well at the centre
pot = res[0]["pot"]
Ec_b, Ev_b = pot[0, 1], pot[0, 2]
Ec_w, Ev_w = pot[len(pot) // 2, 1], pot[len(pot) // 2, 2]
Eg = Ec_w - Ev_w
dEc, dEv = Ec_b - Ec_w, Ev_w - Ev_b

# ---- 2) interpolate (wavelength rises with width) ----
L_exact = float(np.interp(TARGET, lam, WIDTHS))
L_design = round(L_exact, 1)                     # Aestimo grid is 0.1 nm

# ---- 3) confirm with a fresh Aestimo run ----
d = run(L_design, "design")
lam_aes = HC / (d["e1"] - d["h1"])

# ---- 4) hand check: BenDaniel-Duke finite well, ground state ----
hbar2_2m0 = 0.0380998                            # hbar^2 / (2 m0) in eV nm^2
x = 0.3
m_e_w, m_e_b = 0.067, 0.7 * 0.067 + x * 0.15     # 0.067, 0.0919
# heavy hole along z from the Luttinger parameters Aestimo uses: m_hh = 1 / (g1 - 2 g2)
g1_b, g2_b = 0.7 * 6.8 + x * 3.45, 0.7 * 1.9 + x * 0.68
m_h_w, m_h_b = 1 / (6.8 - 2 * 1.9), 1 / (g1_b - 2 * g2_b)   # 0.333, 0.367


def finite_well(L, V0, mw, mb):
    # even ground state: (k/mw) tan(kL/2) = kappa/mb, bisection on E in (0, V0)
    def f(E):
        k = math.sqrt(E * mw / hbar2_2m0)
        q = math.sqrt((V0 - E) * mb / hbar2_2m0)
        return (k / mw) * math.tan(k * L / 2) - q / mb
    lo, hi = 1e-9, min(V0, hbar2_2m0 / mw * (math.pi / L) ** 2) - 1e-9
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def hand(L):
    E1 = finite_well(L, dEc, m_e_w, m_e_b)
    HH1 = finite_well(L, dEv, m_h_w, m_h_b)
    return E1, HH1, HC / (Eg + E1 + HH1)


E1_d, HH1_d, lam_hand = hand(L_design)
lam_hand_sweep = np.array([hand(L)[2] for L in WIDTHS])

lines = [
    f"well gap Eg = {Eg:.3f} eV, dEc = {dEc*1e3:.0f} meV, dEv = {dEv*1e3:.0f} meV",
    f"hand check masses: electron {m_e_w:.3f} (well) {m_e_b:.4f} (barrier); "
    f"heavy hole {m_h_w:.3f} (well) {m_h_b:.3f} (barrier)",
    f"Aestimo first hole state mass: {d['m_h1']:.3f}, so HH1 is the heavy hole",
    "",
    f"{'L (nm)':>7} {'Aestimo (nm)':>13} {'hand (nm)':>10}",
]
for L, a, h in zip(WIDTHS, lam, lam_hand_sweep):
    lines.append(f"{L:7.1f} {a:13.1f} {h:10.1f}")
lines += [
    "",
    f"interpolated width for {TARGET:.1f} nm: {L_exact:.2f} nm, design width {L_design:.1f} nm",
    f"design run (Aestimo): E1 = {1e3*(d['e1']-Ec_w):.1f} meV, HH1 = {1e3*(Ev_w-d['h1']):.1f} meV, "
    f"E1-HH1 = {d['e1']-d['h1']:.4f} eV, lambda = {lam_aes:.1f} nm",
    f"design (hand):    E1 = {1e3*E1_d:.1f} meV, HH1 = {1e3*HH1_d:.1f} meV, "
    f"E1-HH1 = {Eg+E1_d+HH1_d:.4f} eV, lambda = {lam_hand:.1f} nm",
    "",
    "not included: exciton binding (about 8 meV) and heating in a working laser, which move",
    "the real line about 5 nm to the red; real designs trim the width or Al fraction to correct for that.",
]
open(os.path.join(PLOTS, "results.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- plot 1: wavelength against width ----
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.plot(WIDTHS, lam, "o-", ms=4, label="Aestimo")
ax.plot(WIDTHS, lam_hand_sweep, "--", color="0.5", lw=1, label="hand check")
ax.axhline(TARGET, color="tab:red", lw=0.8)
ax.text(WIDTHS[0], TARGET + 0.6, "850 nm", fontsize=9, color="tab:red")
ax.annotate(f"{L_design:.1f} nm", xy=(L_design, lam_aes), xytext=(L_design + 0.6, lam_aes - 4),
            arrowprops=dict(arrowstyle="->", color="0.3"), fontsize=9)
ax.set_xlabel("well width (nm)")
ax.set_ylabel("wavelength (nm)")
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "target_850.png"), dpi=130)
plt.close(fig)

# ---- plot 2: the design well ----
pz = d["pot"]
z = pz[:, 0] * 1e9
z0, z1 = 20.0, 20.0 + L_design                  # well edges (nm)
e1, h1 = d["e1"], d["h1"]
fig, ax = plt.subplots(figsize=(6, 4.5))
ax.plot(z, pz[:, 1], "k", lw=1.2)
ax.plot(z, pz[:, 2], "k", lw=1.2)
ax.hlines(e1, z0, z1, color="tab:blue", lw=1.5)
ax.hlines(h1, z0, z1, color="tab:red", lw=1.5)
ax.text(z1 + 0.6, e1 - 0.012, "E1", color="tab:blue", fontsize=9)
ax.text(z1 + 0.6, h1 - 0.012, "HH1", color="tab:red", fontsize=9)
zm = (z0 + z1) / 2
ax.annotate("", xy=(zm, h1 + 0.01), xytext=(zm, e1 - 0.01), arrowprops=dict(arrowstyle="->", color="0.4"))
ax.text(zm + 0.6, (e1 + h1) / 2, f"{lam_aes:.0f} nm", fontsize=9, color="0.3")
ax.text(2, Ec_b + 0.03, "AlGaAs", fontsize=9)
ax.text(zm - 2.3, Ec_b + 0.03, "GaAs", fontsize=9)
ax.text(z1 + 9, Ec_b + 0.03, "AlGaAs", fontsize=9)
ax.set_ylim(Ev_b - 0.1, Ec_b + 0.12)
ax.set_xlabel("z (nm)")
ax.set_ylabel("energy (eV)")
ax.set_title(f"{L_design:.1f} nm well", fontsize=10, loc="left")
fig.tight_layout()
fig.savefig(os.path.join(PLOTS, "design_well.png"), dpi=130)
plt.close(fig)
print("plots in", PLOTS)
