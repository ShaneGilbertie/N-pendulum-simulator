"""Generate a compact overview from the recorded Phase II CSV datasets."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1] / "docs" / "phase-ii"


def load(name):
    return np.genfromtxt(ROOT / (name + ".csv"), delimiter=",", names=True)


def main():
    plt.rcParams.update({"font.size": 11, "svg.fonttype": "none",
                         "axes.spines.top": False, "axes.spines.right": False,
                         "axes.grid": True, "grid.alpha": 0.2})
    fig, axs = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
    purple, orange = "#69448e", "#ba742f"
    p = load("period")
    ax = axs[0, 0]
    ax.plot(p["angle_deg"], p["numerical_period_s"], "o-", color=purple, label="Numerical")
    ax.plot(p["angle_deg"], p["leading_correction_s"], "--", color=orange, label="Leading correction")
    ax.plot(p["angle_deg"], p["linear_period_s"], ":", color="#686868", label="Linear")
    ax.set(title="Amplitude-dependent period", xlabel="Initial angle (degrees)", ylabel="Period (s)")
    ax.legend(frameon=False, fontsize=9)
    c = load("conditioning")
    ax = axs[0, 1]
    ax.loglog(c["links"], c["aligned_condition"], "o-", color=purple, label="Aligned")
    ax.loglog(c["links"], 16/np.pi**2*c["links"]**2, "--", color=orange, label="Asymptotic")
    ax.set(title="Mass matrix conditioning", xlabel="Links", ylabel="Spectral condition number")
    ax.legend(frameon=False, fontsize=9)
    t = load("tolerance")
    ax = axs[1, 0]
    ax.loglog(t["rtol"], t["max_angle_difference_rad"], "o-", color=purple, label="Angle (rad)")
    ax.loglog(t["rtol"], t["max_relative_energy_error"], "s--", color=orange, label="Relative energy")
    ax.set(title="Tolerance convergence", xlabel="Relative tolerance", ylabel="Maximum observed difference")
    ax.legend(frameon=False, fontsize=9)
    s = load("scaling")
    ax = axs[1, 1]
    ax.loglog(s["links"], s["median_runtime_s"], "o-", color=purple)
    ax.set(title="Fixed mass and length scaling", xlabel="Links", ylabel="Median runtime (s)")
    fig.savefig(ROOT / "verification.svg", metadata={"Date": None}, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
