# Hands-on set 2: quantum wells and devices

Start here: open `index.html` in a browser. `Hands_on_Set_2.pdf` is the same page for printing (`_dark.pdf` for a dark copy).

| # | Experiment | Folder | Hand check |
|---|---|---|---|
| 1 | One well: squeeze it, change the colour | `aestimo_quantum_well/` | finite-well equation within 1 % (5 to 20 nm) |
| 2 | Two wells: one level becomes two | `aestimo_double_well/` | splitting falls as exp(-kappa b): slope 0.663 vs kappa 0.658 per nm |
| 3 | Many wells: levels become a band | `aestimo_superlattice/` | 10-well levels inside the Kronig-Penney band (55 to 107 meV) |
| 4 | Design an 850 nm laser | `aestimo_laser_850/` | 10.5 nm well: 850.1 nm (Aestimo) vs 850.2 nm (paper) |
| 5 | Design a detector for body heat | `aestimo_ir_detector/` | 7.3 nm well, Al0.25: 10.0 um vs 10.1 um |

## Installing

Aestimo is free and installs with pip. Python 3.9 or newer.

```
python3.12 -m venv .venv
.venv/bin/pip install aestimo numpy matplotlib
```

Windows: the same commands with `.venv\Scripts\pip`.

## Running

Each folder has one input file with one number to change, and one sweep script that runs everything, does the hand check and redraws the plots.

| Folder | Change | Run one case | Run the sweep |
|---|---|---|---|
| aestimo_quantum_well | `WELL` in qw.py | `aestimo -i qw.py` | `python sweep_widths.py` |
| aestimo_double_well | `BARRIER` in dw.py | `aestimo -i dw.py` | `python sweep_barrier.py` |
| aestimo_superlattice | `NWELLS` in sl.py | `aestimo -i sl.py` | `python sweep_wells.py` |
| aestimo_laser_850 | `WELL` in laser.py | `aestimo -i laser.py` | `python find_850.py` |
| aestimo_ir_detector | `WELL`, `ALUMINIUM` in detector.py | `aestimo -i detector.py` | `python design_sweep.py` |

On a Mac without a display set, prefix Aestimo runs with `MPLBACKEND=Agg`. Each sweep writes `plots/results.txt` with the hand-check table.

## Things that will trip you up

- **Solve the whole stack in one region.** Every input here sets `Quantum_Regions = True` with one region from 1 nm to the end. If you copy a single-well file and add a second well without this, Aestimo solves each well in its own small box and the wells never couple: no splitting, no band.
- **Applied field needs the self-consistent mode.** In the simple mode (`computation_scheme = 0`) Aestimo ignores an applied field without any warning; use `computation_scheme = 2` on an undoped structure.
- **Keep structures undoped.** Aestimo 4.0.0 does not put charge into confined levels, so doped or biased structures (for example an AlGaN/GaN 2DEG) give wrong results. Everything in this set is undoped.
- **The second level must stay inside the well** for the detector. Too narrow a well and E2 is no longer bound; those points are left off the plot.

## Rebuilding everything

1. Run each folder's sweep script (table above). Together they take about 10 minutes.
2. Open `index.html`. The page reads the plots straight from each folder.
3. Remake the PDFs from the page (light and dark copy).

## How the results were checked

- Every number on the page was compared with a calculation on paper: finite-well (BenDaniel-Duke) equations, the tunnelling decay constant, the Kronig-Penney band edges, and the Kronig-Penney band edges.
- The superlattice levels were also checked with an independent finite-difference solver (agreement within about 0.6 meV).
- Aestimo levels sit about 0.5 to 0.7 meV above the exact values because of its 0.1 nm grid.
- Aestimo 4.0.0, Python 3.12, macOS 14.

## References

1. Aestimo 1D: https://github.com/aestimosolver/aestimo
3. R. Dingle, W. Wiegmann and C. H. Henry, Phys. Rev. Lett. 33, 827 (1974).
4. R. de L. Kronig and W. G. Penney, Proc. R. Soc. Lond. A 130, 499 (1931).
5. G. Bastard, Wave Mechanics Applied to Semiconductor Heterostructures, 1988.
