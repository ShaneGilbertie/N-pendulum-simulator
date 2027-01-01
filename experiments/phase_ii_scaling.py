"""Long-time and fixed-total-mass/length tests for the original model."""
import json
from pathlib import Path
from statistics import median
from time import perf_counter

import numpy as np
import scipy

from pendulum.model import NpendulumModel, PendulumParameters
from experiments.phase_ii_verification import (
    G, DEFAULT_RTOL, DEFAULT_ATOL, cartesian_energy, energy_error, model_for,
    solve, write_csv,
)

MASS = 1.0
LENGTH = 1.0


def fixed_chain(n):
    return NpendulumModel(PendulumParameters(
        np.full(n, MASS / n), np.full(n, LENGTH / n), G))


def smooth_angles(n):
    s = (np.arange(n) + 0.5) / n
    return 0.2 * np.sin(np.pi * s)


def condition_study():
    rows = []
    for n in (1, 2, 4, 8, 16, 32, 64, 128, 256, 512):
        model = fixed_chain(n)
        aligned = model.terms(np.zeros(n), np.zeros(n))[0]
        curved = model.terms(smooth_angles(n), np.zeros(n))[0]
        ev = np.linalg.eigvalsh(aligned)
        cv = np.linalg.eigvalsh(curved)
        k = np.arange(1, n+1)
        expect = np.sort((MASS * LENGTH**2 / n**3) /
                         (4 * np.sin((2*k-1)*np.pi / (4*n+2))**2))
        np.testing.assert_allclose(ev, expect, rtol=1e-9, atol=1e-14)
        rows.append(dict(links=n, lambda_min=ev[0], lambda_max=ev[-1],
                         aligned_condition=ev[-1]/ev[0],
                         curved_condition=cv[-1]/cv[0],
                         aligned_condition_over_n2=ev[-1]/ev[0]/n**2,
                         max_relative_eigenvalue_difference=np.max(abs(ev-expect)/expect)))
    return rows


def scaling_study():
    rows = []
    for n in (4, 8, 16, 32, 64):
        model = fixed_chain(n)
        state = np.r_[smooth_angles(n), np.zeros(n)]
        times = []
        for repeat in range(3):
            start = perf_counter()
            result = solve(model, state, duration=2.0, samples=401)
            times.append(perf_counter() - start)
        end_x = np.sum(model.parameters.lengths[:, None] * np.sin(result.y[:n]), axis=0)
        row = dict(links=n, mass_kg=MASS, length_m=LENGTH, duration_s=2.0,
                   samples=401, max_relative_energy_error=energy_error(model, result.y),
                   rhs_evaluations=result.nfev, median_runtime_s=median(times),
                   peak_tip_abs_x_m=np.max(abs(end_x)))
        rows.append(row)
    return rows


def long_time_study():
    rows = []
    for name, n, angles, duration in (
        ("single_low", 1, [0.3], 200.0),
        ("triple_low", 3, [0.3, -0.2, 0.15], 100.0),
        ("triple_high", 3, [1.5, -1.3, 0.8], 100.0),
    ):
        model = model_for(n)
        state = np.r_[angles, np.zeros(n)]
        samples = int(duration*50) + 1
        reference = solve(model, state, duration, 1e-11, 1e-13, samples)
        default = solve(model, state, duration, DEFAULT_RTOL, DEFAULT_ATOL, samples)
        difference = default.y[:n] - reference.y[:n]
        wrapped = np.arctan2(np.sin(difference), np.cos(difference))
        for name_tol, result, rtol, atol in (
            ("default", default, DEFAULT_RTOL, DEFAULT_ATOL),
            ("tight", reference, 1e-11, 1e-13),
        ):
            e = cartesian_energy(model, result.y)
            rows.append(dict(case=name, links=n, duration_s=duration, tolerance=name_tol,
                             rtol=rtol, atol=atol, samples=samples,
                             initial_energy_j=e[0],
                             max_relative_energy_error=energy_error(model, result.y),
                             final_relative_energy_error=abs(e[-1]-e[0])/e[0],
                             rhs_evaluations=result.nfev,
                             max_wrapped_angle_difference_vs_tight_rad=(
                                 np.max(abs(wrapped)) if name_tol=="default" else ""),
                             final_wrapped_angle_difference_vs_tight_rad=(
                                 np.max(abs(wrapped[:, -1])) if name_tol=="default" else "")))
        print("finished long-time case", name, flush=True)
    return rows


def main():
    output = Path(__file__).resolve().parents[1] / "docs" / "phase-ii"
    output.mkdir(parents=True, exist_ok=True)
    for name, study in (("conditioning", condition_study), ("scaling", scaling_study),
                        ("long_time", long_time_study)):
        rows = study()
        write_csv(output / f"{name}.csv", rows)
        print(name, rows, flush=True)
    (output / "scaling_environment.json").write_text(json.dumps({
        "numpy": np.__version__, "scipy": scipy.__version__,
        "fixed_mass_kg": MASS, "fixed_length_m": LENGTH,
        "gravity_m_s2": G, "timing_repeats": 3,
        "runtime_note": "Machine-dependent median of three integrations; no plotting."
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
