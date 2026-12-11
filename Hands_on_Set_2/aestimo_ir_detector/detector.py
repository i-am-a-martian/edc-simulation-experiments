# Quantum-well infrared photodetector (QWIP): one GaAs well between AlGaAs barriers.
# An electron in the well absorbs infrared light by jumping from E1 to E2, both inside the conduction band.
# Tune WELL and ALUMINIUM until E2 - E1 is about 124 meV (10 um), then run: aestimo -i detector.py
# Keep E2 below the barrier top, or it is no longer a state of the well.
# Results: detector_output/states_e_QWR1_equi_cond.dat (2nd column = energy in meV),
#          detector_output/potn_eh_equi_cond.dat (Ec in eV: well centre and barrier).
import numpy as np
WELL = 6.0         # nm, GaAs well width
ALUMINIUM = 0.30   # Al fraction x in the AlxGa(1-x)As barriers
T = 300.0
computation_scheme = 0
subnumber_h = 1
subnumber_e = 3
Fapplied = 0.0
vmax = 0.0
vmin = 0.0
Each_Step = 0.05
gridfactor = 0.1
maxgridpoints = 200000
mat_type = 'Zincblende'
# thick outer barriers (30 nm) so a weakly bound E2 still fits inside the box
material = [[30.0, 'AlGaAs', ALUMINIUM, 0.0, 0.0, 'n', 'b'],
            [WELL, 'GaAs', 0.0, 0.0, 0.0, 'n', 'w'],
            [30.0, 'AlGaAs', ALUMINIUM, 0.0, 0.0, 'n', 'b']]
x_max = sum([layer[0] for layer in material])
n_max = int(x_max / gridfactor + 0.5)
dop_profile = np.zeros(n_max)   # undoped
# solve the whole structure in one region (the default box around the well is too small)
Quantum_Regions = True
Quantum_Regions_boundary = np.array([[1.0, x_max - 1.0]])   # nm
surface = np.zeros(2)
inputfilename = "detector"
