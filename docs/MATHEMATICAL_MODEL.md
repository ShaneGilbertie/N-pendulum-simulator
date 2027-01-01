# Mathematical model

The system consists of $n$ point masses $m_i>0$ connected by massless rigid rods of lengths $\ell_i>0$, with a fixed pivot, frictionless joints, and uniform gravity $g$. The motion is planar, undamped, and unforced. Angles $\theta_i$ are measured from the downward vertical in an inertial frame.

## Geometry and Lagrangian

For bob $k$,

$$
x_k=\sum_{i=1}^{k}\ell_i\sin\theta_i,\qquad
y_k=-\sum_{i=1}^{k}\ell_i\cos\theta_i.
$$

Define the cumulative mass and symmetric coefficient

$$
M_i=\sum_{k=i}^{n}m_k,\qquad C_{ij}=M_{\max(i,j)}\ell_i\ell_j.
$$

Differentiating the bob positions and summing over masses gives the kinetic and potential energies

$$
T=\frac12\sum_{i=1}^{n}\sum_{j=1}^{n}
C_{ij}\dot\theta_i\dot\theta_j\cos(\theta_i-\theta_j),
\qquad
U=-g\sum_{i=1}^{n} M_i\ell_i\cos\theta_i.
$$

The Lagrangian is $L=T-U$. Substituting into the Euler–Lagrange equations gives the coupled equations of motion.

## Generalized equation

$$
A_{ij}=C_{ij}\cos(\theta_i-\theta_j)
$$

$$
V_i=\sum_{j=1}^{n}C_{ij}\dot\theta_j^2\sin(\theta_i-\theta_j)
$$

$$
G_i=M_i g\ell_i\sin\theta_i
$$

Thus, for each $i=1,\ldots,n$,

$$
\sum_{j=1}^{n}A_{ij}\ddot\theta_j+V_i+G_i=0.
$$

In matrix form, $A\ddot{\boldsymbol\theta}+V+G=0$. The cumulative mass uses the larger of the two indices; the squared angular velocity is indexed by the summed index $j$, rather than $i$.

![Expanded acceleration equation](generalized-equation.svg)

## Numerical integration

With $\boldsymbol\omega=\dot{\boldsymbol\theta}$, the state is $\mathbf z=(\boldsymbol\theta,\boldsymbol\omega)$. The implementation solves

$$
A\dot{\boldsymbol\omega}=-(V+G),\qquad
\dot{\boldsymbol\theta}=\boldsymbol\omega.
$$

The implementation uses `numpy.linalg.solve`, not an explicit matrix inverse. SciPy's `solve_ivp` integrates the $2n$-dimensional first-order system with DOP853, relative tolerance $10^{-9}$ and absolute tolerance $10^{-11}$.

## Energy diagnostic

For the idealized model, the exact dynamics conserve

$$
E=T+U=\tfrac12\boldsymbol\omega^T A\boldsymbol\omega
-g\sum_{i=1}^nM_i\ell_i\cos\theta_i.
$$

Numerical integration may introduce energy drift. The existing triple-pendulum test checks the range of sampled energies over a specific five-second trajectory. This is a limited check, not proof of long-time stability or accuracy for arbitrary initial conditions.
