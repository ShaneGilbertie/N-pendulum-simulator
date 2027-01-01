# Planned numerical investigations

The initial release contains the existing desktop implementation and verification checks. The following are proposed experiments, not completed studies.

- [ ] Compare numerical trajectories against the single-pendulum limit.
- [ ] Evaluate energy error over longer integrations and a range of initial conditions.
- [ ] Study the effect of integration tolerances on accuracy and computational cost.
- [ ] Investigate sensitivity to small perturbations in the initial angles or angular velocities.
- [ ] Measure computational scaling as the number of links increases.
- [ ] Preserve experiment scripts, parameters, plots, and reproducible run instructions.

For each completed investigation, record the question, physical assumptions, masses and lengths, initial conditions, solver configuration, metrics, results, and limitations. Add experimental results only after the runs have been carried out and checked.

The existing DOP853 implementation remains the reference solver for this initial version.
