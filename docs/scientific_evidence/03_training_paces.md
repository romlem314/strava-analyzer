# Training Paces — Jack Daniels VDOT System

## What is VDOT?

VDOT is a pseudo-VO2max value developed by Dr. Jack Daniels (exercise physiologist) based on research with Jimmy Gilbert in the 1960s–70s. It is derived from a **recent race result** and represents the combination of aerobic capacity + running economy into a single performance index.

Unlike lab VO2max, VDOT is practical: you need only one recent all-out race effort.

## Scientific formula

Oxygen demand at a given velocity:
```
VO2 = −4.60 + 0.182258v + 0.000104v²
(v = velocity in m/min)
```

VDOT is back-calculated from race time: given your race pace, what VO2 would that require, adjusted for the fraction of VO2max sustainable at that duration?

## The 5 training zones (Daniels)

| Zone | % VO2max | % HRmax | Purpose | Example session |
|---|---|---|---|---|
| **E** — Easy | 65–78% | 65–78% | Aerobic base, recovery, capillary density | Long runs, daily easy runs |
| **M** — Marathon | 80–84% | 80–88% | Marathon-specific conditioning | Marathon pace segments |
| **T** — Tempo/Threshold | 88–92% | 88–92% | Raise lactate threshold | 20-min tempo, cruise intervals |
| **I** — Interval | 95–100% | 97–100% | Develop VO2max | 3–5 min reps at 5km effort |
| **R** — Repetition | >100% | — | Speed, running economy | 200–400m reps, fast |

## Volume distribution (Daniels recommendation)

- **E pace**: 70–80% of weekly volume
- **M + T pace**: 10–15%
- **I + R pace**: 10–15%

This closely matches Seiler's 80/20 model.

## How to calculate VDOT for a runner

Use the most recent all-out race from the past 4–6 weeks (longer = less accurate):
- 5km, 10km, half marathon, or marathon are ideal
- VDOT tables map race time → training paces for all 5 zones
- Recalculate after every significant race or fitness test

## Practical example (VDOT = 50, ~3h30 marathon)

| Zone | Pace (min/km) |
|---|---|
| E | 5:40 – 6:30 |
| M | 5:00 |
| T | 4:45 |
| I | 4:20 |
| R | 4:00 |

## Practical implications for the app

| Feature | Implementation |
|---|---|
| Onboarding | Ask for most recent race (distance + time) → compute VDOT |
| Pace zones | Display personalized zones on every activity |
| Training plan | Each session specifies a target zone (E/M/T/I/R) |
| Progress tracking | Re-run VDOT calculation after each race → show improvement curve |
| Strava data | Compare actual average pace to target zone — flag if consistently off |

**Sources:**
- [VDOT Calculator — vdoto2.com](https://vdoto2.com/calculator)
- [Jack Daniels VDOT explained — RunRegimen](https://runregimen.com/blog/what-is-vdot)
- [Daniels' Running Formula — book review](https://www.teesche.com/bookshelf/jack_daniels_daniels_running_formula)
