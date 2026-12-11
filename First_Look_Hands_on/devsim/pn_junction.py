# pn junction from scratch with DEVSIM
# A 1D silicon pn junction: p side on the left, n side on the right, junction in the middle.
# DEVSIM solves Poisson's equation and the electron and hole continuity equations on a grid.
# Change NA or ND below, run again, and compare the plots.
#
# Run:  python pn_junction.py
# Output: plots in ./plots and the numbers in ./plots/results.txt
#
# Built on the official DEVSIM 1D diode example (examples/diode/diode_1d.py, Apache-2.0).

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import devsim
from devsim.python_packages.model_create import CreateNodeModel, CreateSolution
from devsim.python_packages.simple_physics import (
    GetContactBiasName,
    SetSiliconParameters,
    CreateSiliconPotentialOnly,
    CreateSiliconPotentialOnlyContact,
    CreateSiliconDriftDiffusion,
    CreateSiliconDriftDiffusionAtContact,
)

# ---------------- what you can change ----------------
NA = 1e17          # acceptors on the p side, per cm^3
ND = 1e16          # donors on the n side, per cm^3
V_FORWARD = 0.6    # forward bias used for the profile plots, in volts
LENGTH = 10e-4     # total device length, in cm (10 um)
# -----------------------------------------------------

# constants used inside DEVSIM's simple silicon model (simple_physics.py)
Q = 1.6e-19
K = 1.3806503e-23
T = 300.0
NI = 1.0e10
EPS = 11.1 * 8.85e-14   # F/cm
VT = K * T / Q

HERE = os.path.dirname(os.path.abspath(__file__))
PLOTS = os.path.join(HERE, "plots")
os.makedirs(PLOTS, exist_ok=True)


def build(name, na, nd):
    """Make the mesh, the device and the physics for one diode."""
    mesh, dev, reg = "mesh_" + name, "dev_" + name, "silicon"
    xj = LENGTH / 2
    devsim.create_1d_mesh(mesh=mesh)
    devsim.add_1d_mesh_line(mesh=mesh, pos=0, ps=1e-6, tag="anode")
    devsim.add_1d_mesh_line(mesh=mesh, pos=xj, ps=1e-8, tag="mid")
    devsim.add_1d_mesh_line(mesh=mesh, pos=LENGTH, ps=1e-6, tag="cathode")
    devsim.add_1d_contact(mesh=mesh, name="anode", tag="anode", material="metal")
    devsim.add_1d_contact(mesh=mesh, name="cathode", tag="cathode", material="metal")
    devsim.add_1d_region(mesh=mesh, material="Si", region=reg, tag1="anode", tag2="cathode")
    devsim.finalize_mesh(mesh=mesh)
    devsim.create_device(mesh=mesh, device=dev)

    SetSiliconParameters(dev, reg, T)
    devsim.set_parameter(device=dev, region=reg, name="taun", value=1e-8)
    devsim.set_parameter(device=dev, region=reg, name="taup", value=1e-8)
    CreateNodeModel(dev, reg, "Acceptors", f"{na}*step({xj}-x)")
    CreateNodeModel(dev, reg, "Donors", f"{nd}*step(x-{xj})")
    CreateNodeModel(dev, reg, "NetDoping", "Donors-Acceptors")

    # step 1: potential only (a good first guess)
    CreateSolution(dev, reg, "Potential")
    CreateSiliconPotentialOnly(dev, reg)
    for c in ("anode", "cathode"):
        devsim.set_parameter(device=dev, name=GetContactBiasName(c), value=0.0)
        CreateSiliconPotentialOnlyContact(dev, reg, c)
    devsim.solve(type="dc", absolute_error=1.0, relative_error=1e-10, maximum_iterations=40)

    # step 2: full drift-diffusion at equilibrium
    CreateSolution(dev, reg, "Electrons")
    CreateSolution(dev, reg, "Holes")
    devsim.set_node_values(device=dev, region=reg, name="Electrons", init_from="IntrinsicElectrons")
    devsim.set_node_values(device=dev, region=reg, name="Holes", init_from="IntrinsicHoles")
    CreateSiliconDriftDiffusion(dev, reg)
    for c in ("anode", "cathode"):
        CreateSiliconDriftDiffusionAtContact(dev, reg, c)
    solve()
    return dev, reg


