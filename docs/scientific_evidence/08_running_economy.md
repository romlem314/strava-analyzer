# Running Economy

## Definition

Running economy (RE) is the **oxygen cost (VO2) at a given submaximal running velocity**. A more economical runner uses less energy to run at the same pace. RE is the third pillar of endurance performance alongside VO2max and lactate threshold.

```
Performance = f(VO2max × %VO2max_at_threshold × Running Economy)
```

Two runners with the same VO2max can have significantly different race times if their running economy differs.

## Key factors affecting running economy

### Modifiable through training
| Factor | Mechanism | How to improve |
|---|---|---|
| Tendon stiffness | Elastic energy return (Achilles, plantar fascia) | Heavy strength training, plyometrics |
| Ground contact time | Less time on ground = less braking | Cadence drills, plyometrics |
| Stride rate / cadence | 170–180 spm optimal for most | Metronome training, jump rope |
| Vertical oscillation | Less bounce = less wasted energy | Core strength, running drills |
| Running experience | Neuromuscular efficiency improves with mileage | Consistent training over years |

### Partially modifiable
| Factor | Notes |
|---|---|
| Footstrike pattern | Forefoot/midfoot slightly more economical at faster paces — but not worth forcing |
| Body composition | Lighter = more economical, but not at the cost of muscle or health |

### Not modifiable
| Factor | Notes |
|---|---|
| Muscle fiber type | More slow-twitch = more economical at endurance paces |
| Limb length ratios | Favorable proportions (longer legs, shorter torso) aid economy |

## Training methods that improve running economy

| Method | Effect | Timeline |
|---|---|---|
| High mileage (easy) | Gradual neuromuscular efficiency | Months–years |
| Heavy strength training | Tendon stiffness, force production | 6–12 weeks |
| Plyometrics | Elastic energy return, cadence | 6–10 weeks |
| Strides / fast finish runs | Neuromuscular recruitment | 4–8 weeks |
| Running drills | Form efficiency | 4–8 weeks |

Source: [Strategies to Improve Running Economy — Springer Sports Medicine](https://link.springer.com/article/10.1007/s40279-014-0246-y)
Source: [Effect of Strength Training on Running Economy — PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11052887/)

## How to track running economy from Strava data

RE can be estimated without a lab using heart rate and pace data:
```
Aerobic efficiency index = pace / average_HR
(higher = more economical — less HR effort per unit of speed)
```

Track this metric on identical-effort easy runs over time (same HR, same terrain, same conditions) — improving pace at the same HR = improving economy.

**Better estimate** (requires elevation data from GPX):
```
Grade-adjusted pace (GAP) / average_HR
```
GAP normalizes for elevation, giving a cleaner economy signal.

## Practical implications for the app

| Feature | Implementation |
|---|---|
| Economy trend chart | Plot (GAP / HR) over easy runs across the season |
| Form tip | If vertical oscillation available (Garmin/Polar) — flag if > 10cm |
| Cadence tracking | From GPX average cadence — flag if < 165 spm consistently |
| Strength recommendation | If economy stagnant → suggest plyometric block |
| Long-term view | Economy typically improves 1–3% per year with consistent training |
