# N-pendulum simulator

A generalized N-pendulum model derived by hand using Lagrangian mechanics and implemented in Python with numerical integration. Rather than writing separate equations for every number of pendulums, the model constructs a coupled system for an arbitrary number of links.

The project connects the mathematical formulation of a serial pendulum to an interactive desktop simulation. It uses NumPy for linear algebra, SciPy for numerical integration, Tkinter for configuration, and pygame-ce for rendering.

## The finish line 
 
The goal is to verify that, for massless rods of fixed length l with point masses subdivided among the pendulums (i.e not increasing mass as you increase the number of pendulums, evenly divided among the bobs), with no friction in a 2-D plane with no damping or external forcing unless specified, the resulting continuum resembles a wave equation both energetically and mathematically.  Logic dictates this truth, but whether it is true remains to be seen.


For the continuum study, both total mass and total length are held fixed: each link has mass $M/N$ and length $L/N$. The original desktop configuration remains unchanged.

## Mathematical model

The equations of motion are expressed in matrix form:

$$
A(\boldsymbol{\theta})\ddot{\boldsymbol{\theta}}+
V(\boldsymbol{\theta},\dot{\boldsymbol{\theta}})+G(\boldsymbol{\theta})=0.
$$

<p align="center">
  <img src="docs/generalized-equation.svg" width="520" alt="Expanded generalized N-pendulum acceleration equation">
</p>

Here, the mass matrix $A$ depends on the configuration, $V$ collects the velocity-dependent terms, and $G$ describes gravity. At each evaluation, the code solves the linear system for angular accelerations without explicitly inverting the mass matrix. The resulting first-order system is integrated using SciPy's adaptive DOP853 method.

See [the mathematical model](docs/MATHEMATICAL_MODEL.md) for the assumptions, indexed equations, and energy diagnostic.

## Running the simulator

Install Python 3 with Tkinter available. In a terminal, clone the repository and install the dependencies:

```bash
git clone https://github.com/ShaneGilbertie/N-pendulum-simulator.git
cd N-pendulum-simulator
python -m venv .venv
```

Activate the virtual environment with `.venv\Scripts\activate` in Windows Command Prompt, `.venv\Scripts\Activate.ps1` in PowerShell, or `source .venv/bin/activate` on macOS/Linux. Then run:

```bash
python -m pip install -r requirements.txt
python main.py
```

The setup window accepts 1–50 pendulums, simulation duration, playback speed, initial angle, and initial angular velocity. The desktop application uses equal masses and independently randomized rod lengths between 0.65 and 1.35 m. The underlying mathematical model accepts arbitrary positive masses and lengths.

| Control | Action |
| --- | --- |
| Space | Pause or resume |
| R | Reset playback |
| C | Return to configuration and regenerate the system |
| + / - | Change playback speed |

The numerical trajectory is computed before playback. The UI limit is not a mathematical limit or a performance guarantee.

## Verification

```bash
python -m pytest -q
```

The existing tests check reproducible randomized lengths, the single-pendulum limit, double-pendulum matrix terms, and triple-pendulum integration with energy conservation. These serve as baseline checks, not a comprehensive numerical benchmark.

## Repository structure

```text
main.py                    Desktop setup and visualization
pendulum/
  model.py                 Lagrangian model and energy
  integrator.py            Adaptive numerical integration
tests/
  test_model.py            Existing verification checks
docs/
  MATHEMATICAL_MODEL.md    Model and equation notes
  generalized-equation.svg Expanded acceleration equation
  ROADMAP.md               Planned numerical investigations
requirements.txt           Python dependencies
```

## Research progress

The current investigation is titled **Nonlinear Dynamics and Emergent Continuum Behavior in Generalized N-Pendulum Systems**.

- [Research log](docs/RESEARCH_LOG.md) — dated development notes, mathematical results, and next questions.
- [Phase II verification results](docs/phase-ii/README.md) — reproducible experiments, raw CSV data, and figures.
- [Aligned-chain conditioning derivation](docs/phase-ii/CONDITIONING.md).

## Further work

Initial numerical verification has been completed. The next phase investigates sensitivity to initial conditions and nonlinear dynamics. See the [roadmap](docs/ROADMAP.md). Experimental results will be added as they are produced and verified.

**Author:** Shane Gilbertie
