# GaAs/Al0.3Ga0.7As superlattice: NWELLS identical 5 nm GaAs wells, 2 nm AlGaAs barriers between them,
# 20 nm AlGaAs on each side. Undoped, Schrodinger only.
# change NWELLS and run: aestimo -i sl.py
import numpy as np
NWELLS = 5
T = 300.0
computation_scheme = 0
subnumber_h = 1
subnumber_e = NWELLS      # N wells give N levels in the first band
Fapplied = 0.0
vmax = 0.0
vmin = 0.0
Each_Step = 0.05
gridfactor = 0.1
maxgridpoints = 200000
mat_type = 'Zincblende'
WELL = 5.0      # nm
BARRIER = 2.0   # nm, between neighbouring wells
material = [[20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b']]
for i in range(NWELLS):
    if i > 0:
        material.append([BARRIER, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b'])
    material.append([WELL, 'GaAs', 0.0, 0.0, 0.0, 'n', 'w'])
material.append([20.0, 'AlGaAs', 0.3, 0.0, 0.0, 'n', 'b'])
x_max = sum([layer[0] for layer in material])
n_max = int(x_max / gridfactor + 0.5)
dop_profile = np.zeros(n_max)
# One quantum region over the whole stack, so the wells can couple.
# With Quantum_Regions = False Aestimo solves every 'w' layer on its own
# (small window around each well), the wells never talk to each other and no band forms.
Quantum_Regions = True
Quantum_Regions_boundary = np.array([[1.0, x_max - 1.0]])   # nm
surface = np.zeros(2)
inputfilename = "sl"
