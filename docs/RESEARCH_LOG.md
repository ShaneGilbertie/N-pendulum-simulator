# Research log

**Nonlinear Dynamics and Emergent Continuum Behavior in Generalized N-Pendulum Systems**

Shane Gilbertie

## 2027-01-01 — Research direction and baseline

I want to investigate whether recognizable collective behavior can emerge in a chaotic pendulum chain and whether an increasingly fine discretization of the chain approaches the mathematics and energy of a hanging rope. My starting point is the generalized Lagrangian model I derived by hand and the original Python simulator.

I have separated the investigation into mathematical verification, numerical verification, nonlinear dynamics, collective behavior, and continuum comparison. Increasing N alone is not a continuum limit: I need to hold the total length and mass fixed, taking each link length to be L/N and each point mass to be M/N. For the continuum comparison I will start with smooth initial states and small transverse motion. A rope cannot sustain compression in the same way as a rigid rod, so the correspondence at large amplitudes is an open question.

## 2027-01-01 — Phase I: mathematical foundations

I reviewed the generalized kinetic and potential energies and the properties of the mass matrix. For the double pendulum, the first leading principal minor is positive and the determinant is

$$
m_2\ell_1^2\ell_2^2[m_1+m_2\sin^2(\theta_1-\theta_2)]>0.
$$

The general argument uses the kinetic energy: if the angular velocity vector is not zero, its first nonzero component gives a bob with nonzero Cartesian velocity. Thus the quadratic form of the mass matrix is strictly positive. This establishes invertibility for finite N with strictly positive masses and lengths.

The generalized energy function and Euler–Lagrange equations give dE/dt = -∂L/∂t = 0 because the idealized Lagrangian has no explicit time dependence. This gives me an important verification criterion for the code.

I also reviewed the Riemann-sum argument that links the discrete energies to their continuous integral expressions, provided the discrete fields converge appropriately. This is not yet proof of convergence of the dynamics. I will return to that distinction in the continuum phase.

## 2027-01-01 — Phase II: initial numerical verification

I wanted an analytical and numerical baseline before attempting to analyze chaos.

- The single-pendulum period was compared with the exact nonlinear elliptic-integral expression for nine initial angles from 1 to 170 degrees. The maximum relative difference was approximately 1.56e-10. I can clearly distinguish the amplitude-dependent period from the linear approximation.
- The generalized matrix terms were cross-checked against an independent Cartesian Jacobian formulation for 250 randomized states spanning 1, 2, 3, 5 and 10 links. All passed, with a maximum absolute term difference of 2.84e-14.
- In 30-second runs, the largest sampled relative energy deviation across the tested chains was below 9e-9.
- The 20-second three-link tolerance sweep showed smaller trajectory and energy differences but increased solver evaluations at tighter tolerances.

The recorded computational results support the existing equations and solver in the tested regimes, not for all initial conditions and time intervals. The original four verification checks also passed.

## 2027-01-01 — Phase II: long-time stability, conditioning, and scaling

I wanted to know whether the accuracy seen over short runs persists over longer times, especially as the energy and number of links increase.

The single pendulum was integrated for 200 seconds, with a maximum relative energy deviation of 2.65e-8 at the default tolerances. The low-energy triple pendulum exhibited similarly small energy deviations and a maximum angular difference of 2.30e-7 rad when compared with a tighter integration over 100 seconds.

The higher-energy triple pendulum was different: despite keeping relative energy deviation near 1e-8, its default- and tight-tolerance trajectories differed by nearly pi radians. I consider this a particularly interesting result. Conservation of energy is not enough to establish trajectory accuracy, and numerical divergence alone does not establish physical chaos. I will investigate genuine initial-condition sensitivity separately.

For the uniform chain with total length and mass fixed, I considered mass-matrix conditioning in the aligned configuration. The matrix can be reversed in index order to obtain a scalar multiple of the matrix min(i,j). The inverse is a first-difference tridiagonal system, giving an exact spectrum and the asymptotic relation

$$
\kappa_2(A)\sim\frac{16}{\pi^2}N^2.
$$

The computed condition numbers agree with the formula through N=512; at N=512 the condition number is about 425,799. The general mass matrix is positive definite, but that does not imply uniformly good conditioning as resolution grows.

Finally, I used a fixed 1 kg, 1 m chain with a smooth initial angular profile and tested 4 to 64 links. At 64 links, the solver required 17,561 right-hand-side evaluations to integrate 2 seconds, compared with 1,763 for 4 links. Median measured runtime increased from about 0.076 s to 3.31 s. This is a machine-dependent cost measurement and the initial profile is not intended as a chaotic example.

The scripts, raw CSV data, and a summary figure are in [the Phase II results](phase-ii/README.md). I am keeping numerical observations separate from theoretical claims, and the original desktop model is unchanged.

### Next: Phase III — Nonlinear dynamics

I want to investigate whether nearby initial conditions diverge in a way that can be quantified, and whether energy conservation and collective structure persist during irregular motion. My first experiment will compare trajectories that differ only by controlled initial perturbations and vary the solver tolerances. I will then investigate finite-time Lyapunov estimates, their dependence on the state-space norm and initial energy, and the distinction between transient growth and sustained chaos.
