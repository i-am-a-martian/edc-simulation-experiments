# Design an 850 nm laser: one GaAs quantum well between Al0.3Ga0.7As barriers.
# The light comes from the first electron level (E1) dropping to the first heavy-hole level (HH1).
import numpy as np
WELL = 6.0   # nm. Change WELL until the light is 850 nm, then run: aestimo -i laser.py
T = 300.0
computation_scheme = 0
subnumber_h = 2
subnumber_e = 2
Fapplied = 0.0
vmax = 0.0
vmin = 0.0
Each_Step = 0.05
gridfactor = 0.1
maxgridpoints = 200000
mat_type = 'Zincblende'
material = [[20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b'],
            [WELL, 'GaAs', 0.0, 0.0, 0.0, 'n', 'w'],
            [20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b']]
x_max = sum([layer[0] for layer in material])
n_max = int(x_max / gridfactor + 0.5)
dop_profile = np.zeros(n_max)   # undoped
# solve the whole structure in one region (the default box around each well is too small)
Quantum_Regions = True
Quantum_Regions_boundary = np.array([[1.0, x_max - 1.0]])   # nm
surface = np.zeros(2)
inputfilename = "laser"
