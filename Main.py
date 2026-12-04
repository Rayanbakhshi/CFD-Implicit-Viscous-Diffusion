# Install the required libraries with: pip install numpy matplotlib openpyxl

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, Side


def thomas_algorithm(A, B, C, D):
    """Solve a tridiagonal system using the Thomas forward and backward sweeps."""
    A = np.asarray(A, dtype=float)
    B = np.asarray(B, dtype=float)
    C = np.asarray(C, dtype=float)
    D = np.asarray(D, dtype=float)

    if not (A.ndim == B.ndim == C.ndim == D.ndim == 1):
        raise ValueError("A, B, C, and D must be one-dimensional arrays.")
    if not (len(A) == len(B) == len(C) == len(D)) or len(B) == 0:
        raise ValueError("A, B, C, and D must have the same nonzero length.")

    size = len(B)
    P = np.zeros(size + 1, dtype=float)
    Q = np.zeros(size + 1, dtype=float)
    solution = np.zeros(size, dtype=float)

    # Thomas forward elimination, starting with P_0 = Q_0 = 0.
    for i in range(size):
        denominator = B[i] - A[i] * P[i]
        if abs(denominator) <= np.finfo(float).eps:
            raise ZeroDivisionError("Zero pivot encountered in Thomas algorithm.")
        P[i + 1] = C[i] / denominator
        Q[i + 1] = (D[i] - A[i] * Q[i]) / denominator

    # Thomas backward substitution.
    solution[-1] = Q[size]
    for i in range(size - 2, -1, -1):
        solution[i] = Q[i + 1] - P[i + 1] * solution[i + 1]

    return solution


def solve_implicit(nu, h, dz, dt, total_time):
    """Compute the velocity at every grid node and time using an implicit scheme."""
    number_of_intervals = int(round(h / dz))
    number_of_steps = int(round(total_time / dt))
    if number_of_intervals < 2 or not np.isclose(number_of_intervals * dz, h):
        raise ValueError("h must be an integer multiple of dz with at least two intervals.")
    if number_of_steps < 1 or not np.isclose(number_of_steps * dt, total_time):
        raise ValueError("total_time must be an integer multiple of dt.")

    z_values = np.linspace(0.0, h, number_of_intervals + 1)
    times = np.arange(number_of_steps + 1, dtype=float) * dt
    velocities = np.zeros((number_of_intervals + 1, number_of_steps + 1), dtype=float)
    r = nu * dt / dz**2

    # Build the tridiagonal coefficients for all interior nodes.
    interior_count = number_of_intervals - 1
    A = np.full(interior_count, r, dtype=float)
    B = np.full(interior_count, -(1.0 + 2.0 * r), dtype=float)
    C = np.full(interior_count, r, dtype=float)
    A[0] = 0.0
    C[-1] = 0.0

    # Advance each time step, applying the known top boundary at the new time level.
    for step in range(1, number_of_steps + 1):
        top_velocity = 100.0 * times[step]
        velocities[-1, step] = top_velocity

        D = -velocities[1:-1, step - 1].copy()
        D[-1] -= r * top_velocity
        velocities[1:-1, step] = thomas_algorithm(A, B, C, D)

    return z_values, times, velocities


def print_table(z_values, times, velocities):
    """Print the velocity table with nodes ordered from the top plate downward."""
    headers = ["i", "z (cm)", "t=0 (initial condition)"]
    headers.extend(f"t={time:.2f}" for time in times[1:])
    rows = []

    for node in range(len(z_values) - 1, -1, -1):
        node_label = str(node)
        if node == 0 or node == len(z_values) - 1:
            node_label += " (boundary)"
        row = [node_label, f"{z_values[node]:.4f}"]
        row.extend(f"{value:.4f}" for value in velocities[node])
        rows.append(row)

    widths = [
        max(len(headers[column]), *(len(row[column]) for row in rows))
        for column in range(len(headers))
    ]
    print(" | ".join(value.rjust(widths[index]) for index, value in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.rjust(widths[index]) for index, value in enumerate(row)))


