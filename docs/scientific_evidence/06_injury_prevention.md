# Injury Prevention — Training Errors & Biomechanics

## The key finding

**60–70% of all running injuries are caused by training errors** — excessive distance, sudden increases in volume or intensity, insufficient recovery. This means the majority of injuries are preventable through load management alone, without touching biomechanics or shoes.

Source: [Training Errors and Running Injuries — PMC Systematic Review](https://pmc.ncbi.nlm.nih.gov/articles/PMC3290924/)

## Most common running injuries

| Injury | Common cause |
|---|---|
| Patellofemoral pain (runner's knee) | Volume spike, weak hip abductors |
| Medial tibial stress syndrome (shin splints) | Too much too soon, hard surfaces |
| Achilles tendinopathy | Sudden increase in speed work, hill running |
| Plantar fasciitis | Volume spike, weak calves |
| IT band syndrome | Weak hip abductors, excessive downhill |
| Tibial stress fracture | Low bone density + high load, low calorie intake |

## Training error risk factors

| Error | Risk level |
|---|---|
| Weekly volume increase > 10% | High |
| ACWR > 1.5 | High |
| Running consecutive hard sessions | High |
| Adding speed work too early in a cycle | High |
| Running through pain > 3/10 | High |
| Returning too fast after illness/race | High |
| Drastic surface change (road → trail) | Moderate |
| Sudden shoe change | Moderate |

## Biomechanical risk factors

### Cadence
- Optimal cadence: **170–180 steps/minute** for most runners
- Low cadence (< 160) associated with overstriding, higher impact forces, ITBS risk
- **A 5–10% increase in cadence** reduces vertical ground reaction force, loading rate, and improves lower limb alignment
- Source: [Running Cadence and Injury Prevention — PMC 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC12440572/)

### Overstriding
- Landing foot far in front of center of mass = braking force + high impact
- Cue: foot should land roughly under the hip, not in front of the body

### Hip weakness
- Weak hip abductors are a characteristic of injured runners
- Leads to contralateral pelvic drop (Trendelenburg), increased IT band tension, patellofemoral stress
- Prevention: hip strengthening (glute med, glute max) — see `07_strength_training.md`

## The 10% rule (and its limits)

The "never increase weekly mileage by more than 10%" rule is widely cited. Scientific evidence is mixed — some studies find it insufficient for injury prevention alone, but it remains a useful **guardrail** when combined with ACWR monitoring.

A better rule: **use ACWR (0.8–1.3) as the primary guardrail and 10% as a secondary check**.

## Practical implications for the app

| Signal | Action |
|---|---|
| Weekly volume up > 10% | Warning: apply 10% rule |
| ACWR > 1.3 | Caution flag on dashboard |
| ACWR > 1.5 | Red alert: high injury risk |
| Cadence < 160 spm (from GPX) | Biomechanics tip: consider cadence drill |
| Pain reported (future feature) | Log location, trigger modified plan |
| Back-to-back hard sessions | Auto-suggest recovery day insertion |
| Return after illness | Conservative ramp-up plan (reduce CTL target) |
| Trail debut (first GPX with elevation) | Surface change warning |
