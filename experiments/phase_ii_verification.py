"""Controlled Phase II verification of the generalized pendulum model."""
import csv
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import scipy
from scipy.integrate import solve_ivp
from scipy.special import ellipk

from pendulum.model import NpendulumModel, PendulumParameters

G = 9.81
DEFAULT_RTOL = 1e-9
DEFAULT_ATOL = 1e-11


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def model_for(n):
    return NpendulumModel(PendulumParameters(np.ones(n), np.ones(n), G))


def solve(model, state, duration, rtol=DEFAULT_RTOL, atol=DEFAULT_ATOL,
          samples=3001):
    t = np.linspace(0, duration, samples)
    result = solve_ivp(model.rhs, (0, duration), state, t_eval=t,
                       method="DOP853", rtol=rtol, atol=atol)
    if not result.success:
        raise RuntimeError(result.message)
    return result


def cartesian_terms(model, theta, omega):
    """Independent Cartesian Jacobian projection of Newton's equations."""
    n = model.parameters.n
    l = model.parameters.lengths
    m = model.parameters.masses
    jac = np.zeros((n, 2, n))
    centripetal = np.zeros((n, 2))
    for k in range(n):
        for i in range(k + 1):
            jac[k, :, i] = l[i] * np.array([np.cos(theta[i]), np.sin(theta[i])])
            centripetal[k] += l[i] * omega[i]**2 * np.array(
                [-np.sin(theta[i]), np.cos(theta[i])])
    mass_matrix = np.einsum("kai,k,kaj->ij", jac, m, jac)
    v = np.einsum("kai,k,ka->i", jac, m, centripetal)
    grav = np.einsum("ki,k->i", jac[:, 1, :], m * G)
    return mass_matrix, v, grav


def cartesian_energy(model, state):
    """Mechanical energy above equilibrium, evaluated directly in Cartesian coordinates."""
    p = model.parameters
    theta, omega = np.split(state, 2, axis=0)
    l = p.lengths[:, None]
    m = p.masses[:, None]
    vx = np.cumsum(l * omega * np.cos(theta), axis=0)
    vy = np.cumsum(l * omega * np.sin(theta), axis=0)
    height = np.cumsum(2 * l * np.sin(theta / 2)**2, axis=0)
    return np.sum(m * (0.5 * (vx**2 + vy**2) + p.gravity * height), axis=0)


def energy_error(model, states):
    e = cartesian_energy(model, states)
    return np.max(np.abs(e - e[0])) / e[0]


def period_study():
    model = model_for(1)
    linear_period = 2 * np.pi / np.sqrt(G)
    rows = []
    for a_deg in (1, 5, 15, 30, 60, 90, 120, 150, 170):
        a = np.deg2rad(a_deg)

        def crossing(t, z):
            return z[0]

        crossing.terminal = True
        crossing.direction = -1
        reference = 4 / np.sqrt(G) * ellipk(np.sin(a / 2)**2)
        solution = solve_ivp(model.rhs, (0, 20), [a, 0.0], events=crossing,
                             method="DOP853", rtol=DEFAULT_RTOL, atol=DEFAULT_ATOL)
        if not solution.success or len(solution.t_events[0]) != 1:
            raise RuntimeError("First downward zero crossing not found")
        measured = 4 * solution.t_events[0][0]
        cubic_correction = linear_period * (1 + a**2 / 16)
        rows.append(dict(angle_deg=a_deg, numerical_period_s=measured,
                         exact_period_s=reference, linear_period_s=linear_period,
                         leading_correction_s=cubic_correction,
                         relative_numerical_error=abs(measured-reference)/reference,
                         relative_linear_error=abs(linear_period-reference)/reference))
    return rows


def equation_study():
    rng = np.random.default_rng(20270101)
    rows = []
    for n in (1, 2, 3, 5, 10):
        residual = 0.0
        min_eigenvalue = np.inf
        for _ in range(50):
            model = NpendulumModel(PendulumParameters(
                rng.uniform(0.5, 1.5, n), rng.uniform(0.5, 1.5, n), G))
            theta = rng.uniform(-np.pi, np.pi, n)
            omega = rng.uniform(-2, 2, n)
            actual = model.terms(theta, omega)
            expected = cartesian_terms(model, theta, omega)
            for found, ref in zip(actual, expected):
                np.testing.assert_allclose(found, ref, rtol=1e-12, atol=1e-12)
                residual = max(residual, float(np.max(np.abs(found-ref))))
            min_eigenvalue = min(min_eigenvalue, np.linalg.eigvalsh(actual[0])[0])
        rows.append(dict(links=n, cases=50, max_abs_term_difference=residual,
                         min_sampled_mass_eigenvalue=min_eigenvalue))
    return rows


def energy_study():
    rows = []
    for n in (1, 2, 3, 5, 10):
        model = model_for(n)
        theta = np.linspace(0.3, -0.2, n)
        state = np.r_[theta, np.zeros(n)]
        sol = solve(model, state, duration=30)
        e = cartesian_energy(model, sol.y)
        # Independent Cartesian diagnostic versus the implementation's energy,
        # translated to the equilibrium reference.
        implementation = np.array([model.energy(z) for z in sol.y.T])
        implementation += np.sum(model.parameters.cumulative_masses * G *
                                 model.parameters.lengths)
        np.testing.assert_allclose(implementation, e, atol=1e-10, rtol=1e-10)
        rows.append(dict(links=n, duration_s=30, samples=len(sol.t),
                         initial_energy_j=e[0], max_abs_energy_error_j=np.max(abs(e-e[0])),
                         max_relative_energy_error=energy_error(model, sol.y),
                         rhs_evaluations=sol.nfev))
    return rows


def tolerance_study():
    model = model_for(3)
    state = np.r_[np.array([0.3, -0.2, 0.15]), np.zeros(3)]
    duration = 20
    reference = solve(model, state, duration, 2e-13, 2e-15)
    check = solve(model, state, duration, 1e-12, 1e-14)
    reference_disagreement = np.max(abs(reference.y[:3] - check.y[:3]))
    rows = []
    for rtol in (1e-5, 1e-6, 1e-7, 1e-8, 1e-9, 1e-10, 1e-11):
        atol = rtol / 100
        start = perf_counter()
        sol = solve(model, state, duration, rtol, atol)
        seconds = perf_counter() - start
        rows.append(dict(rtol=rtol, atol=atol,
                         max_angle_difference_rad=np.max(abs(sol.y[:3] - reference.y[:3])),
                         max_relative_energy_error=energy_error(model, sol.y),
                         rhs_evaluations=sol.nfev, runtime_s=seconds))
    return rows, reference_disagreement


def main():
    output = Path(__file__).resolve().parents[1] / "docs" / "phase-ii"
    output.mkdir(parents=True, exist_ok=True)
    for name, study in (("period", period_study), ("equations", equation_study),
                        ("energy", energy_study)):
        rows = study()
        write_csv(output / f"{name}.csv", rows)
        print(name, rows, flush=True)
    rows, disagreement = tolerance_study()
    write_csv(output / "tolerance.csv", rows)
    print("tolerance", rows, flush=True)
    (output / "environment.json").write_text(json.dumps({
        "numpy": np.__version__, "scipy": scipy.__version__,
        "reference_angle_disagreement_rad": float(disagreement),
        "default_rtol": DEFAULT_RTOL, "default_atol": DEFAULT_ATOL,
        "gravity_m_s2": G
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
