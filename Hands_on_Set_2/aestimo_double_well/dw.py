# GaAs double quantum well: two 5 nm GaAs wells separated by a thin Al0.3Ga0.7As barrier.
import numpy as np
BARRIER = 2.0   # change BARRIER (nm) and run: aestimo -i dw.py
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
            [5.0, 'GaAs', 0.0, 0.0, 0.0, 'n', 'w'],
            [BARRIER, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b'],
            [5.0, 'GaAs', 0.0, 0.0, 0.0, 'n', 'w'],
            [20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b']]
x_max = sum([layer[0] for layer in material])
n_max = int(x_max / gridfactor + 0.5)
dop_profile = np.zeros(n_max)
# one quantum region over both wells and the middle barrier, so the two wells can couple
# (by default Aestimo solves each 'w' layer in its own small box and the wells never see each other)
Quantum_Regions = True
Quantum_Regions_boundary = np.array([[1.0, x_max - 1.0]])   # nm
surface = np.zeros(2)
inputfilename = "dw"
