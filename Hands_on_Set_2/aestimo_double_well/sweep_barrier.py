# Run Aestimo for several middle-barrier widths, check the splitting by hand, then plot.
# usage: python sweep_barrier.py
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
BARRIERS = [1, 2, 3, 4, 6, 8, 10]   # nm
FIT = [3, 4, 6, 8, 10]              # barriers used for the ln(dE) fit
WELL = 5.0                          # nm, each well

aestimo = shutil.which("aestimo") or os.path.join(os.path.dirname(sys.executable), "aestimo")
template = open(os.path.join(HERE, "dw.py")).read()

# single 5 nm well with the same outer barriers, for the reference level
single_material = """material = [[20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b'],
            [5.0, 'GaAs', 0.0, 0.0, 0.0, 'n', 'w'],
            [20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b']]"""


def aestimo_run(folder, name, src):
    d = os.path.join(RUNS, folder)
    os.makedirs(d, exist_ok=True)
    src = src.replace('inputfilename = "dw"', f'inputfilename = "{name}"')
    open(os.path.join(d, name + ".py"), "w").write(src)
    subprocess.run([aestimo, "-i", name + ".py"], cwd=d, env={**os.environ, "MPLBACKEND": "Agg"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    out = os.path.join(d, name + "_output")
    E = np.loadtxt(os.path.join(out, "states_e_QWR1_equi_cond.dat"), ndmin=2)[:, 1] / 1e3   # eV
    pot = np.loadtxt(os.path.join(out, "potn_eh_equi_cond.dat"))
    wf = np.loadtxt(os.path.join(out, "wavefunctions_e_QWR1_equi_cond.dat"))
    return E, pot, wf


res = {}
for b in BARRIERS:
    src = re.sub(r"^BARRIER = [0-9.]+", f"BARRIER = {float(b)}", template, flags=re.M)
    res[b] = aestimo_run(f"b{b}", f"dw{b}", src)
src = re.sub(r"material = \[\[.*?\]\]\n", single_material + "\n", template, flags=re.S)
E_s, pot_s, _ = aestimo_run("single", "single", src)

# band edges: GaAs Ec is the lowest value, AlGaAs Ec the value at the left end
pot = res[2][1]
Ec_w, Ec_b = pot[:, 1].min(), pot[0, 1]
V0 = Ec_b - Ec_w                       # conduction band offset (eV)
E1s = E_s[0] - Ec_w                    # isolated 5 nm well level (eV above GaAs Ec)

# ---- hand check ----
hbar2_2m0 = 0.0380998                  # hbar^2 / (2 m0) in eV nm^2
mw, mb = 0.067, 0.067 + 0.083 * 0.3    # GaAs well, Al0.3Ga0.7As barrier


def exact_levels(b, w=WELL):
    # Symmetric double well solved from the matching conditions (psi and psi'/m continuous).
    # Even state: cosh in the middle barrier, odd state: sinh. Returns lowest even, lowest odd (eV).
    a = b / 2

    def f(E, odd):
        k = math.sqrt(mw * E / hbar2_2m0)
        q = math.sqrt(mb * (V0 - E) / hbar2_2m0)
        c, s = (math.sinh(q * a), math.cosh(q * a)) if odd else (math.cosh(q * a), math.sinh(q * a))
        A, B = c, (mw * q / (mb * k)) * s
        psi = A * math.cos(k * w) + B * math.sin(k * w)
        dpsi_m = (k / mw) * (-A * math.sin(k * w) + B * math.cos(k * w))
        return dpsi_m + (q / mb) * psi        # zero when the outer tail decays as exp(-q z)

    out = []
    for odd in (False, True):
        Es = np.linspace(1e-5, V0 - 1e-5, 4000)
        vals = [f(E, odd) for E in Es]
        i = next(i for i in range(len(Es) - 1) if vals[i] * vals[i + 1] < 0)
        lo, hi = Es[i], Es[i + 1]
        for _ in range(100):
            mid = (lo + hi) / 2
            if f(lo, odd) * f(mid, odd) <= 0: hi = mid
            else: lo = mid
        out.append((lo + hi) / 2)
    return out


# isolated well from the same equations: with a 40 nm middle barrier the two wells no longer feel each other
E1s_exact = exact_levels(40.0)[0]
kappa = math.sqrt(mb * (V0 - E1s) / hbar2_2m0)      # 1/nm
E1 = {b: res[b][0][0] - Ec_w for b in BARRIERS}
E2 = {b: res[b][0][1] - Ec_w for b in BARRIERS}
dE = {b: E2[b] - E1[b] for b in BARRIERS}
slope, icpt = np.polyfit(FIT, [math.log(dE[b]) for b in FIT], 1)
# local slope between neighbouring points, to see how it approaches -kappa
local = [(BARRIERS[i], BARRIERS[i + 1],
          -math.log(dE[BARRIERS[i + 1]] / dE[BARRIERS[i]]) / (BARRIERS[i + 1] - BARRIERS[i]))
         for i in range(len(BARRIERS) - 1)]

lines = [f"GaAs Ec = {Ec_w:.4f} eV, AlGaAs Ec = {Ec_b:.4f} eV, V0 = {V0*1e3:.1f} meV",
         f"isolated 5 nm well: E1 = {E1s*1e3:.1f} meV above GaAs Ec (Aestimo), {E1s_exact*1e3:.1f} meV (exact)",
         "energies below in meV above GaAs Ec; 'exact' = matching equations solved by hand",
         "",
         f"{'b (nm)':>6} {'E1':>7} {'E2':>7} {'dE':>7} {'(E1+E2)/2':>10} {'dE exact':>9}"]
for b in BARRIERS:
    x1, x2 = exact_levels(b)
    lines.append(f"{b:6d} {E1[b]*1e3:7.2f} {E2[b]*1e3:7.2f} {dE[b]*1e3:7.3f} "
                 f"{(E1[b]+E2[b])/2*1e3:10.2f} {(x2-x1)*1e3:9.3f}")
lines += ["",
          "tunnelling check: dE ~ exp(-kappa b)",
          f"kappa = sqrt(m_b (V0 - E1_single) / 0.0380998) = {kappa:.3f} per nm",
          f"fit of ln(dE) vs b over {FIT[0]} to {FIT[-1]} nm: slope = {slope:.3f} per nm",
          f"slope / (-kappa) = {-slope/kappa:.3f}",
          "local slope between neighbours (per nm): "
          + ", ".join(f"{p}-{q}: {-s:.3f}" for p, q, s in local)]
open(os.path.join(PLOTS, "results.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- plot 1: the 2 nm double well ----
E, pot, wf = res[2]
z = pot[:, 0] * 1e9
zw = wf[:, 0] * 1e9
fig, ax = plt.subplots(figsize=(6, 4.5))
ax.plot(z, (pot[:, 1] - Ec_w) * 1e3, "k", lw=1.2)
left, right = 20.0, 20.0 + 2 * WELL + 2.0
for i, (col, name) in enumerate([("tab:blue", "E1"), ("tab:red", "E2")]):
    Ei = (E[i] - Ec_w) * 1e3
    psi = wf[:, i + 1]
    if psi[np.argmax(np.abs(psi))] < 0 and i == 0: psi = -psi       # symmetric one drawn positive
    if i == 1 and psi[np.argmin(np.abs(zw - (left + WELL / 2)))] < 0: psi = -psi   # left lobe up
    ax.plot(zw, Ei + 10 * psi / np.max(np.abs(psi)), color=col)
    ax.hlines(Ei, left - 3, right + 3, color=col, ls="--", lw=0.8)
    ax.text(right + 6, Ei + 3, name, color=col, fontsize=10)
ax.text(2, V0 * 1e3 + 6, "AlGaAs", fontsize=9)
ax.text(left + 0.6, V0 * 1e3 + 6, "GaAs", fontsize=9)
ax.text(right - WELL + 0.6, V0 * 1e3 + 6, "GaAs", fontsize=9)
ax.annotate("", xy=(left + WELL, 140), xytext=(left + WELL + 2, 140),
            arrowprops=dict(arrowstyle="<->", color="0.4", shrinkA=0, shrinkB=0))
ax.text(left + WELL + 2.6, 136, "2 nm", fontsize=9, color="0.3")
ax.set_xlim(5, 47)
ax.set_ylim(-15, V0 * 1e3 + 30)
ax.set_xlabel("z (nm)"); ax.set_ylabel("energy above GaAs Ec (meV)")
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "double_well_2nm.png"), dpi=130); plt.close(fig)

# ---- plot 2: splitting against barrier width ----
bb = np.array(BARRIERS, float)
dd = np.array([dE[b] for b in BARRIERS]) * 1e3
bf = np.linspace(0.8, 10.5, 100)
ref = dE[4] * 1e3 * np.exp(-kappa * (bf - 4))
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.semilogy(bb, dd, "o", label="Aestimo")
ax.semilogy(bf, ref, "--", color="0.5", label="exp(-kappa b)")
ax.set_xlabel("middle barrier (nm)"); ax.set_ylabel("splitting E2 - E1 (meV)")
ax.legend(frameon=False, fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "splitting_vs_barrier.png"), dpi=130); plt.close(fig)
print("plots in", PLOTS)
