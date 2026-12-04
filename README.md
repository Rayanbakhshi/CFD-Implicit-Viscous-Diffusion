# Implicit Solution of 1D Unsteady Viscous Diffusion (Thomas Algorithm)

Computational Hydraulics / CFD course assignment
Python implementation of the **implicit finite-difference method** for the
viscous diffusion equation between two parallel plates, with the tridiagonal
system solved by **Thomas algorithm (TDMA)**.

## Problem Statement
A fluid of thickness 1 cm and kinematic viscosity 1 cm²/s lies between two
large plates. The bottom plate is fixed. The top plate accelerates linearly
from rest to 10 cm/s in 0.1 s. Find the velocity distribution of the fluid.

- Governing equation: ∂u/∂t = ν ∂²u/∂z²
- Δt = 0.01 s, Δz = 0.2 cm
- Boundary: u(0, t) = 0, u(1 cm, t) = 100·t
- Initial condition: u = 0 everywhere

## Method
Implicit scheme with r = νΔt/Δz² = 0.25:

    r·u(i-1, n+1) − (1+2r)·u(i, n+1) + r·u(i+1, n+1) = −u(i, n)

Coefficients: A = r, B = −(1+2r), C = r, D = −uⁿ.

Thomas algorithm:

    P_i = C_i / (B_i − A_i·P_(i-1))
    Q_i = (D_i − A_i·Q_(i-1)) / (B_i − A_i·P_(i-1))
    x_i = Q_i − P_i·x_(i+1)

The scheme is unconditionally stable. No ready-made linear solvers
(e.g. `scipy.linalg.solve_banded`) are used.

## Installation and Usage
```bash
git clone https://github.com/USERNAME/CFD-Implicit-Viscous-Diffusion.git
cd CFD-Implicit-Viscous-Diffusion
pip install -r requirements.txt
python Main.py
```

The script prints the results table in the terminal, writes it to
`CFD.xlsx`, and shows a plot of u versus t.
Close `CFD.xlsx` in Excel before running.

## Code Structure
| Function | Purpose |
|---|---|
| `thomas_algorithm(A, B, C, D)` | Hand-written TDMA solver |
| `solve_implicit(...)` | Builds coefficients, applies boundary conditions, marches in time |
| `print_table(...)` | Prints the results table |
| `write_to_excel(...)` | Writes the table to `CFD.xlsx` |
| `plot_results(...)` | Plots u(t) at z = 0.2, 0.4, 0.6, 0.8 cm |

## Results (u in cm/s)
| z (cm) | t=0.02 | t=0.05 | t=0.10 |
|---|---|---|---|
| 0.8 | 0.4645 | 1.7920 | 4.7624 |
| 0.6 | 0.1005 | 0.5785 | 2.0858 |
| 0.4 | 0.0208 | 0.1715 | 0.8378 |
| 0.2 | 0.0040 | 0.0449 | 0.2843 |

The full table is in `CFD.xlsx`.

![Velocity plot](plot.png)

## Author
RayanBakhshi
