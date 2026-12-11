# First look: hands-on simulation for EDC

Four short experiments that move a student from watching a device to investigating one: set it up, predict, run, and check the result against a hand calculation. A and B came first; C and D (junction capacitance) were added on 11 Dec 2026.

| | Experiment A | Experiment B |
|---|---|---|
| Question | How does the Early voltage VA tilt the BJT output curves, and can you read VA back from them? | Given only the doping, does a device simulator reproduce Vbi, the depletion region and the diode current? |
| Tool | Qucs-S (desktop app) | DEVSIM (Colab notebook or Python script) |
| Hand check | VA read back from the slope: 49.3 V (set 50 V), 199.3 V (set 200 V) | Vbi exact; W within 3.4 %, and exact with the Vbi - 2kT/q correction |
| Time | about 30 minutes | about 30 minutes |

**Start here:** open `index.html` in a browser. It walks through both experiments with screenshots, plots and "now try this" extensions. `First_Look_Hands_on.pdf` is the same page for printing (`_dark.pdf` for a dark copy).

## The student route

A student needs only two things all semester:

1. **Qucs-S**, a free circuit simulator, for anything that is a device curve (diode, BJT, MOSFET, JFET).
2. **Google Colab** in a browser, for anything that is device physics (here, DEVSIM).

The terminal is only a backup.

## What runs where

| Part | Runs in | How |
|---|---|---|
| Experiment A | Qucs-S (GUI) | Open `qucs/bjt_early_effect_VAF50.sch`, press F2 (Simulate). Repeat with `_VAF200.sch` |
| Experiment B | Google Colab (browser) | Upload `devsim/pn_junction.ipynb` (File, Upload notebook), then Runtime, Run all |
| Experiment B | Jupyter on a laptop | Open `devsim/pn_junction.ipynb`, run all cells |
| Experiment B | Terminal | `python devsim/pn_junction.py` (plots go to `devsim/plots/`) |
| Experiment C | Qucs-S (GUI) | Open `qucs_cv/junction_cv_line.sch`, press F2. `junction_cv.sch` is the lab-style version (1 MHz test signal) |
| Experiment D | Qucs-S (GUI) | Open `qucs_graded/graded_M050.sch` and `graded_M033.sch`, press F2 in each |
| Experiments C and D plots | Terminal | `python qucs_cv/plot_cv.py`, `python qucs_graded/plot_graded.py` |
| Experiment A, netlist form (optional) | Terminal | `ngspice -b qucs/bjt_early_effect.cir`, then `python qucs/plot_early.py` |

## Installing

**Qucs-S** (free, open source): download from https://ra3xdh.github.io/ (release 26.2.0, 1 Dec 2026).
- Windows: run `Qucs-S-26.2.0-win64-setup.exe`. The installer includes ngspice.
- Mac: open `Qucs-S-26.2.0-macOS.dmg` and drag `qucs-s.app` to Applications. The Mac version does not include ngspice, so also run `brew install ngspice`. Qucs-S finds it on its next start.

**DEVSIM** (free, open source):
- Colab: nothing to install; the first notebook cell runs `pip install devsim`.
- Windows or Linux: `pip install devsim numpy matplotlib`.
- Mac with Apple silicon: macOS 15 or later takes the latest version with `pip install devsim`. On macOS 14 use `pip install "devsim==2.11.0"`, the last version built for macOS 14. Intel Macs: use Colab.

## What to change to explore

| File | Change | What you learn |
|---|---|---|
| `qucs/*.sch` | Double-click the transistor: VAF, BF | How each model parameter shapes the curves |
| `qucs/*.sch` | Double-click a sweep block: range and steps | How to set up your own characterisation |
| `devsim/pn_junction.py` or the notebook, "what you can change" | `NA`, `ND` | Depletion width, peak field, where the depletion region sits |
| same | `V_FORWARD` | How bias lowers the barrier |

## Files

