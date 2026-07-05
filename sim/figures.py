#!/usr/bin/env python3
"""Generate the paper's three figures from the simulation.

F1 — concept schematic (stylized): rotors, pockets, rolling front, phase DOF.
F2 — torque-vs-angle overlay (three regimes) + COLA tiling panel (P=12 vs 16).
F3 — control envelope: frames/event vs RPM for P=6/8/12 at both floors.

Deterministic. Output: ../paper/figures/f{1,2,3}-*.png (300 dpi).
"""

import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle, Rectangle

import mvp_sim as m

OUT = os.path.join(os.path.dirname(__file__), "..", "paper", "figures")
os.makedirs(OUT, exist_ok=True)
DPI = 300


def f1_schematic():
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")

    for y0, label, direction in ((3.55, "rotor A", 1), (1.65, "rotor B", -1)):
        ax.add_patch(Rectangle((1.2, y0), 6.4, 1.1, fill=False, lw=1.5))
        # channel lines (helix suggestion)
        for i in range(9):
            x = 1.5 + i * 0.72
            ax.plot([x, x + 0.5 * direction], [y0 + 0.06, y0 + 1.04],
                    lw=0.8, color="0.55")
        ax.text(0.95, y0 + 0.55, label, ha="right", va="center", fontsize=10)
        # rotation arrows
        ax.add_patch(FancyArrowPatch((8.0, y0 + 0.9), (8.6, y0 + 0.55),
                                     arrowstyle="->", mutation_scale=14,
                                     connectionstyle=f"arc3,rad={0.4*direction}"))
    ax.text(8.75, 3.1, "counter-\nrotation", fontsize=8.5, va="center")

    # pockets along mesh line, rolling front highlighted
    n_pk = 8
    xs = np.linspace(1.75, 7.15, n_pk)
    for i, x in enumerate(xs):
        lit = i in (2, 3)
        ax.add_patch(Circle((x, 2.62), 0.21,
                            facecolor="#d95f02" if lit else "white",
                            edgecolor="k", lw=1.1, zorder=5))
    ax.annotate("combustion pockets\n(formed at the mesh)", (xs[6], 2.62),
                xytext=(8.15, 1.95), fontsize=8.5,
                arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("rolling ignition front", (xs[2] + 0.2, 2.85),
                xytext=(2.1, 5.55), fontsize=9,
                arrowprops=dict(arrowstyle="->", lw=0.9, color="#d95f02"),
                color="#d95f02")

    # phase actuator
    ax.add_patch(FancyArrowPatch((4.4, 0.75), (5.6, 0.75), arrowstyle="<->",
                                 mutation_scale=13, color="#1b6ca8"))
    ax.text(5.0, 0.38, r"inter-rotor phase $\varphi_\Delta$ (actuated DOF)",
            ha="center", fontsize=9, color="#1b6ca8")

    ax.set_title("F1 — Rolling-phased multi-screw CI engine (schematic, not to scale)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "f1-concept-schematic.png"), dpi=DPI)
    plt.close(fig)


def f2_torque_overlay():
    deg = np.rad2deg(m.theta)
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 5.6))

    for regime, color in (("R-single", "#7570b3"), ("R-regional", "#1b9e77"),
                          ("R-rolling", "#d95f02")):
        ev, e = m.regime_events(regime)
        tau = m.pulse_train(ev, e)
        a.plot(deg, tau / tau.mean(), lw=1.2, color=color,
               label=f"{regime} (ripple {m.ripple(tau):.2f})")
    a.axhline(1.0, color="0.6", lw=0.7, ls=":")
    a.set_xlim(0, 360); a.set_xlabel("shaft angle (deg)")
    a.set_ylabel("torque / mean")
    a.legend(fontsize=8, loc="upper right")
    a.set_title("Torque vs angle, equal delivered energy per revolution "
                "(2 screws x 8 pockets)", fontsize=10)

    # COLA tiling panel: P=12 exact vs P=16 residual (rolling regime)
    for p, color, ls in ((12, "#1b6ca8", "-"), (16, "#c02942", "--")):
        events = []
        for s in range(m.N_SCREWS):
            offset = (np.pi / p) * s
            events += [(x + offset) % (2 * np.pi)
                       for x in np.arange(p) * 2 * np.pi / p]
        tau = m.pulse_train(sorted(events), m.E_REV / p)
        b.plot(deg, tau / tau.mean(), lw=1.2, color=color, ls=ls,
               label=f"P={p}: burn/pitch = {np.rad2deg(m.BURN_ANGLE)/(360/(2*p)):.2f} "
                     f"-> ripple {m.ripple(tau):.3f}")
    b.axhline(1.0, color="0.6", lw=0.7, ls=":")
    b.set_xlim(0, 90); b.set_ylim(0.9, 1.1)
    b.set_xlabel("shaft angle (deg, zoomed)"); b.set_ylabel("torque / mean")
    b.legend(fontsize=8, loc="upper right")
    b.set_title("Tiling condition: burn angle = integer multiple (>=2) of firing pitch\n"
                "gives exactly constant torque", fontsize=10)

    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "f2-torque-overlay.png"), dpi=DPI)
    plt.close(fig)


def f3_envelope():
    rpm = np.linspace(500, 26000, 400)
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    colors = {6: "#1b9e77", 8: "#d95f02", 12: "#7570b3"}
    for p in (6, 8, 12):
        rate = m.N_SCREWS * p * rpm / 60.0
        ax.plot(rpm, 1 / (rate * 200e-6), color=colors[p], lw=1.4,
                label=f"P={p}, T_f=200 µs (typical floor)")
        ax.plot(rpm, 1 / (rate * 1e-3), color=colors[p], lw=1.4, ls="--",
                label=f"P={p}, T_f=1 ms (worst-case floor)")
    ax.axhline(1.0, color="k", lw=1.0)
    ax.text(20500, 1.08, "1 frame/event: per-event control ceiling", fontsize=8)
    ax.set_yscale("log"); ax.set_xlim(500, 26000); ax.set_ylim(0.08, 200)
    ax.set_xlabel("engine speed (RPM)")
    ax.set_ylabel("control frames per pocket event")
    ax.legend(fontsize=7.5, ncol=2)
    ax.set_title("F3 — Control envelope: frames/event vs speed (N=2 screws)",
                 fontsize=10)
    ax.grid(alpha=0.25, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "f3-control-envelope.png"), dpi=DPI)
    plt.close(fig)


if __name__ == "__main__":
    f1_schematic(); f2_torque_overlay(); f3_envelope()
    print("figures written to", os.path.abspath(OUT))
