#!/usr/bin/env python3
"""Parameter sweep — speed/pocket-count envelope (paper sections 5.3-5.4).

Extends mvp_sim.py's single operating point to the envelope: torque ripple vs pocket count (angular-domain, speed-independent) and
control frames-per-event vs speed x pockets at both floor values.
Deterministic; `python3 sim/sweep.py` reproduces the tables.
"""

import numpy as np
import mvp_sim as m


def rolling_ripple(p_pockets):
    events = []
    for s in range(m.N_SCREWS):
        offset = (np.pi / p_pockets) * s
        events += [(a + offset) % (2 * np.pi)
                   for a in np.arange(p_pockets) * 2 * np.pi / p_pockets]
    tau = m.pulse_train(sorted(events), m.E_REV / p_pockets)
    return m.ripple(tau)


def main():
    print("# Sweep 1 — R-rolling torque ripple vs pocket count (speed-independent)")
    print("pockets/screw | events/rev | ripple")
    for p in (4, 6, 8, 12, 16):
        print(f"{p:13d} | {m.N_SCREWS*p:10d} | {rolling_ripple(p):6.3f}")

    print()
    print("# Sweep 2 — R-rolling control frames per pocket event")
    print("(frames = inter-event time / T_f; >=1 required for per-event correction)")
    header = "RPM   | " + " | ".join(f"P={p:2d} @200us  @1ms" for p in (6, 8, 12))
    print(header)
    for rpm in (1500, 3000, 6000, 9000):
        f_rev = rpm / 60.0
        cells = []
        for p in (6, 8, 12):
            rate = m.N_SCREWS * p * f_rev
            t = 1.0 / rate
            cells.append(f"{t/200e-6:7.1f}  {t/1e-3:5.2f}")
        print(f"{rpm:5d} | " + " | ".join(cells))

    print()
    print("# Boundary: max RPM keeping >=1 frame/event")
    for p in (6, 8, 12):
        for tf, name in ((200e-6, "200us"), (1e-3, "1ms")):
            rpm_max = 60.0 / (m.N_SCREWS * p * tf)
            print(f"P={p:2d}, T_f={name:>5s}: {rpm_max:8.0f} RPM")


if __name__ == "__main__":
    main()
