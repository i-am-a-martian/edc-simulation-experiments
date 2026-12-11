# Run Aestimo for 1, 2, 3, 5, 10 coupled wells, check against Kronig-Penney, then plot.
# usage: python sweep_wells.py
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
NS = [1, 2, 3, 5, 10]
A, B = 5.0, 2.0             # well and inner barrier (nm)

aestimo = shutil.which("aestimo") or os.path.join(os.path.dirname(sys.executable), "aestimo")
template = open(os.path.join(HERE, "sl.py")).read()


def run(N, extra=0):
    tag = f"n{N}" + (f"_plus{extra}" if extra else "")
    d = os.path.join(RUNS, tag)
    os.makedirs(d, exist_ok=True)
    name = "sl" + tag.replace("n", "", 1)
    src = re.sub(r"^NWELLS = .*$", f"NWELLS = {N}", template, flags=re.M)
    src = re.sub(r"^subnumber_e = .*$", f"subnumber_e = NWELLS + {extra}", src, flags=re.M)
    src = src.replace('inputfilename = "sl"', f'inputfilename = "{name}"')
    open(os.path.join(d, name + ".py"), "w").write(src)
    subprocess.run([aestimo, "-i", name + ".py"], cwd=d, env={**os.environ, "MPLBACKEND": "Agg"},
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    out = os.path.join(d, name + "_output")
    st = np.loadtxt(os.path.join(out, "states_e_QWR1_equi_cond.dat"), ndmin=2)
    pot = np.loadtxt(os.path.join(out, "potn_eh_equi_cond.dat"))
    Ec_w, Ec_b = pot[:, 1].min(), pot[:, 1].max()
    levels = st[:, 1] - 1e3 * Ec_w            # meV above GaAs Ec
    return levels, pot, out, Ec_w, Ec_b


res = {N: run(N) for N in NS}
Ec_w, Ec_b = res[10][3], res[10][4]
V0 = Ec_b - Ec_w                              # conduction band offset (eV)
extra = run(10, extra=2)[0]                   # two more states for 10 wells: should sit in the next band

# ---- hand checks ----
C = 0.0380998               # hbar^2 / (2 m0) in eV nm^2
mw, mb = 0.067, 0.067 + 0.083 * 0.3


def kp_rhs(E, b=B):
    # Kronig-Penney with BenDaniel-Duke matching (psi and psi'/m continuous), 0 < E < V0:
    # cos(q d) = cos(ka) cosh(Kb) + (r - 1/r)/2 sin(ka) sinh(Kb),  r = (K/mb)/(k/mw),  d = a + b
    # thick barrier: cosh ~ sinh, so RHS = 0 gives tan(ka/2) = r, the single-well even level
    k = np.sqrt(mw * E / C)
    K = np.sqrt(mb * (V0 - E) / C)
    r = (K / mb) / (k / mw)
    return np.cos(k * A) * np.cosh(K * b) + 0.5 * (r - 1 / r) * np.sin(k * A) * np.sinh(K * b)


def band_edges(b=B):
    E = np.linspace(1e-5, V0 - 1e-5, 400001)
    allowed = np.abs(kp_rhs(E, b)) <= 1
    i = np.where(np.diff(allowed.astype(int)) != 0)[0]
    return E[i] * 1e3, E[i + 1] * 1e3          # bracketing points (meV)


def single_well():
    # even ground state: (k/mw) tan(ka/2) = K/mb, bisection
    f = lambda E: (math.sqrt(mw * E / C) / mw) * math.tan(math.sqrt(mw * E / C) * A / 2) \
        - math.sqrt(mb * (V0 - E) / C) / mb
    lo, hi = 1e-6, min(V0, C / mw * (math.pi / A) ** 2) - 1e-9
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0: hi = mid
        else: lo = mid
    return 1e3 * (lo + hi) / 2


def fd_levels(N, dz=0.01, out=20.0):
    # own finite-difference solve of the same structure (BenDaniel-Duke form), as a second check
    L = 2 * out + N * A + (N - 1) * B
    z = np.arange(0, L + dz / 2, dz)
    well = lambda x: any(out + j * (A + B) <= x < out + j * (A + B) + A for j in range(N))
    V = np.array([0.0 if well(x) else V0 for x in z])
    mh = np.array([mw if well(x) else mb for x in 0.5 * (z[1:] + z[:-1])])
    H = np.diag(C / dz**2 * (1 / mh[:-1] + 1 / mh[1:]) + V[1:-1]) \
        - np.diag(C / dz**2 / mh[1:-1], 1) - np.diag(C / dz**2 / mh[1:-1], -1)
    return 1e3 * np.linalg.eigvalsh(H)[:N]


lo, hi = band_edges()
E_bot, E_top, E2_bot = lo[0], hi[1], lo[2]    # edges of band 1 and bottom of band 2
W = E_top - E_bot
E1 = single_well()
thick = [(b, band_edges(b)) for b in (4.0, 8.0, 15.0)]

lines = [f"GaAs well {A:.0f} nm, Al0.3Ga0.7As barrier {B:.0f} nm, dEc = {V0*1e3:.1f} meV (from potential file)",
         "energies in meV above the GaAs conduction band edge", "",
         f"{'N':>3}  {'band width':>10}  levels (Aestimo)"]
for N in NS:
    lv = res[N][0]
    lines.append(f"{N:3d}  {lv[-1]-lv[0]:10.1f}  " + " ".join(f"{e:6.1f}" for e in lv))
lines += ["", "own finite-difference check (same structure, 0.01 nm grid)"]
for N in NS:
    fd = fd_levels(N)
    lines.append(f"{N:3d}  {fd[-1]-fd[0]:10.1f}  " + " ".join(f"{e:6.1f}" for e in fd))
lines += ["",
          "Kronig-Penney, infinite superlattice (a = 5 nm, b = 2 nm, BenDaniel-Duke)",
          f"  first band:   {E_bot:.1f} to {E_top:.1f} meV, width {W:.1f} meV",
          f"  second band starts at {E2_bot:.1f} meV (barrier top {V0*1e3:.1f} meV)",
          f"  single 5 nm well (exact): {E1:.1f} meV"]
for b, (l, h) in thick:
    lines.append(f"  barrier {b:4.0f} nm: band {l[0]:.2f} to {h[1]:.2f} meV")
lines.append("  (thicker barriers squeeze the band onto the single-well level, as they should)")

lv10 = res[10][0]
inside = np.all((lv10 >= E_bot - 3) & (lv10 <= E_top + 3))
below = np.all(np.concatenate([res[N][0] for N in NS]) < E2_bot)
lines += ["",
          f"10 wells inside the KP band (3 meV allowance): {'yes' if inside else 'NO'}",
          f"10-well spread {lv10[-1]-lv10[0]:.1f} meV against KP width {W:.1f} meV "
          f"({100*(lv10[-1]-lv10[0])/W:.0f} percent)",
          f"tight-binding estimate for N wells: spread = W cos(pi/(N+1)), for N = 10: {W*math.cos(math.pi/11):.1f} meV",
          f"all levels found lie below the second band ({E2_bot:.1f} meV): {'yes' if below else 'NO'}",
          f"10 wells, states 11 and 12 (run with subnumber_e = 12): {extra[10]:.1f}, {extra[11]:.1f} meV "
          f"(second band region)"]
open(os.path.join(PLOTS, "results.txt"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

# ---- plot 1: levels against number of wells ----
fig, ax = plt.subplots(figsize=(5.5, 4.2))
ax.axhspan(E_bot, E_top, color="0.88", lw=0)
ax.text(10.9, E_top - 6, "band", fontsize=9, color="0.4")
ax.axhline(res[1][0][0], color="0.5", ls=":", lw=0.8)
ax.text(10.9, res[1][0][0] + 1, "1 well", fontsize=9, color="0.4")
for N in NS:
    ax.hlines(res[N][0], N - 0.3, N + 0.3, color="tab:blue", lw=1.5)
ax.set_xticks(NS)
ax.set_xlim(0.3, 12.2)
ax.set_ylim(E_bot - 12, E_top + 12)
ax.set_xlabel("number of wells")
ax.set_ylabel("energy above GaAs Ec (meV)")
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "levels_vs_wells.png"), dpi=130); plt.close(fig)

# ---- plot 2: the 10-well structure ----
lv, pot, out = res[10][0], res[10][1], res[10][2]
z = pot[:, 0] * 1e9
Ec = 1e3 * (pot[:, 1] - Ec_w)
z0, z1 = 20.0, 20.0 + 10 * A + 9 * B
wf = np.loadtxt(os.path.join(out, "wavefunctions_e_QWR1_equi_cond.dat"))
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.plot(z, Ec, "k", lw=1.2)
ax.hlines(lv, z0, z1, color="tab:blue", lw=0.7)
for i, c, s, word in ((0, "tab:green", -1, "lowest"), (9, "tab:red", 1, "highest")):
    psi = wf[:, i + 1]
    ax.plot(wf[:, 0] * 1e9, lv[i] + s * 18 * psi / np.abs(psi).max(), color=c, lw=0.8, alpha=0.6)
    ax.text(3, lv[i] + s * 6 - 2, word, fontsize=8, color=c)
ax.annotate("10 levels", xy=(z1 + 1, (lv[0] + lv[-1]) / 2), xytext=(z1 + 5, 150),
            arrowprops=dict(arrowstyle="->", color="0.4"), fontsize=9, color="0.3")
ax.set_xlabel("z (nm)"); ax.set_ylabel("energy (meV)")
ax.set_ylim(-20, V0 * 1e3 + 40)
ax.set_title("10 wells", fontsize=10, loc="left")
fig.tight_layout(); fig.savefig(os.path.join(PLOTS, "superlattice_10.png"), dpi=130); plt.close(fig)
print("plots in", PLOTS)
