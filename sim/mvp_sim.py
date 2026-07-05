#!/usr/bin/env python3
"""MVP torque/phasing simulation for the rolling-phased multi-screw CI engine concept.

Answers the paper's three MVP questions (section 5):
  (a) torque flatness: does R-rolling beat R-single at equal delivered energy?
  (b) control window: actionable frames between pocket events at T_f (floor)?
  (c) information recoverability: regime + front position from ripple trace?

Model (assumptions stated explicitly):
  - Single lumped shaft inertia; speed held quasi-constant for the torque
    metric (torque ripple read directly from the impulse train; speed ripple
    reported from one forward integration as a cross-check).
  - Each pocket ignition delivers a raised-cosine torque pulse of fixed
    angular duration; amplitude scales so total energy per revolution is
    EQUAL across regimes (the equal-delivered-energy condition of question a).
  - Regimes (paper section 5.2):
      R-single  : 1 event/rev/screw (all pocket energy in one pulse)
      R-regional: 2 regional groups/rev/screw
      R-rolling : all P pockets fire evenly phased; screws offset half a
                  pocket pitch (the phasing control surface at work)
Validation: `python3 sim/mvp_sim.py` reproduces the paper's results
tables deterministically (no RNG).
"""

import numpy as np

# --- parameters (symbol table per sim-scaffold section 6) ---
N_SCREWS = 2
P_POCKETS = 8                 # pockets per screw per revolution
RPM = 3000.0                  # target speed
OMEGA = RPM / 60.0 * 2 * np.pi  # rad/s
F_REV = RPM / 60.0            # rev/s
BURN_ANGLE = np.deg2rad(30.0) # pulse angular duration
E_REV = 1.0                   # normalized energy per screw per revolution
J = 0.5                       # kg m^2 lumped inertia (cross-check only)
T_F_TYP = 200e-6              # control frame, latency floor typical (paper section 4)
T_F_WORST = 1e-3              # control frame, floor worst-case
GRID = 200_000                # samples per revolution (angular grid)

theta = np.linspace(0.0, 2 * np.pi, GRID, endpoint=False)


def pulse_train(event_angles, energy_per_event):
    """Total torque vs shaft angle: raised-cosine pulses at event angles.

    Pulse shape tau(x) = A/2 * (1 - cos(2 pi x / BURN_ANGLE)), x in [0, BURN_ANGLE];
    integral = A * BURN_ANGLE / 2 = energy_per_event  =>  A = 2 E / BURN_ANGLE.
    """
    tau = np.zeros_like(theta)
    amp = 2.0 * energy_per_event / BURN_ANGLE
    for a0 in event_angles:
        x = (theta - a0) % (2 * np.pi)
        mask = x < BURN_ANGLE
        tau[mask] += 0.5 * amp * (1 - np.cos(2 * np.pi * x[mask] / BURN_ANGLE))
    return tau


def regime_events(regime):
    """Event angles (all screws combined) + per-event energy, equal E/rev."""
    if regime == "R-single":
        per_screw = [0.0]
    elif regime == "R-regional":
        per_screw = [0.0, np.pi]
    elif regime == "R-rolling":
        per_screw = list(np.arange(P_POCKETS) * 2 * np.pi / P_POCKETS)
    else:
        raise ValueError(regime)
    energy = E_REV / len(per_screw)
    events = []
    for s in range(N_SCREWS):
        # rolling: screws offset half a pocket pitch (phasing control surface)
        offset = (np.pi / P_POCKETS) * s if regime == "R-rolling" else \
                 (np.pi / len(per_screw)) * s
        events += [(a + offset) % (2 * np.pi) for a in per_screw]
    return sorted(events), energy


def ripple(tau):
    return (tau.max() - tau.min()) / tau.mean()


def speed_ripple(tau):
    """Forward-integrate J dw/dt = tau - mean(tau) over one rev; report dw/w."""
    dt = (1.0 / F_REV) / GRID
    dw = np.cumsum(tau - tau.mean()) * dt / J
    return (dw.max() - dw.min()) / OMEGA


def dominant_order(tau):
    """FFT order (cycles/rev) with the largest magnitude, ignoring DC."""
    mag = np.abs(np.fft.rfft(tau - tau.mean()))
    return int(np.argmax(mag[1:]) + 1)


def front_phase_error(tau, events):
    """Recover rolling-front position from the phase of the pocket-order
    harmonic. The phase locates pulse CENTERS; subtracting the known
    half-burn offset yields pulse starts (the front). Returns (raw error
    without the correction, corrected error), degrees, mod event spacing."""
    order = len(events)
    spacing = 2 * np.pi / order
    spec = np.fft.rfft(tau - tau.mean())
    center = (-np.angle(spec[order]) / order) % spacing
    true_first = min(events) % spacing

    def err_of(recovered):
        e = abs(recovered % spacing - true_first)
        return np.rad2deg(min(e, spacing - e))

    corrected = center - BURN_ANGLE / 2.0
    return err_of(center), err_of(corrected)


def main():
    print(f"# MVP sim run — {N_SCREWS} screws x {P_POCKETS} pockets, {RPM:.0f} RPM, "
          f"burn {np.rad2deg(BURN_ANGLE):.0f} deg, grid {GRID}")
    print()
    results = {}
    for regime in ("R-single", "R-regional", "R-rolling"):
        events, e = regime_events(regime)
        tau = pulse_train(events, e)
        n_events = len(events)
        event_rate = n_events * F_REV
        inter_event = 1.0 / event_rate
        results[regime] = dict(
            events=n_events, ripple=ripple(tau),
            speed_ripple=speed_ripple(tau),
            frames_typ=inter_event / T_F_TYP,
            frames_worst=inter_event / T_F_WORST,
            order=dominant_order(tau),
            tau=tau, ev=events,
        )
        r = results[regime]
        print(f"{regime:11s} events/rev={n_events:3d}  torque ripple={r['ripple']:8.3f}  "
              f"speed ripple={r['speed_ripple']:.2e}  "
              f"frames/event typ={r['frames_typ']:6.1f} worst={r['frames_worst']:5.2f}  "
              f"dominant order={r['order']}")

    print()
    # (a) flatness
    ratio = results["R-single"]["ripple"] / results["R-rolling"]["ripple"]
    print(f"(a) ripple R-single / R-rolling = {ratio:.1f}x  "
          f"(regional/rolling = {results['R-regional']['ripple']/results['R-rolling']['ripple']:.1f}x)")
    # (b) control window
    r = results["R-rolling"]
    print(f"(b) R-rolling inter-event = {1e3/(r['events']*F_REV):.3f} ms -> "
          f"{r['frames_typ']:.1f} frames at T_f=200us, {r['frames_worst']:.2f} at T_f=1ms")
    # (c) recoverability
    orders = {k: v["order"] for k, v in results.items()}
    sep = len(set(orders.values())) == len(orders)
    raw, corr = front_phase_error(results["R-rolling"]["tau"], results["R-rolling"]["ev"])
    print(f"(c) dominant orders {orders} -> regimes separable by spectrum: {sep}; "
          f"rolling front from order-{results['R-rolling']['events']} phase: "
          f"raw {raw:.2f} deg (half-burn systematic), corrected {corr:.4f} deg")


if __name__ == "__main__":
    main()