def solve():
    devsim.solve(type="dc", absolute_error=1e10, relative_error=1e-10, maximum_iterations=40)


def set_bias(dev, v):
    devsim.set_parameter(device=dev, name=GetContactBiasName("anode"), value=v)
    solve()


def profile(dev, reg):
    """Read the solution along x."""
    get = lambda n: np.array(devsim.get_node_model_values(device=dev, region=reg, name=n))
    x = get("x")
    devsim.edge_average_model(device=dev, region=reg, node_model="x", edge_model="xmid")
    xmid = np.array(devsim.get_edge_model_values(device=dev, region=reg, name="xmid"))
    field = np.array(devsim.get_edge_model_values(device=dev, region=reg, name="ElectricField"))
    return dict(x=x, psi=get("Potential"), n=get("Electrons"), p=get("Holes"),
                xmid=xmid, E=field)


def depletion_width(pr, na, nd):
    """Depletion edges from the uncovered charge on each side (same idea as the textbook box)."""
    x, n, p = pr["x"], pr["n"], pr["p"]
    xj = LENGTH / 2
    left, right = x < xj, x > xj
    xp = np.trapezoid(np.clip(na - p[left], 0, None), x[left]) / na
    xn = np.trapezoid(np.clip(nd - n[right], 0, None), x[right]) / nd
    return xp, xn


def contact_current(dev):
    je = devsim.get_contact_current(device=dev, contact="anode", equation="ElectronContinuityEquation")
    jh = devsim.get_contact_current(device=dev, contact="anode", equation="HoleContinuityEquation")
    return abs(je + jh)   # A/cm^2 (1D device, so current per unit area)


def hand(na, nd, v=0.0):
    vbi = VT * math.log(na * nd / NI**2)
    w = math.sqrt(2 * EPS * (vbi - v) / Q * (1 / na + 1 / nd))
    xn = w * na / (na + nd)
    emax = Q * nd * xn / EPS
    return vbi, w, xn, emax


# ---------------- run 1: the main diode ----------------
dev, reg = build("main", NA, ND)
eq = profile(dev, reg)
vbi_sim = eq["psi"][-1] - eq["psi"][0]
xp_s, xn_s = depletion_width(eq, NA, ND)
emax_sim = np.max(np.abs(eq["E"]))

volts, amps = [], []
v = 0.0
fwd = None
while v <= 0.80001:
    set_bias(dev, v)
    volts.append(v)
    amps.append(contact_current(dev))
    if abs(v - V_FORWARD) < 1e-6:
        fwd = profile(dev, reg)
    v = round(v + 0.05, 2)

# ---------------- run 2: same diode with ND doubled ----------------
# DEVSIM solves all loaded devices together, so remove the first one before building the second
devsim.delete_device(device=dev)
devsim.delete_mesh(mesh="mesh_main")
dev2, reg2 = build("double", NA, 2 * ND)
eq2 = profile(dev2, reg2)
xp2, xn2 = depletion_width(eq2, NA, 2 * ND)

# ---------------- hand check ----------------
vbi_h, w_h, xn_h, emax_h = hand(NA, ND)
_, w2_h, _, _ = hand(NA, 2 * ND)
um = 1e4
rows = [
    ("Built-in voltage Vbi (V)", vbi_h, vbi_sim),
    ("Depletion width W (um)", w_h * um, (xp_s + xn_s) * um),
    ("W using Vbi - 2kT/q (um)", w_h * math.sqrt((vbi_h - 2 * VT) / vbi_h) * um, (xp_s + xn_s) * um),
    ("Depletion on n side xn (um)", xn_h * um, xn_s * um),
    ("Peak field Emax (kV/cm)", emax_h / 1e3, emax_sim / 1e3),
    ("Emax using Vbi - 2kT/q (kV/cm)", emax_h * math.sqrt((vbi_h - 2 * VT) / vbi_h) / 1e3, emax_sim / 1e3),
    ("W with ND doubled (um)", w2_h * um, (xp2 + xn2) * um),
]
with open(os.path.join(PLOTS, "results.txt"), "w") as f:
    f.write(f"NA = {NA:.1e} cm^-3, ND = {ND:.1e} cm^-3, T = {T:.0f} K, ni = {NI:.0e} cm^-3, eps_r = 11.1\n\n")
    f.write(f"{'Quantity':32s}{'Hand formula':>14s}{'DEVSIM':>12s}{'Diff %':>9s}\n")
    for name, h, s in rows:
        f.write(f"{name:32s}{h:14.4g}{s:12.4g}{100*(s-h)/h:9.1f}\n")
    f.write("\nThe simple depletion formula ignores the carrier tails at the depletion edges.\n"
            "Replacing Vbi by Vbi - 2kT/q (a standard correction) accounts for them.\n")
    f.write("\nForward I-V (anode current density)\n")
    for vv, jj in zip(volts, amps):
        f.write(f"V = {vv:4.2f} V   J = {jj:.3e} A/cm^2\n")
