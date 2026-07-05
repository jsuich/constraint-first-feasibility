# Constraint-First Feasibility Analysis of Control-Limited Machine Concepts, with a Worked Study of a Rolling-Phased Multi-Screw Compression-Ignition Engine

**Joshua P. Suich** · [ORCID 0009-0000-0827-467X](https://orcid.org/0009-0000-0827-467X) · July 2026 · draft v1

## Abstract

Feasibility studies of novel machine concepts conventionally begin with the
machine: geometry, thermodynamics, CFD. For concepts whose viability depends
on closed-loop control, this ordering spends the most expensive analysis
first and defers the cheapest kill-test — whether the control loop can run
fast enough — to last. We present a constraint-first feasibility method that
inverts the ordering: (1) compute the control-loop latency floor from a
stage-budget over the sensing chain, verified against device datasheets;
(2) reduce the concept's control demand to event-rate arithmetic against
that floor; (3) only then simulate, at the coarsest granularity that can
falsify the concept's core claims. We demonstrate the method on a
rolling-phased multi-screw compression-ignition engine concept, reaching
three decision-grade results in two analyst-days without geometry or
combustion modeling: (a) a torque-flatness rule — rolling ignition phasing
is 11.3× flatter than single-event firing at equal delivered energy, and
Hann-shaped torque pulses tile to *exactly constant* torque when burn
duration is an integer multiple (≥2) of the firing pitch (the angular
spacing between successive ignition events), a constant overlap-add
condition transplanted from signal processing; (b) a control
envelope — the sensing chain's ~200 µs–1 ms latency floor, not processor
speed, bounds the concept to per-event feed-forward correction and sets a
hard speed ceiling per pocket count; (c) a diagnostics result — ignition
regime and rolling-front position are recoverable from a single vibration
channel by harmonic-order analysis (exactly, in-model, after correcting one
deterministic geometric offset). The method's output is not a working
engine; it is an ordered account of what must be true, what is already
excluded, and where the binding constraint lives — before a dollar of
hardware analysis is spent.

## 1. Introduction

A new machine concept dies in one of two ways: quickly, against a constraint
that was checkable from the start, or slowly, after the constraint was
discovered beneath layers of invested analysis. The difference is ordering.

The conventional feasibility sequence for engine-like concepts runs
geometry → thermodynamics → CFD → controls: the control system is treated
as an integration detail, examined after the machine is designed. This
ordering is inherited from machines whose control demands were modest. It
fails silently for *control-limited* concepts — machines whose novel
behavior exists only inside a closed loop — because the analyses it front-
loads cannot falsify the concept, and the analysis that can is deferred.

This paper makes the inverted ordering explicit and demonstrates it end to
end. Contributions:

- **C1 (method).** A constraint-first feasibility procedure: stage-budgeted
  control-latency floor (datasheet-verified) → event-rate arithmetic →
  minimum-falsifying simulation, with an artifact discipline that makes
  every number third-party checkable (§2, §4).
- **C2 (flatness rule).** For distributed-ignition torque delivery: a
  quantitative flatness hierarchy across firing regimes at equal delivered
  energy, and an exact zero-ripple matching condition — Hann-shaped pulses
  tile to constant torque iff burn duration is an integer multiple (≥2) of
  the firing pitch — identified as the constant overlap-add (COLA)
  condition of signal processing, here governing combustion scheduling (§5).
- **C3 (control envelope).** The demonstration that for the studied concept
  the *analog front end* — sensor response plus conditioning settle — owns
  the latency floor, excludes scan-cycle controllers outright, restricts
  control to per-event feed-forward, and yields a closed-form speed ceiling
  per pocket count (§4, §5.4).
- **C4 (diagnostics).** Regime identification and ignition-front
  localization from one vibration channel via harmonic-order analysis;
  in-model recovery is exact once the deterministic half-burn phase offset
  is corrected (§6). Claimed narrowly, as an extension of standard
  misfire-localization art to a continuously positioned combustion front.

The engine concept itself (§3) is presented as a *hypothesis vehicle*: a
concept study, not a claimed invention. The author is not pursuing the
hardware; §9 is written as an explicit invitation.

## 2. The method: constraint-first ordering

**2.1 Decompose by validation regime, not by topic.** The feasibility
question is split into workstreams by *how each would be validated*:
COMPUTABLE (a number derivable from published device data), FORMALIZABLE
(a statement another analyst can verify without context), SIMULABLE (a
behavior checkable in a minimum model). Workstreams are then executed
fastest-validating, most-constraining first — the computable latency floor
before everything, because every downstream question consumes its number.
In the worked study, §4 is the computable workstream, §5–§6 the simulable,
and the definitions and conditions stated along the way (the layer model
of §4.3, the tiling condition of §5.3) the formalizable.

**2.2 Each workstream is a contract.** Domain (inputs accepted), co-domain
(outputs committed), entry constraint, named exit artifact, and a
validation method executable by a third party *without access to the
authors*. Numbers cite artifacts, never memory: once the floor artifact
exists, no downstream document may write "1 ms" — it cites the floor.

**2.3 Every number carries its assumption inline,** and a verification pass
against real datasheets is a scheduled step, not an aspiration. In the
worked study, the verification pass confirmed all five stage budgets (four
outright, one within range) and corrected one off-path claim by 2× (§4.2)
— the discipline caught its own overstatement.

**2.4 The simulation is sized to falsify, not to predict.** The model is
built at the coarsest granularity at which the concept's core claims could
fail, with model debts listed as named upgrades. Fidelity is spent only
after the concept survives.

The method's product is a decision structure: what is already established,
what is already excluded, which constraint binds, and what the next
falsifiable step costs.

## 3. The concept under study (hypothesis vehicle)

The rolling-phased multi-screw compression-ignition engine: two (or more)
counter-rotating screw rotors whose channels form a sequence of combustion
pockets; charge is admitted, compressed, and ignited pocket-by-pocket as
the screws rotate, so combustion *rolls* along the rotor rather than
occurring at a fixed station. Two features distinguish the configuration:

1. **Pocket topology as a control input.** Which pockets communicate
   pressure, and when, is set by channel geometry — an input table to the
   control problem, not merely a consequence of it.
2. **Inter-screw phase as an actuated degree of freedom.** The relative
   angle between rotors is continuously adjustable in operation (production
   cam phasers prove the actuator class is mature hardware). Because
   ignition is by compression, the shaft angle at which each pocket reaches
   its ignition condition is set by the meshing geometry; shifting the
   inter-rotor phase shifts the meshing schedule, and with it the angular
   pattern of ignition events — this is how phase commands the *rolling*
   regime below.

![Figure F1 — concept schematic](figures/f1-concept-schematic.png)

Figure F1 shows the configuration
schematically: two counter-rotating rotors, the pocket sequence formed at
the mesh, the rolling ignition front, and the phase degree of freedom.

The concept's attraction is torque quality: many small, phased combustion
events approximate continuous torque delivery. Its obvious risk is control:
each pocket event wants correction at event rate, and event rate rises with
both speed and pocket count. Whether the loop can close is therefore the
first question — which is exactly what the conventional ordering answers
last.

## 4. The latency floor

**4.1 Stage budget.** The control loop is measured sensor-input →
command-edge; physical actuation (injector opening, valve stroke) is
excluded by scope decision — it belongs to the actuation-dynamics budget,
not the loop's decision latency. Five serial stages, each carrying a
low/typical/high estimate with its assumption. Bandwidth figures convert
to time as response ≈ 1/(2·BW) for sensors and settle ≈ 5τ, τ = 1/(2π·f_c)
for conditioning filters.

::: {.floor-table}
| Stage | Low | Typical | High | Datasheet verification |
|---|---|---|---|---|
| Piezo sensor response | 10 µs | 50 µs | 200 µs | Bosch KS4-P: 3–25 kHz range (DS 69010059); PCB 352C33: resonance ≥50 kHz (spec 13118 Rev H) — CONFIRMS |
| Conditioning settle | 20 µs | 100 µs | 500 µs | TI TPIC8101: bandpass ≤19.98 kHz, 3rd-order anti-alias (SLIS110C); Kistler 5018A f_c range — WITHIN RANGE (low end needs f_c ≳ 40 kHz) |
| SAR ADC sample+convert | 1 µs | 5 µs | 20 µs | STM32H7: 3.6 MSPS ≈ 0.28 µs/conv (ST AN5354) — CONFIRMS |
| Controller cycle (interrupt-driven MCU) | 10 µs | 50 µs | 200 µs | Cortex-M4: 12-cycle interrupt latency (ARM TRM 100166); balance is control-law compute — CONFIRMS |
| Command edge (gate driver) | 1 µs | 5 µs | 20 µs | IR2110: 120 ns t_on (PD60147) — CONFIRMS (claim 10× conservative) |
:::

**Serial floor: ≈42 µs best-case, ≈210 µs typical, ≈940 µs worst-case —
rounded throughout as ~200 µs typical, ~1 ms worst-case.** Define the
**analog front end** as the first two stages (sensor response +
conditioning settle); the **sensing chain** is the full five-stage path.
The analog front end owns 70–75% of the typical budget: the floor is set
by physics (filter settling), not procurement. A faster processor does not
move it; a different sensing topology does.

**4.2 The verification pass.** One secondary claim — the
latency penalty of choosing a sigma-delta converter — was overstated in the
initial budget (100 µs–1 ms) and corrected from the datasheet formula to
~40–600 µs settling, configuration-dependent (TI AMC1306, Sinc3,
3·OSR/f_CLKIN; SBAS734C §9.2.1.3). The structural conclusion survives (a
ΣΔ choice would own the floor), but the discipline of scheduled sheet-
verification corrected the number by up to 2× — on a claim that would
otherwise have propagated.

**4.3 Layering consequence.** Model the control system as two layers: an
**event loop** that reacts to individual pocket events, and a
**supervisory layer** that sets modes, setpoints, and safety state. Each
layer has a *window* — the time horizon over which it makes and revises
decisions. The event loop's window is the latency floor; the supervisory
window is as long as operating-point changes. A layered system is
well-formed when each layer's window contains the windows of the faster
layers beneath it. Scan-cycle controllers (PLC class; e.g. Siemens
S7-1500, minimum configurable cycle 1 ms per its function manual, FM
59193558) therefore cannot sit inside a sub-millisecond event loop — they
belong in the supervisory layer, where their window fits. The event loop
is MCU/FPGA territory by elimination, before any vendor discussion.

## 5. Simulation study

**5.1 Model.** Deterministic impulse-train model on an angular grid of
200,000 samples per revolution (0.0018° resolution): each pocket ignition
contributes a Hann-shaped (raised-cosine) torque pulse of fixed 30° **burn
angle** (pulse duration in crank-angle degrees); amplitude scales so
*delivered energy per revolution is equal across regimes* — the flatness
comparison is energy-fair by construction. N = 2 screws × P = 8 pockets
per screw, 3000 RPM baseline. Define the **firing pitch** s = 360°/(N·P):
the angular spacing between consecutive ignition events counting both
screws' interleaved event trains (22.5° at baseline). Single lumped
inertia; torque ripple = (max−min)/mean read from the pulse train. A
forward speed integration cross-checks the ranking: speed ripple orders
the regimes identically (1.7×10⁻⁵ / 7.4×10⁻⁶ / 4.3×10⁻⁷ at J = 0.5 kg·m²).

**5.2 Regimes and headline result.** (Dominant order = the harmonic, in
cycles per revolution, carrying the largest amplitude in the torque
spectrum.)

| Regime | Events/rev | Torque ripple | Dominant order |
|---|---|---|---|
| Single-event (all pocket energy in one pulse per screw per rev) | 2 | 12.00 | 2 |
| Regional (pockets fired in two contiguous groups per screw per rev) | 4 | 6.00 | 4 |
| **Rolling (every pocket fired in sequence; second screw's train offset to interleave events evenly at pitch s)** | 16 | **1.06** | 16 |

Rolling is **11.3× flatter than single-event and 5.7× flatter than
regional** at equal delivered energy (Figure F2, top panel). The concept's core mechanical claim
survives its first quantitative test.

**5.3 The zero-ripple matching condition.** Sweeping pocket count at fixed
30° burn exposes structure the headline hides:

| Pockets/screw | Events/rev | Rolling ripple |
|---|---|---|
| 4 | 8 | 3.000 |
| 6 | 12 | 2.000 |
| 8 | 16 | 1.061 |
| **12** | **24** | **0.000 (exact)** |
| 16 | 32 | 0.067 |

P = 12 is not a numerical accident. A periodic train of pulses at firing
pitch s sums to a constant iff the pulse's Fourier transform vanishes at
every nonzero multiple of 1/s. The Hann pulse of burn angle d has spectral
zeros at all integer multiples of 1/d except the first; the condition
therefore reduces to **d = m·s for integer m ≥ 2**: burn angle an integer
multiple (at least two) of the firing pitch. At P = 12, s = 360°/24 = 15°
and d = 30° = 2s — exactly the **constant overlap-add (COLA) condition**
under which Hann windows tile to unity in short-time signal processing.
P = 16 (d/s = 2.67, non-integer) leaves the 0.067 residual; P ≤ 8 (m < 2)
cannot tile. Figure F2's bottom panel shows the exact-flat P = 12 trace
against P = 16's residual.

![Figure F2 — torque overlay and tiling condition](figures/f2-torque-overlay.png) Two design consequences: (i) *exactly constant*
torque is achievable by matching burn angle to firing pitch — a scheduling
target for the phasing controller, not a hardware upgrade; (ii) combustion
duration (effectively pulse shaping) and pocket count are one coupled
design variable, not two.

**5.4 The control envelope.** Call one latency-floor period T_f a
**frame**: the shortest interval in which the controller can sense,
decide, and command — one correction opportunity. With N screws, P pockets
per screw, and shaft speed f_rev (rev/s), events arrive every
1/(N·P·f_rev) seconds, so the frames available per pocket event are
1/(N·P·f_rev·T_f). At least one frame per event is required for per-event
correction. Against the verified floor (cells: frames per event at
T_f = 200 µs typical / 1 ms worst-case; N = 2 throughout; Figure F3):

| RPM | P=6 (200 µs / 1 ms) | P=8 (200 µs / 1 ms) | P=12 (200 µs / 1 ms) |
|---|---|---|---|
| 1500 | 16.7 / 3.3 | 12.5 / 2.5 | 8.3 / 1.7 |
| 3000 | 8.3 / 1.7 | 6.2 / 1.25 | 4.2 / 0.83 |
| 6000 | 4.2 / 0.83 | 3.1 / 0.62 | 2.1 / 0.42 |
| 9000 | 2.8 / 0.56 | 2.1 / 0.42 | 1.4 / 0.28 |

![Figure F3 — control envelope](figures/f3-control-envelope.png)

Ceiling for ≥1 frame/event: at the 200 µs typical floor, 25000/18750/12500
RPM for P = 6/8/12; at the 1 ms worst-case, 5000/3750/2500 RPM. Three
readings: (i) per-event feed-forward closes comfortably at the typical
floor across the automotive speed range; (ii) at the worst-case floor the
concept is a low-speed machine, full stop; (iii) flatness and
controllability trade against each other through P — the COLA point
(P = 12) costs one-third of the control margin relative to P = 8. The
binding constraint of the whole concept is the analog front end's ability
to hold its typical-case budget — a sensing-chain design problem, not an
engine design problem.

**5.5 Model debts, named.** Rigid shaft; quasi-static torque metric; no
combustion chemistry (fixed Hann pulse is a *scheduling* idealization —
§5.3's condition is exact only for that shape, and real heat-release
shapes will tile imperfectly); no pocket-to-pocket pressure coupling;
single-speed sweeps. Each is a named upgrade. None plausibly reverses the
flatness *hierarchy* (5.2); the envelope (5.4) is event-rate arithmetic
and survives all of them; the exact-zero of 5.3 degrades gracefully with
pulse-shape mismatch (P = 16's residual is the worked example).

## 6. Single-channel diagnostics

The analysis below is of the simulated *shaft-torque* trace; the transfer
function between shaft torque and a real casing-mounted vibration sensor
is a named model debt (§5.5). The order-domain structure — *which*
harmonics carry the information — is invariant under that transfer
function even where amplitudes are not, which is why the result is worth
stating now.

The three regimes separate completely in the torque trace's harmonic
content: dominant orders 2 / 4 / 16 cycles per revolution — one FFT, no
classifier. The rolling front's angular position is recoverable from the
phase of the event-order harmonic. The raw phase locates pulse *centers*,
which displaces the estimate by half the burn angle — a deterministic
geometry term, 15° here, folding to 7.5° modulo the firing pitch.
Correcting that known offset recovers the front position exactly, to the
0.0018° grid resolution of the model.

The same signal chain that closes the control loop therefore yields a
monitoring instrument at zero marginal hardware: regime confirmation and
front tracking from a single vibration channel. We treat this channel as
monitoring-only — it records and flags, and holds no control authority —
so a diagnostic fault can never command the machine.

## 7. Discussion

**What the method bought.** Two analyst-days, no geometry, no CFD, and the
concept now has: a verified floor with the dominant term located (§4); a
proof that its central mechanical promise is real and a rule for
maximizing it (§5.2–5.3); a closed-form control envelope with named speed
ceilings (§5.4); a free diagnostics instrument (§6); and the binding
constraint identified as the analog front end. A conventional ordering
would have produced a thermodynamic cycle analysis by this point — and
none of the above.

**What would falsify the concept next.** In order of cheapness: (i) a
sensing-chain design that cannot hold ~200 µs typical in the engine's
thermal/vibration environment (kills per-event control at speed);
(ii) real heat-release shapes tiling too imperfectly for §5.3's condition
to matter (degrades flatness advantage); (iii) pocket-coupling dynamics
introducing instabilities faster than the event rate (moves the problem
from feed-forward to a regime the floor forbids). Each is a bounded study;
none requires a prototype.

**Method scope.** The ordering pays off when concept viability is
control-limited. For concepts limited by thermodynamics or materials, the
conventional ordering may still be right — the method's first step, in
fact, is deciding *which* constraint class plausibly binds, and the
latency floor is simply the cheapest of its class to compute.

## 8. Related work

**8.1 Screw-machine engines.** Prior screw-rotor engine art consistently
moves combustion *out* of the screws: US5605124 (Morgan, 1997) compresses
in a twin-screw pair, burns in an external constant-volume combustor, and
expands through a second screw pair, all belt-synchronized at fixed phase;
WO2008106886A1 (Zhou, 2008) — the closest single document — claims
multiple phased work events per revolution from twin-screw geometry, but
routes the mixture to a separate spark-ignited chamber. US3175359 (1965)
pairs narrowing/widening helical channels on a common shaft. In all found
art the screws pump; they do not host combustion, ignition is spark, and
inter-rotor phase is gear-fixed. Adjacent rotary families — LiquidPiston's
HEHC X-engine, the Quasiturbine (US6164263), the Szorenyi rotary, the
RoundEngine (US20160115863A1) — obtain multiple events per revolution from
fixed kinematics, with no phase actuator. Within this sweep's limits
(stated below), no anticipating art was found combining combustion inside
counter-rotating screw pockets, per-pocket compression ignition, pocket
topology as a control surface, and actively commanded inter-screw phase.

**8.2 Torque flattening by firing distribution.** The goal is old and
explicit: US4009690 (Moran, 1977) states sequential per-chamber ignition
"such that torsional force exerted upon the rotor is substantially
constant"; radial engines and firing-order design are the textbook art;
active torque-smoothing patents (US10436133 et seq.) and multiphase
electric-machine ripple cancellation (e.g. *Energies* 14:2615, 2021) both
shape summed torque by controlled phased contributions. What this paper
adds is not the goal but the exact condition: the zero-ripple result of
§5.3 is the constant overlap-add / partition-of-unity identity (Harris
1978; the Hann-at-50%-overlap canonical case), dual to the Nyquist ISI
criterion — known mathematics, claimed here only in its application:
treating burn duration versus firing pitch as a COLA design pair in a
combustion machine, making combustion-duration control a pulse-shaping
problem.

**8.3 Rolling combustion.** The rotating detonation engine literature is
the nearest relative of a circulating ignition front, but the RDE wave is
a continuous-flow gas-dynamic phenomenon whose speed is set by detonation
physics; the wave-disk engine (US20130327010A1) times events by port
rotation. Neither has discrete positive-displacement pockets nor a
commanded front position. Free-piston engine synchronization (US2904022A
through modern FPEG trajectory control) is the one found family where
inter-member phase is actively controlled electrically — for balance and
survival, not as a firing-distribution control surface; production cam
phasers (VCT) prove continuous inter-shaft phase actuation is mature
hardware, applied to valve events.

**8.4 Latency budgeting and control co-design.** Every ingredient of §4 is
standard: end-to-end delay composition in control loops (Törngren 1998),
industrial latency-budget practice, crank-angle-synchronous schedulability
analysis for engine ECUs. That literature *verifies* timing against a
given machine. Control Co-Design (Garcia-Sanz 2019; ARPA-E program) is the
named field closest in spirit — but CCD co-optimizes plant and controller;
the method here is a cheaper, sequential *gate*: compute the sensing-chain
floor first, and let it exclude machine configurations before geometry
exists. We position C1 as a methodological reframing of known components,
not a discovery.

**8.5 Single-channel combustion diagnostics.** Misfire detection and
cylinder localization from crankshaft speed fluctuation is OBD-II-mandated
standard art (Klenk et al., SAE 930399, 1993, and its lineage);
instantaneous-angular-speed diagnostics (Yang et al., MSSP 2001) and
computed order tracking (Fyfe & Munck, MSSP 1997) are canonical. §6's
contribution is the narrow extension: recovering a *continuously
positioned* rolling front from order-domain phase — a direct analog of
which-cylinder localization, claimed as such.

**8.6 Sweep limits (stated per the method's own discipline).** The
prior-art sweep covered English-language literature and patent search (approximately twenty
queries; four patents reviewed in full). It did not include classified
CPC-walked full-text patent search (F01C/F02B), non-English rotary-engine
art (the German/Japanese/Soviet long tail is real), or paywalled SAE full
texts. "No anticipating art found" is therefore a bounded claim; a
professional patentability search would be required before any
patent-adjacent assertion — which this publication in any case forecloses
by disclosure.

## 9. Future work — an explicit invitation

The author is not pursuing this hardware. The concept and the analysis
are published to be taken: the next bounded studies are (1) sensing-chain
design against the 200 µs budget in-environment; (2) heat-release pulse
shaping toward the COLA condition (combustion phasing as signal design);
(3) pocket-coupling simulation at the state-space granularity named in
§5.5; (4) the counter-rotating phasing actuator itself. The supplementary
material (deterministic simulation scripts, stage budgets) is structured
so that any of these can be picked up without access to the author — that
property is the method's §2.2 contract, applied to its own paper.

## Code and data availability

The simulation and figure scripts (Python, NumPy/Matplotlib only,
deterministic — no random seeds to manage) reproduce every table and
figure in this paper from a clean checkout. They live alongside this paper in the public repository:
https://github.com/jsuich/constraint-first-feasibility. All hardware figures are cited to publicly available
manufacturer documents (references 1–9).

## 10. Conclusion

Order feasibility analysis by what can falsify soonest per unit cost. For
control-limited machine concepts that means: latency floor first, event
arithmetic second, falsifying simulation third, geometry last. Run on a
rolling-phased screw engine, the ordering produced decision-grade results —
an 11.3× flatness advantage with an exact tiling condition, a hard control
envelope owned by the analog front end, and a single-channel diagnostic —
in two days, and located the concept's true gating problem in a place no
CFD study would have looked: filter settling time.

---

## References

**Datasheets and vendor documents (§4):**

1. Bosch Motorsport, "Knock Sensor KS4-P," Data Sheet 69010059.
2. PCB Piezotronics, "Model 352C33 ICP Accelerometer," spec 13118 Rev H.
3. Texas Instruments, "TPIC8101 Knock Sensor Interface," SLIS110C.
4. Kistler, "Type 5018A Laboratory Charge Amplifier," product datasheet.
5. STMicroelectronics, "Getting started with the STM32H7 Series MCU 16-bit
   ADC," AN5354.
6. Texas Instruments, "AMC1306 Small, High-Precision, Reinforced Isolated
   Delta-Sigma Modulator," SBAS734C, §9.2.1.3.
7. ARM, "Cortex-M4 Technical Reference Manual," 100166, interrupt latency.
8. Siemens, "S7-1500 Cycle and Response Times," Function Manual 59193558.
9. Infineon, "IR2110(S)/IR2113(S) High and Low Side Driver," PD60147.

**Patents (§8):**

10. C. K. Morgan, "Rotary screw internal combustion engine," US5605124A, 1997.
11. J. Zhou, "A twin screw type internal combustion engine," WO2008106886A1, 2008.
12. "Rotary combustion engine," US3175359, 1965.
13. G. Saint-Hilaire et al., "Quasiturbine," US6164263A, 2000.
14. R. Pekau, "Toroidal engine (RoundEngine/VGT)," US20160115863A1.
15. G. W. Moran, "Rotary internal combustion engine," US4009690A, 1977.
16. Mueller, Piechna et al., "Wave disc engine apparatus," US20130327010A1.
17. "Phasing mechanism for free-piston engines," US2904022A, 1959.

**Literature (§8):**

18. F. J. Harris, "On the Use of Windows for Harmonic Analysis with the
    Discrete Fourier Transform," *Proc. IEEE* 66(1):51–83, 1978.
19. M. Törngren, "Fundamentals of Implementing Real-Time Control
    Applications in Distributed Computer Systems," *Real-Time Systems*
    14(3):219–250, 1998.
20. M. Garcia-Sanz, "Control Co-Design: An engineering game changer,"
    *Advanced Control for Applications* 1(1), 2019.
21. Klenk, Moser, Mueller, Wimmer, "Misfire Detection by Evaluating
    Crankshaft Speed — A Means to Comply with OBDII," SAE 930399, 1993.
22. Yang, Pu, Wang, Zhou, Yan, "Fault detection in a diesel engine by
    analysing the instantaneous angular speed," *Mechanical Systems and
    Signal Processing*, 2001.
23. K. R. Fyfe, E. D. S. Munck, "Analysis of Computed Order Tracking,"
    *Mechanical Systems and Signal Processing* 11(2):187–205, 1997.
24. "Torque Ripple Reduction Method in a Multiphase PM Machine…,"
    *Energies* 14:2615, 2021.
25. "Nonidealities in Rotating Detonation Engines," *Annual Review of
    Fluid Mechanics*, 2023.
26. "A Review of Recent Advancements in Knock Detection in Spark Ignition
    Engines," *Signals* 5(1):9, 2024.