def write_to_excel(z_values, times, velocities):
    """Write the velocity table to CFD.xlsx beside this script."""
    workbook_path = Path(__file__).resolve().parent / "CFD.xlsx"

    # Create a workbook when CFD.xlsx is missing or has no content; otherwise use it.
    try:
        if workbook_path.exists() and workbook_path.stat().st_size > 0:
            workbook = load_workbook(workbook_path)
            worksheet = workbook.active
        else:
            workbook = Workbook()
            worksheet = workbook.active
    except PermissionError:
        print("Could not open CFD.xlsx. Close the file in Excel and run this script again.")
        raise

    # Write headers and rows in the same top-to-bottom order as the printed table.
    headers = ["i", "z (cm)", "t=0 (initial condition)"]
    headers.extend(f"t={time:.2f}" for time in times[1:])
    worksheet.delete_rows(1, worksheet.max_row)
    for column, header in enumerate(headers, start=1):
        worksheet.cell(row=1, column=column, value=header)

    for row_index, node in enumerate(range(len(z_values) - 1, -1, -1), start=2):
        node_label = str(node)
        if node == 0 or node == len(z_values) - 1:
            node_label += " (boundary)"
        worksheet.cell(row=row_index, column=1, value=node_label)
        worksheet.cell(row=row_index, column=2, value=float(z_values[node]))
        for step, value in enumerate(velocities[node], start=3):
            worksheet.cell(row=row_index, column=step, value=float(value))

    # Apply readable number formats, alignment, borders, and emphasis.
    thin_border = Border(
        left=Side(style="thin", color="808080"),
        right=Side(style="thin", color="808080"),
        top=Side(style="thin", color="808080"),
        bottom=Side(style="thin", color="808080"),
    )
    for row in worksheet.iter_rows(
        min_row=1, max_row=len(z_values) + 1, min_col=1, max_col=len(headers)
    ):
        for cell in row:
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border
            if cell.row == 1:
                cell.font = Font(bold=True)
            elif cell.column == 1:
                cell.font = Font(bold="boundary" in str(cell.value))
            elif cell.column == 2 or cell.column >= 3:
                cell.number_format = "0.0000"

    worksheet.column_dimensions["A"].width = 16
    worksheet.column_dimensions["B"].width = 12
    for column in range(3, len(headers) + 1):
        worksheet.column_dimensions[worksheet.cell(row=1, column=column).column_letter].width = 19

    try:
        workbook.save(workbook_path)
    except PermissionError:
        print("Could not save CFD.xlsx. Close the file in Excel and run this script again.")
        raise


def plot_results(z_values, times, velocities, dt, dz):
    """Plot velocity over time for each interior height."""
    # Plot each interior node as one curve, with the time and velocity axes labeled.
    for node in range(1, len(z_values) - 1):
        plt.plot(times, velocities[node], marker="o", label=f"z = {z_values[node]:.1f} cm")

    plt.xlabel("t (s)")
    plt.ylabel("u (cm/s)")
    plt.title(f"Implicit method (dt = {dt:g} s, dz = {dz:g} cm)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


def main():
    """Set the problem parameters, solve it, and display and save the results."""
    # Define the physical and numerical parameters in one place.
    nu = 1.0
    h = 1.0
    dz = 0.2
    dt = 0.01
    total_time = 0.1

    z_values, times, velocities = solve_implicit(nu, h, dz, dt, total_time)

    print_table(z_values, times, velocities)

    # Write the computed result table to the existing workbook.
    write_to_excel(z_values, times, velocities)
    print(f"\nResults written to: {Path(__file__).resolve().parent / 'CFD.xlsx'}")

    # Plot the interior velocity histories in Python.
    plot_results(z_values, times, velocities, dt, dz)


if __name__ == "__main__":
    main()