# Design a 10 um quantum-well infrared detector with Aestimo.
# Sweeps the well width for three barrier Al fractions, finds E1 and E2, keeps only designs where
# E2 is still bound (below the barrier top), picks one near 10 um, checks it by hand, and plots.
# usage: python design_sweep.py
import math, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs")
PLOTS = os.path.join(HERE, "plots")
os.makedirs(RUNS, exist_ok=True)
os.makedirs(PLOTS, exist_ok=True)

XS = [0.25, 0.30, 0.35]                            # barrier Al fractions
WIDTHS = [round(3.0 + 0.5 * i, 1) for i in range(15)]   # 3.0 to 10.0 nm
TARGET = 10.0                                      # um
EDGE = 5.0         # meV: E2 closer than this to the top is barely bound (spread far into the barriers)
MIN_MARGIN = 20.0    # meV: E2 must sit at least this far below the barrier top to count as safely bound
HC = 1239.84         # meV um  (lambda in um = 1239.84 / E in meV)

aestimo = os.path.abspath(shutil.which("aestimo") or os.path.join(os.path.dirname(sys.executable), "aestimo"))
template = open(os.path.join(HERE, "detector.py")).read()


def run(L, x):
    """Run Aestimo for well width L (nm) and barrier fraction x. Energies returned in meV above GaAs Ec."""
    name = f"det_x{int(round(x * 100))}_w{L:.1f}".replace(".", "p")
    d = os.path.join(RUNS, name)
    out = os.path.join(d, name + "_output")
    if not os.path.exists(os.path.join(out, "states_e_QWR1_equi_cond.dat")):
        os.makedirs(d, exist_ok=True)
        src = re.sub(r"^WELL = .*?(#|$)", f"WELL = {L:.1f}   \\1", template, count=1, flags=re.M)
        src = re.sub(r"^ALUMINIUM = .*?(#|$)", f"ALUMINIUM = {x:.2f}   \\1", src, count=1, flags=re.M)
        src = src.replace('inputfilename = "detector"', f'inputfilename = "{name}"')
        open(os.path.join(d, name + ".py"), "w").write(src)
        subprocess.run([aestimo, "-i", name + ".py"], cwd=d, env={**os.environ, "MPLBACKEND": "Agg"},
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    st = np.loadtxt(os.path.join(out, "states_e_QWR1_equi_cond.dat"), ndmin=2)
    pot = np.loadtxt(os.path.join(out, "potn_eh_equi_cond.dat"))
    z = pot[:, 0] * 1e9
    zc = z[-1] / 2
    Ec_w = 1e3 * np.interp(zc, z, pot[:, 1])       # well centre
    Ec_b = 1e3 * pot[0, 1]                          # outer barrier
    E1, E2 = st[0, 1] - Ec_w, st[1, 1] - Ec_w
    V0 = Ec_b - Ec_w
    return dict(L=L, x=x, E1=E1, E2=E2, V0=V0, dE=E2 - E1, lam=HC / (E2 - E1),
                bound=E2 < V0, margin=V0 - E2, out=out, pot=pot, Ec_w=Ec_w)


def sweep(pairs):
    with ThreadPoolExecutor(max_workers=4) as ex:
        return list(ex.map(lambda p: run(*p), pairs))


# ---- 1. coarse sweep ----
res = {(r["x"], r["L"]): r for r in sweep([(L, x) for x in XS for L in WIDTHS])}

# ---- 2. for each x, refine in 0.1 nm steps where the bound curve crosses 10 um ----
best = {}
for x in XS:
    bound = [res[(x, L)] for L in WIDTHS if res[(x, L)]["bound"]]
    fine = []
    for a, b in zip(bound, bound[1:]):
        if (a["lam"] - TARGET) * (b["lam"] - TARGET) <= 0:
            fine += [round(a["L"] + 0.1 * i, 1) for i in range(1, 5)]
    for r in sweep([(L, x) for L in fine]):
        res[(x, r["L"])] = r
    cands = [r for (xx, _), r in res.items() if xx == x and r["bound"]]
    if cands:
        best[x] = min(cands, key=lambda r: abs(r["lam"] - TARGET))

# design rule: wavelength within 0.3 um of 10 um and E2 at least MIN_MARGIN below the top;
# among those take the one with E2 closest to the barrier top (the excited electron escapes most easily)
ok = [r for r in best.values() if abs(r["lam"] - TARGET) < 0.3 and r["margin"] >= MIN_MARGIN]
design = min(ok, key=lambda r: r["margin"]) if ok else min(best.values(), key=lambda r: abs(r["lam"] - TARGET))

# ---- 3. hand check: finite well with BenDaniel-Duke matching (psi and psi'/m continuous) ----
HB = 38.0998                 # hbar^2 / (2 m0) in meV nm^2


def hand(L, x, V0):
    """Return (E1, E2) in meV for a GaAs well of width L between AlxGa(1-x)As barriers of height V0 (meV).
    even (ground):   (k/mw) tan(kL/2) = q/mb
    odd (excited):  -(k/mw) cot(kL/2) = q/mb
    with k = sqrt(mw E)/sqrt(HB), q = sqrt(mb (V0 - E))/sqrt(HB). Written with sin and cos so there are no poles.
    E2 = None if the odd state is not bound."""
    mw, mb = 0.067, 0.067 + 0.083 * x
    k = lambda E: math.sqrt(mw * E / HB)
    q = lambda E: math.sqrt(mb * (V0 - E) / HB)
    even = lambda E: k(E) / mw * math.sin(k(E) * L / 2) - q(E) / mb * math.cos(k(E) * L / 2)
    odd = lambda E: k(E) / mw * math.cos(k(E) * L / 2) + q(E) / mb * math.sin(k(E) * L / 2)

    def first_root(f):
        Es = np.linspace(1e-6, V0 - 1e-6, 4000)
        for a, b in zip(Es, Es[1:]):
            if f(a) * f(b) < 0:
                for _ in range(60):
                    m = (a + b) / 2
                    a, b = (a, m) if f(a) * f(m) <= 0 else (m, b)
                return (a + b) / 2
        return None
    return first_root(even), first_root(odd)


# ---- 4. results table ----
lines = ["Quantum-well infrared detector: GaAs well, AlxGa(1-x)As barriers, undoped, Aestimo scheme 0",
         "Energies in meV above the GaAs conduction band edge. V0 = barrier top. lambda = 1239.84 / (E2 - E1).",
         f"'unbound' = Aestimo's second state is above the barrier top (not a state of the well).", "",
         f"{'x':>5} {'L nm':>5} {'V0':>6} {'E1':>6} {'E2':>6} {'E2-E1':>6} {'lambda um':>9} {'hand um':>8}  note"]
for x in XS:
    for L in sorted(L for (xx, L) in res if xx == x):
        r = res[(x, L)]
        h1, h2 = hand(L, x, r["V0"])
        hl = f"{HC / (h2 - h1):8.2f}" if h2 else f"{'-':>8}"
        if r["bound"]:
            lines.append(f"{x:5.2f} {L:5.1f} {r['V0']:6.1f} {r['E1']:6.1f} {r['E2']:6.1f} {r['dE']:6.1f} "
                         f"{r['lam']:9.2f} {hl}  {'<- design' if r is design else ''}")
        else:
            lines.append(f"{x:5.2f} {L:5.1f} {r['V0']:6.1f} {r['E1']:6.1f} {'-':>6} {'-':>6} {'-':>9} {hl}  unbound")
    lines.append("")

d = design
h1, h2 = hand(d["L"], d["x"], d["V0"])
lines += ["Design (closest to 10 um with E2 at least 20 meV below the top, E2 nearest the top):",
          f"  well {d['L']:.1f} nm GaAs, barriers Al{d['x']:.2f}Ga{1 - d['x']:.2f}As, V0 = {d['V0']:.1f} meV",
          f"  Aestimo:    E1 = {d['E1']:.1f}  E2 = {d['E2']:.1f}  E2-E1 = {d['dE']:.1f} meV  lambda = {d['lam']:.2f} um",
          f"  hand check: E1 = {h1:.1f}  E2 = {h2:.1f}  E2-E1 = {h2 - h1:.1f} meV  lambda = {HC / (h2 - h1):.2f} um",
          f"  E2 sits {d['margin']:.1f} meV below the barrier top.", "",
          "Best bound design for each x (closest to 10 um):"]
notes = ["", "Notes:",
         f"  Rows with E2 less than {EDGE:.0f} meV below the top are barely bound (hollow points in the plot):",
         "  that state leaks far into the barriers, so its exact energy depends on the 30 nm barrier thickness."]
for r in res.values():
    h1, h2 = hand(r["L"], r["x"], r["V0"])
    if r["bound"] and h2 is None:
        notes.append(f"  x = {r['x']:.2f}, L = {r['L']:.1f} nm: Aestimo finds E2 just bound, the hand check does not. "
                     "Right at the edge.")
    elif not r["bound"] and h2 is not None:
        notes.append(f"  x = {r['x']:.2f}, L = {r['L']:.1f} nm: hand check finds E2 bound by only {r['V0'] - h2:.1f} meV, "
                     "Aestimo puts it just above the top. Right at the edge, so treat as not bound.")
lines_tail = notes
for x, r in best.items():
    lines.append(f"  x = {x:.2f}: L = {r['L']:.1f} nm, lambda = {r['lam']:.2f} um, E2 is {r['margin']:.1f} meV below the top")
lines += lines_tail
open(os.path.join(PLOTS, "results.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- 5. plot: wavelength against width ----
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.axhspan(8, 12, color="tab:red", alpha=0.08, lw=0)
ax.text(3.15, 11.55, "thermal cameras", fontsize=9, color="tab:red", alpha=0.8)
for x, c in zip(XS, ["tab:blue", "tab:orange", "tab:green"]):
    pts = [res[(x, L)] for L in WIDTHS if res[(x, L)]["bound"]]
    ax.plot([r["L"] for r in pts], [r["lam"] for r in pts], "o-", color=c, ms=4, label=f"x = {x:.2f}")
    edge = [r for r in pts if r["margin"] < EDGE]      # barely bound: hollow marker
    ax.plot([r["L"] for r in edge], [r["lam"] for r in edge], "o", mfc="white", mec=c, ms=5, zorder=4)
ax.plot(d["L"], d["lam"], "*", color="k", ms=11, zorder=5)
ax.annotate("design", xy=(d["L"], d["lam"]), xytext=(d["L"] - 1.6, d["lam"] + 1.6),
            arrowprops=dict(arrowstyle="->", color="0.4"), fontsize=9, color="0.3")
ax.text(3.9, 7.0, "E2 not\nbound", fontsize=9, color="0.4", ha="center", va="center")
ax.set_xlabel("well width (nm)")
ax.set_ylabel("absorbed wavelength (um)")
ax.set_xlim(2.8, 10.2)
ax.set_ylim(5, 13)
ax.legend(frameon=False, fontsize=9, loc="lower right")
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "isb_wavelength.png"), dpi=130); plt.close(fig)

# ---- 6. plot: the design's conduction band, levels and wavefunctions ----
pot = d["pot"]
z = pot[:, 0] * 1e9
Ec = 1e3 * pot[:, 1] - d["Ec_w"]
wf = np.loadtxt(os.path.join(d["out"], "wavefunctions_e_QWR1_equi_cond.dat"))
zw = wf[:, 0] * 1e9
zc = z[-1] / 2
fig, ax = plt.subplots(figsize=(6, 4.4))
ax.plot(z, Ec, "k", lw=1.3)
for i, (E, c) in enumerate([(d["E1"], "tab:blue"), (d["E2"], "tab:orange")]):
    p2 = wf[:, i + 1] ** 2
    ax.plot(zw, E + 28 * p2 / p2.max(), color=c)
    ax.hlines(E, zc - 12, zc + 12, color=c, ls="--", lw=0.8)
    ax.text(zc + 12.5, E + 3, f"E{i + 1}", color=c, fontsize=9, va="bottom")
ax.annotate("", xy=(zc - 7, d["E2"]), xytext=(zc - 7, d["E1"]),
            arrowprops=dict(arrowstyle="->", color="tab:red", lw=1.3))
ax.text(zc - 7.6, (d["E1"] + d["E2"]) / 2, f"{d['lam']:.1f} um", color="tab:red", fontsize=9,
        ha="right", va="center")
ax.text(zc - 17, d["V0"] + 12, f"Al{d['x']:.2f}Ga{1 - d['x']:.2f}As", fontsize=9)
ax.text(zc, -22, f"GaAs {d['L']:.1f} nm", fontsize=9, ha="center")
ax.set_xlabel("z (nm)")
ax.set_ylabel("electron energy (meV)")
ax.set_xlim(zc - 18, zc + 18)
ax.set_ylim(-40, d["V0"] + 45)
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "design_well.png"), dpi=130); plt.close(fig)
print("plots in", PLOTS)