print(open(os.path.join(PLOTS, "results.txt")).read())

# ---------------- plots ----------------
plt.rcParams.update({"font.size": 11, "figure.dpi": 130})
zoom = lambda ax: ax.set_xlim((LENGTH / 2 - 1.2e-4) * um, (LENGTH / 2 + 1.2e-4) * um)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(PLOTS, name))
    plt.close(fig)


fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(eq["x"] * um, eq["psi"] - eq["psi"][0], label="0 V (equilibrium)")
ax.plot(fwd["x"] * um, fwd["psi"] - fwd["psi"][0], "--", label=f"{V_FORWARD} V forward")
ax.set_xlabel("position x (um)"); ax.set_ylabel("electrostatic potential (V)")
ax.set_title("1. Potential: the built-in barrier, lowered by forward bias")
zoom(ax); ax.legend(); ax.grid(alpha=.3)
save(fig, "1_potential.png")

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(eq["xmid"] * um, np.abs(eq["E"]) / 1e3, label="0 V")
ax.plot(fwd["xmid"] * um, np.abs(fwd["E"]) / 1e3, "--", label=f"{V_FORWARD} V forward")
ax.set_xlabel("position x (um)"); ax.set_ylabel("electric field |E| (kV/cm)")
ax.set_title("2. Electric field: peaks at the junction")
zoom(ax); ax.legend(); ax.grid(alpha=.3)
save(fig, "2_field.png")

fig, ax = plt.subplots(figsize=(7, 4))
ax.semilogy(eq["x"] * um, eq["n"], label="electrons n")
ax.semilogy(eq["x"] * um, eq["p"], label="holes p")
ax.axvspan((LENGTH / 2 - xp_s) * um, (LENGTH / 2 + xn_s) * um, color="orange", alpha=.15, label="depletion region")
ax.set_ylim(1e1, 1e19)
ax.set_xlabel("position x (um)"); ax.set_ylabel("carrier density (cm$^{-3}$)")
ax.set_title("3. Carriers at equilibrium: the depletion region")
zoom(ax); ax.legend(loc="center right"); ax.grid(alpha=.3)
save(fig, "3_carriers.png")

fig, ax = plt.subplots(figsize=(7, 4))
ax.semilogy(volts[1:], amps[1:], "o-")
ax.set_xlabel("forward bias V (V)"); ax.set_ylabel("current density J (A/cm$^2$)")
ax.set_title("4. Forward I-V: exponential rise")
ax.grid(alpha=.3, which="both")
save(fig, "4_iv.png")

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(eq["xmid"] * um, np.abs(eq["E"]) / 1e3, label=f"ND = {ND:.0e}: W = {(xp_s+xn_s)*um:.3f} um")
ax.plot(eq2["xmid"] * um, np.abs(eq2["E"]) / 1e3, "--", label=f"ND = {2*ND:.0e}: W = {(xp2+xn2)*um:.3f} um")
ax.set_xlabel("position x (um)"); ax.set_ylabel("electric field |E| (kV/cm)")
ax.set_title("5. Double the n doping: narrower, stronger field")
zoom(ax); ax.legend(); ax.grid(alpha=.3)
save(fig, "5_double_doping.png")
print("plots written to", PLOTS)
