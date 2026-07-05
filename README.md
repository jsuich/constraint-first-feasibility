# Constraint-First Feasibility Analysis of Control-Limited Machine Concepts

**A worked study of a rolling-phased multi-screw compression-ignition engine.**

Joshua P. Suich · [ORCID 0009-0000-0827-467X](https://orcid.org/0009-0000-0827-467X)

**New here? [Start with the plain-language article](ARTICLE.md)** — five
minutes, no engineering background needed.

📄 **[Read the full paper](paper/constraint-first-feasibility-whitepaper.md)**

## What this is

Feasibility studies of novel machines usually start with the machine —
geometry, thermodynamics, CFD — and treat control as an integration detail.
For *control-limited* concepts, that ordering spends the most expensive
analysis first and defers the cheapest kill-test to last. This paper inverts
the ordering:

1. **Compute the control-loop latency floor first** — a stage budget over the
   sensing chain, verified against real datasheets (~200 µs typical / ~1 ms
   worst-case; the analog front end owns it).
2. **Reduce the concept's control demand to event-rate arithmetic** against
   that floor.
3. **Only then simulate**, at the coarsest granularity that can falsify the
   concept's core claims.

Run on a rolling-phased screw-engine concept, the method produced three
decision-grade results in two analyst-days, with no geometry or combustion
modeling:

- **Torque flatness:** rolling ignition phasing is 11.3× flatter than
  single-event firing at equal delivered energy — and Hann-shaped torque
  pulses tile to *exactly constant* torque when the burn angle is an integer
  multiple (≥2) of the firing pitch (the constant-overlap-add condition from
  signal processing, governing combustion scheduling).

  ![Torque overlay and tiling condition](paper/figures/f2-torque-overlay.png)

- **Control envelope:** the sensing chain — not processor speed — restricts
  control to per-event feed-forward correction and sets a hard speed ceiling
  per pocket count.

  ![Control envelope](paper/figures/f3-control-envelope.png)

- **Diagnostics:** ignition regime and rolling-front position are recoverable
  from a single vibration channel by harmonic-order analysis — exactly,
  in-model, after correcting one deterministic geometric offset.

The engine concept is published as a **concept study, not a claimed
invention** — the author is not pursuing the hardware, and §9 of the paper is
an explicit invitation to take it.

## Reproduce everything

```bash
python3 sim/mvp_sim.py    # results tables (deterministic, numpy only)
python3 sim/sweep.py      # ripple-vs-pockets + control-envelope sweeps
python3 sim/figures.py    # regenerates the paper's three figures (matplotlib)
```

Every number in the paper comes from these scripts or carries a datasheet
citation. No random seeds, no configuration: a clean checkout reproduces the
paper.

## License

Code (`sim/`): MIT. Paper text and figures (`paper/`): CC BY 4.0.
Cite as: J. P. Suich, "Constraint-First Feasibility Analysis of
Control-Limited Machine Concepts, with a Worked Study of a Rolling-Phased
Multi-Screw Compression-Ignition Engine," 2026.