```
index.html                         start here
README.md                          this file
First_Look_Hands_on.pdf            the page as a PDF
First_Look_Hands_on_dark.pdf       dark copy
qucs/
  bjt_early_effect_VAF50.sch       Qucs-S schematic, VAF = 50 V
  bjt_early_effect_VAF200.sch      Qucs-S schematic, VAF = 200 V
  bjt_early_effect_VAF*.dat.ngspice  results written by Qucs-S (ngspice) when you press F2
  bjt_early_effect.cir             the same circuit as an ngspice netlist
  plot_early.py                    plots the curves and reads VA back from the slope
  plots/early_effect.png           the comparison figure
  plots/results.txt                VA read back from the curves
devsim/
  pn_junction.ipynb                notebook for Colab or Jupyter
  pn_junction.py                   the same code as a script
  plots/1_potential.png ... 5_double_doping.png
  plots/results.txt                hand check and forward I-V table
qucs_cv/
  junction_cv_line.sch             C against VR as a line (diode capacitance from ngspice)
  junction_cv.sch                  lab-style C-V with a 1 MHz test signal
  plot_cv.py, plots/               C-V and 1/C^2 plots, results.txt (Vbi 0.775 V, N 9.10e15 read back)
qucs_graded/
  graded_M050.sch, graded_M033.sch abrupt (M = 0.5) and graded (M = 0.33) junction
  plot_graded.py, plots/           C-V curves, log-log slopes, results.txt (-0.500 and -0.330)
screenshots/
  01-05                            Qucs-S: download, release files, tutorial page, VAF 50 run, VAF 200 run
  06-11                            DEVSIM: PyPI page, official example, notebook top, hand check, plots, terminal run
  12-14                            Qucs-S: C-V line plot, abrupt (M = 0.5), graded (M = 0.33)
```

## How the results were produced

- Qucs-S 26.2.0 with ngspice-47 on macOS 14 (Apple silicon). Both schematics were simulated from the Qucs-S window (F2); the `.dat.ngspice` files and the screenshots come from those runs. The schematics also run with Qucs-S's built-in Qucsator simulator, but their plots are set up for ngspice results.
- The ngspice netlist (`qucs/bjt_early_effect.cir`, ngspice-47) gives the same curves: VA read back as 49.3 V and 199.3 V, identical to Qucs-S (`qucs/plots/early_effect_ngspice.png`).
- DEVSIM 2.11.0 in a Python 3.12 environment on the same Mac. The script and the notebook were both run end to end; the notebook produced all five plots with no errors.
- The DEVSIM model uses its built-in silicon parameters: ni = 1e10 cm^-3, relative permittivity 11.1, mobilities 400 and 200 cm^2/Vs, lifetimes 10 ns. The hand formulas use the same values.
- The DEVSIM script is built on the official example `examples/diode/diode_1d.py` (Apache-2.0).

## Notes on C and D

- Sweeps inside Qucs-S that combine an AC run with a voltage sweep cannot be plotted as a line on the schematic, so `junction_cv_line.sch` plots the diode's own capacitance during a DC sweep, and the graded schematics use a short script block (the same approach as Qucs-S's bundled C-V example).
- The diode matches the DEVSIM junction of Experiment B: CJO = 3.04 pF (area 1e-4 cm^2), VJ = 0.775 V.

## References

1. Qucs-S: https://ra3xdh.github.io/ and https://github.com/ra3xdh/qucs_s/releases/tag/26.2.0
2. Qucs-S tutorial: https://ra3xdh.github.io/pdf/qucs_s_tutorial.pdf
3. DEVSIM: https://pypi.org/project/devsim/ and https://github.com/devsim/devsim
4. S. M. Sze and K. K. Ng, Physics of Semiconductor Devices, 3rd ed., Wiley, 2007.
5. B. G. Streetman and S. K. Banerjee, Solid State Electronic Devices, 7th ed., Pearson.
