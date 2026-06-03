# Training Load — CTL / ATL / TSB / ACWR

## Core concepts

### Chronic Training Load (CTL) — Fitness
Exponentially weighted moving average of training stress over the past **42 days**. Represents long-term fitness base. Increases slowly and requires consistent training to build.

### Acute Training Load (ATL) — Fatigue
Exponentially weighted moving average over the past **7 days**. Reflects recent training stress. Rises and falls quickly.

### Training Stress Balance (TSB) — Form
```
TSB = CTL − ATL
```
- **TSB > 0** → fresh, potentially undertrained
- **TSB −5 to −25** → productive training zone
- **TSB −25 to −30** → high fatigue, monitor carefully
- **TSB < −30** → overtraining risk, recovery required
- **Race day target**: TSB +5 to +15 (well-tapered)

### Acute:Chronic Workload Ratio (ACWR)
```
ACWR = ATL / CTL
```
| Ratio | Risk level |
|---|---|
| < 0.8 | Undertraining — fitness decays |
| 0.8 – 1.3 | **Sweet spot — optimal adaptation** |
| 1.3 – 1.5 | Caution — elevated injury risk |
| > 1.5 | **High injury risk — reduce load** |

## Scientific evidence

- The IOC (2016 consensus statement) endorsed ACWR as an injury prevention tool for elite athletes
- Myers et al.: **Level A evidence** that sRPE-ACWR effectively prevents non-contact injuries in elite athletes
- Research shows athletes with consistently high CTL tolerate acute load spikes better — fitness is protective
- Exponentially weighted moving averages (EWMA) track performance and illness/injury risk better than simple rolling averages
- **Source**: [Editorial: ACWR — Is There Scientific Evidence? (PMC)](https://pmc.ncbi.nlm.nih.gov/articles/PMC8138569/)
- **Source**: [Load Management and Injury Prevention — Premier Science](https://premierscience.com/pjs-25-1041/)
- **Source**: [TrainingPeaks — CTL ATL TSB Guide](https://www.trainingpeaks.com/coach-blog/a-coachs-guide-to-atl-ctl-tsb/)

## Training Stress Score (TSS)

TSS quantifies the stress of a single session:
```
TSS = (duration_s × IF² × 100) / 3600
IF = normalized_pace / threshold_pace
```
- A 1h easy run ≈ 50–60 TSS
- A 1h threshold run ≈ 100 TSS
- Long run 2h30 easy ≈ 120–150 TSS

## Practical implications for the app

| Signal | Action |
|---|---|
| ACWR > 1.5 | Flag session as high risk, suggest reducing volume or intensity |
| TSB < −30 | Trigger recovery recommendation (easy day or rest) |
| CTL dropping for >2 weeks | Alert: fitness loss, review training plan |
| ACWR < 0.8 for >1 week | Suggest increasing load to maintain fitness |
| Race in 2 weeks | Start taper: reduce ATL, let TSB rise to +5 to +15 |
