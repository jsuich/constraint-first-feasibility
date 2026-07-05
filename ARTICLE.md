# Check the Machine's Reflexes First

*How a two-day analysis answered a question a six-month engineering study
would never have asked — and why I'm giving away the engine design it
produced.*

Joshua P. Suich · independent systems engineer · July 2026 · 5-minute read ·
[full technical paper](https://github.com/jsuich/constraint-first-feasibility/blob/main/paper/constraint-first-feasibility-whitepaper.md)

---

## The question

Say you have an idea for a new kind of machine. How do you find out whether
it's worth building?

The standard answer is: model it. Work out the geometry, the
thermodynamics, run computational fluid dynamics, refine, repeat. That
answer costs months and a serious budget — and for a whole class of
machines, it tests the wrong thing first.

Some machines only work if a computer can react to events inside them fast
enough. For those machines, the question that decides everything isn't
"is the physics favorable?" It's "**can anything react in time?**" — and
that question can be answered in days, from public catalog data, before a
single expensive model is built.

This is the story of doing exactly that.

## The machine

The idea: an engine built from two interlocking spinning screws. Instead of
a few big explosions per revolution — the way a normal engine works — fuel
burns in a long sequence of small pockets along the screws, one after
another, like a wave traveling down the machine.

Why bother? Smoothness. A normal engine delivers power in hammer blows,
and everything downstream — the transmission, the mounts, your eardrums —
is built to survive the hammering. Many small, evenly spaced pushes deliver
the same power almost continuously. And the two screws can be twisted
against each other a few degrees *while running* — which means a computer
could steer exactly when and where each pocket fires.

That last part is the catch. The design lives or dies on whether a computer
can sense each little combustion event and correct the next one in time.

## The reflex check

So before any geometry, before any combustion modeling, I asked: how fast
can *any* controller possibly react?

Every reaction has to travel a chain: a vibration sensor feels the event →
analog electronics clean up the signal → a converter turns it into numbers
→ a chip computes the correction → a command goes out. Each link has a
speed, and manufacturers publish them. Add up the catalog numbers, verify
each one against a real datasheet, and you get a hard floor — no
controller, however clever, reacts faster: **about 0.2 milliseconds in the
typical case (several times faster than a camera flash), stretching to a
full millisecond when conditions are unfavorable.**

No prototype. No simulation. Two days, mostly spent reading spec sheets.

That one number did the work of a full program review:

- **It ruled out an entire category of industrial controllers.** The
  workhorse factory controller (the PLC) simply cannot cycle fast enough
  to sit in this loop. The spec sheets say so before any vendor meeting.
- **It set a speed limit.** The faster the engine spins, the less time
  between pockets. Above a certain speed, no commercially available
  controller can keep up — and the bottleneck isn't the computer. It's
  the analog electronics in the sensor path, a place a combustion study
  would never have looked.
- **It dictated the control style.** There isn't time to steer *within*
  each little explosion — only to measure one and adjust the next. That
  single fact shapes the entire control architecture.

## What the cheap simulation then showed

Only after the reflex check did I build a simulation — deliberately a
minimal one, just detailed enough to test the claims that could kill the
concept. Three results:

1. **The smoothness promise is real.** Firing the pockets as a rolling
   wave delivers power about **eleven times smoother** than firing
   everything at once, for the same fuel.
2. **Perfect smoothness exists.** At one particular combination of pocket
   count and burn duration, the power ripples cancel *exactly* — zero, not
   approximately zero. It's the same mathematics audio engineers use to
   make overlapping sound windows sum perfectly cleanly. Nobody designs
   engines with it. Maybe somebody should.
3. **A built-in health monitor, no extra hardware.** The engine's
   vibration pattern alone reveals which firing mode it's in and exactly
   where the combustion wave is — from a single sensor, one standard
   signal-analysis step.

## The actual point

The engine is fun. The transferable thing is the *ordering*:

> For any machine whose success depends on a computer reacting in time,
> check the reflexes first. Compute the reaction-time floor from catalog
> data, let it exclude what it excludes, and only then spend money on
> physics modeling — for the concepts that survive.

It's the cheapest kill-test in engineering, and it's rarely the test run
first, because feasibility studies are traditionally organized around the
machine rather than around the constraint most likely to kill it.

Two days of this beats six months of beautiful analysis of a machine that
could never have been controlled.

## Take it

I'm not building this engine — I have other work. So the whole thing is
published openly: the concept, the analysis, the figures, and the
simulation scripts that reproduce every number in the paper from a clean
checkout.

- **Read the full paper:**
  [Constraint-First Feasibility Analysis of Control-Limited Machine Concepts](https://github.com/jsuich/constraint-first-feasibility/blob/main/paper/constraint-first-feasibility-whitepaper.md)
- **Reproduce everything:** three small Python scripts, no configuration,
  no randomness — start at the
  [repository README](https://github.com/jsuich/constraint-first-feasibility).

If the engine interests you, it's yours; the paper's future-work section
is an explicit invitation. And if you're sitting on a machine concept and
aren't sure it can work — the reflex check is repeatable, and that part I
do for a living. Message me on
[LinkedIn](https://www.linkedin.com/in/jsuich) or email
jsuich@gmail.com.
