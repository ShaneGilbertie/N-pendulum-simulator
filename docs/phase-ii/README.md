# Phase II — Numerical verification (initial experiments)

Reproduce from the repository root:

```bash
python -m experiments.phase_ii_verification
```

The study uses the original model unchanged. SciPy's DOP853 is called directly to vary tolerances and detect zero crossings. Outputs are CSV files; runtime depends on hardware. All reported energy errors are evaluated relative to the initial mechanical energy above the downward equilibrium.

## Period and amplitude

For one 1 m, 1 kg pendulum released from rest, energy conservation gives the exact libration period
`T = 4 sqrt(l/g) K(sin(theta0/2)^2)`, where K is the complete elliptic integral of the first kind in parameter notation (SciPy conventions). The linear period is 2.006066681 s. The leading small-amplitude correction is `T0 (1 + theta0^2/16)` with angles in radians. The numerical period is four times the first downward zero-crossing time. The sweep from 1 to 170 degrees agrees with the exact period to a maximum relative difference of approximately 1.56e-10. No rotations or exactly upright equilibria are included.

## Independent algebraic check

Project Newton's equations into generalized coordinates using a Cartesian position Jacobian and centripetal acceleration. Compare the resulting mass matrix, velocity vector, and gravitational vector against the model. Fifty deterministic random states per link count (1, 2, 3, 5, 10; positive, unequal masses and lengths) passed the comparison at absolute and relative tolerances of 1e-12. This is a sampled consistency check, not a proof for all configurations.

## Energy

The 30-second integrations use equal unit masses and rod lengths, zero initial angular velocities, and angles linearly spaced from 0.3 to -0.2 radians (for one link, 0.3 radians). Energy is independently evaluated using Cartesian velocities and bob heights; the result agrees with the model's energy after shifting its equilibrium reference. All five trajectories exhibit maximum sampled relative energy deviations below 9e-9 at the default DOP853 tolerances. Mass and length increase with link count here, so these runs are not a continuum-limit test or a controlled comparison of error versus link count.

## Solver tolerances

A three-link system with initial angles [0.3, -0.2, 0.15] radians, zero velocities, and unit masses/lengths is integrated over 20 s. Compare all angles at 3,001 common time samples against DOP853 at rtol=2e-13, atol=2e-15. The reference is numerical, not exact; a second tightly integrated trajectory estimates reference uncertainty (see environment.json). Decreasing tolerances reduces the measured angle and energy errors, while increasing RHS evaluations. This test does not establish long-time stability or accuracy for chaotic trajectories.

## Next work

Longer simulations at varied initial energies, conditioning of the mass matrix, computational scaling under fixed mass and length, and sensitivity to initial conditions. Do not interpret the present results as evidence of chaos or of the continuum limit.

## Extended Phase II verification

Run `python -m experiments.phase_ii_scaling` to reproduce the additional studies. The model and original desktop integrator remain unchanged.

### Long-time stability

The 1-link, low-amplitude case is integrated for 200 s; the two 3-link cases for 100 s. Initial angles in radians are [0.3], [0.3, -0.2, 0.15] and [1.5, -1.3, 0.8], respectively, all initially at rest. Masses and lengths are each 1 kg and 1 m; the last case is higher energy. The tighter numerical reference uses rtol=1e-11 and atol=1e-13. All results conserve energy well, but the high-energy triple pendulum has a maximum wrapped angular difference of 3.141 rad between default and tighter tolerances. This is not proof of chaos: a controlled perturbation experiment and numerical convergence study are required. It demonstrates that conserved energy does not alone validate a trajectory.

### Conditioning

For fixed total mass and length (1 kg, 1 m), the aligned uniform chain has an exact spectrum as derived in [CONDITIONING.md](CONDITIONING.md). Numerical eigenvalues through N=512 agree with this spectrum (maximum relative difference 1.60e-12). Its condition number scales asymptotically as (16/pi^2) N^2. A separate smooth curved configuration provides a finite set of additional observations, not a general theorem.

### Fixed-length and mass scaling

The model is tested at N=4,8,16,32,64, with link masses 1/N kg and lengths 1/N m. Initial angles sample the smooth profile theta(s)=0.2 sin(pi s/L) at link midpoints, with all velocities zero. Each system is integrated for 2 s (401 output samples), three repetitions per link count, with the original DOP853 tolerances. Median run time grows from 0.076 s at N=4 to 3.31 s at N=64 in this environment. RHS evaluations grow from 1,763 to 17,561, and maximum sampled relative energy deviation stays below 4e-10. These timings are machine-dependent. The tip's peak transverse displacement changes with resolution; convergence to the rope PDE has not yet been established. The test is neither a chaotic-regime benchmark nor a complete continuum convergence study.

### Figures

The CSV data are authoritative. To regenerate the summary figure, install Matplotlib (optional) and run:

```bash
python -m pip install matplotlib
python -m experiments.plot_phase_ii
```

![Phase II numerical verification](verification.svg)
