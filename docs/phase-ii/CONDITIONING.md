# Mass-matrix conditioning for an aligned uniform chain

Let total mass and length be M and L; each link has mass M/N and length L/N. At an aligned configuration, the cosine differences are all one. The matrix has entries

$$
A_{ij}=\frac{ML^2}{N^3}(N+1-\max(i,j)).
$$

Reverse the order of indices. The resulting matrix is the scalar factor $ML^2/N^3$ times $B_{ij}=\min(i,j)$. If $S$ is the lower triangular matrix with all entries on and below the diagonal equal to one, then $B=SS^T$. The inverse $S^{-1}$ is the first-difference matrix (ones on the diagonal, minus ones immediately below it). Hence $B^{-1}=S^{-T}S^{-1}$ is tridiagonal, with diagonal entries 2 except the final entry 1 and adjacent off-diagonal entries -1.

Solving this difference eigenvalue problem gives

$$
\mu_k=4\sin^2\left(\frac{(2k-1)\pi}{4N+2}\right),
\qquad k=1,\ldots,N.
$$

The aligned mass-matrix eigenvalues are consequently

$$
\lambda_k=\frac{ML^2}{N^3\mu_k}.
$$

The extreme eigenvalues therefore scale as $\lambda_{\max}\sim 4ML^2/(\pi^2 N)$ and $\lambda_{\min}\sim ML^2/(4N^3)$, and

$$
\boxed{\kappa_2(A)\sim\frac{16}{\pi^2}N^2.}
$$

The condition number is independent of the overall factor $ML^2/N^3$. It grows without bound even though the finite-dimensional matrix is positive definite at every N. This result is exact asymptotically **for aligned configurations and uniform discretization**; it is not a claim that every nonlinear configuration has the same spectrum. The numerical study also samples one smooth curved configuration, with absolute angles $0.2\sin(\pi(i-1/2)/N)$ radians.

The exact smallest and largest eigenvalues were compared with the numerical spectrum through N=512. This motivates monitoring conditioning when solving for angular acceleration. It does not prove or disprove convergence of the physical chain.
