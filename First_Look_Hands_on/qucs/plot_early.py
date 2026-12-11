# Plot the BJT output curves and read the Early voltage back from them.
# Uses the Qucs-S results (bjt_early_effect_VAF50.dat and _VAF200.dat, written when you press Simulate).
# If the ngspice results exist too (ngspice -b bjt_early_effect.cir), it plots those as a cross-check.
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PLOTS = os.path.join(HERE, "plots")
os.makedirs(PLOTS, exist_ok=True)
IB = [10, 20, 30, 40, 50]   # uA, same steps as in the netlist


def load_qucs(name, dep_name):
    """Read a Qucs-S dataset: the collector current against the inner sweep (VCE), one curve per IB."""
    txt = open(os.path.join(HERE, name)).read()
    def block(tag):
        start = txt.index(tag)
        body = txt[txt.index(">", start) + 1: txt.index("</", start)]
        return np.array([complex(v.replace("j", "") + "j" if "j" in v else v).real for v in body.split()])
    header = txt[txt.index("<dep " + dep_name):].split(">", 1)[0].split()
    vce = block("<indep " + header[2] + " ")   # the variable the current depends on first is VCE
    ic = block("<dep " + dep_name + " ")
    n = len(vce)
    return [vce] * (len(ic) // n), [ic[k * n:(k + 1) * n] for k in range(len(ic) // n)]


def load(name):
    d = np.loadtxt(os.path.join(HERE, name), skiprows=1)
    vce, ic = d[:, 0], d[:, 1]
    # the nested sweep repeats VCE once per base current: split where VCE jumps back to 0
    starts = np.where(np.diff(vce) < 0)[0] + 1
    return np.split(vce, starts), np.split(ic, starts)


def early_from_slope(vce, ic, v1=4.0, v2=8.0):
    """Fit IC = a + b*VCE in the active region; the line hits IC = 0 at VCE = -VA."""
    m = (vce >= v1) & (vce <= v2)
    b, a = np.polyfit(vce[m], ic[m], 1)
    return a / b


def figure(sources, loader, out, label):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    lines = []
    for ax, (name, vaf) in zip(axes, sources):
        vs, ics = loader(name)
        for ib, v, i in zip(IB, vs, ics):
            ax.plot(v, i * 1e3, label=f"IB = {ib} uA")
        va = early_from_slope(vs[2], ics[2])
        lines.append(f"{label}: VAF set to {vaf} V  ->  read back from the IB = 30 uA curve: {va:.1f} V")
        ax.set_title(f"Early voltage VAF = {vaf} V")
        ax.set_xlabel("collector-emitter voltage VCE (V)")
        ax.grid(alpha=.3)
    axes[0].set_ylabel("collector current IC (mA)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, frameon=False)
    fig.suptitle("Same transistor, two Early voltages: smaller VAF means more tilt")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(PLOTS, out), dpi=130)
    return lines


# Qucs-S with ngspice writes *.dat.ngspice; with its built-in simulator it writes *.dat
if os.path.exists(os.path.join(HERE, "bjt_early_effect_VAF50.dat.ngspice")):
    src = [("bjt_early_effect_VAF50.dat.ngspice", 50), ("bjt_early_effect_VAF200.dat.ngspice", 200)]
    loader = lambda f: load_qucs(f, "sw1.i(vic)")
else:
    src = [("bjt_early_effect_VAF50.dat", 50), ("bjt_early_effect_VAF200.dat", 200)]
    loader = lambda f: load_qucs(f, "Ic.I")
lines = figure(src, loader, "early_effect.png", "Qucs-S")
if os.path.exists(os.path.join(HERE, "out_vaf50.txt")):
    lines += figure([("out_vaf50.txt", 50), ("out_vaf200.txt", 200)], load,
                    "early_effect_ngspice.png", "ngspice")
with open(os.path.join(PLOTS, "results.txt"), "w") as f:
    f.write("Early voltage read back from the output curves (straight-line fit from 4 V to 8 V)\n")
    f.write("\n".join(lines) + "\n")
print(open(os.path.join(PLOTS, "results.txt")).read())
