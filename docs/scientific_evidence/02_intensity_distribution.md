# Intensity Distribution — Polarized Training / 80-20 / Heart Rate Zones

## The 80/20 rule (Seiler)

Dr. Stephen Seiler (University of Agder, Norway) analyzed training data from world-class runners, cyclists, rowers, and cross-country skiers across multiple countries. Finding: **all elite endurance athletes train ~80% easy and ~20% hard**, regardless of sport or country.

This is called **polarized training** because intensity is distributed at the extremes — mostly very easy, some very hard — with almost nothing in the moderate "grey zone."

## Zone models

### 3-zone model (Seiler — recommended)
| Zone | Intensity | Marker | % of volume |
|---|---|---|---|
| Z1 | Easy | Below VT1 / LT1 | **~75–80%** |
| Z2 | Threshold | Between VT1 and VT2 | **< 5%** |
| Z3 | Hard | Above VT2 / VO2max work | **~15–20%** |

### 5-zone model (common in apps)
| Zone | % HRmax | Effort |
|---|---|---|
| Z1 | 50–60% | Recovery |
| Z2 | 60–70% | Easy aerobic |
| Z3 | 70–80% | Aerobic / tempo |
| Z4 | 80–90% | Threshold |
| Z5 | 90–100% | VO2max / max effort |

In polarized terms: Z1+Z2 = easy block (80%), Z4+Z5 = hard block (20%), Z3 = the grey zone to minimize.

## Scientific evidence

- **PMC systematic review** (2024): Polarized training showed favorable effect on VO₂peak vs threshold-only training. [PMC11679080](https://pmc.ncbi.nlm.nih.gov/articles/PMC11679080/)
- **PMC RCT**: Polarized training has greater impact on VO2max and performance than threshold, HIIT, or high-volume approaches. [PMC3912323](https://pmc.ncbi.nlm.nih.gov/articles/PMC3912323/)
- 10-week study on recreational runners: polarized distribution (73% Z1, 14% Z3) significantly improved 10km performance
- **Important caveat**: Polarized is a population optimum — individual response varies. Some athletes respond better to threshold-dominant approaches. The app should track and adapt.

## Why avoiding the grey zone matters

The moderate "threshold" zone (Z3) is physiologically costly — it accumulates lactate and fatigue without the specific adaptations of either easy aerobic work (mitochondrial density) or high-intensity work (VO2max, neuromuscular power). Athletes who spend too much time in Z3 accumulate chronic fatigue without equivalent gains.

## How to determine zones for a given athlete

Three methods, in order of accuracy:
1. **Lab test** — Measure VT1/VT2 directly via gas exchange (gold standard, not practical)
2. **Lactate test** — Blood lactate at multiple speeds to find LT1/LT2
3. **Field test** — 30-min time trial: threshold HR ≈ average HR of last 20 min. Then:
   - Z2 top = threshold HR − 10–15 bpm
   - Z4 bottom = threshold HR − 5 bpm
   - Z5 = threshold HR + 10+ bpm

## Practical implications for the app

| Signal | Action |
|---|---|
| >30% of weekly time in Z3 | Flag "grey zone overload" — recommend redistributing to Z1 or Z5 |
| <70% of time in Z1-Z2 | Weekly summary warning: not enough easy volume |
| Hard session follows hard session | Flag: insufficient recovery between quality sessions |
| Z1 pace deteriorating over weeks | Could indicate overtraining — compare to CTL/TSB |

**Sources:**
- [Polarized Training — TrainingPeaks](https://www.trainingpeaks.com/blog/does-polarized-training-really-work/)
- [PMC — Effects of Polarized vs Other Distributions](https://pmc.ncbi.nlm.nih.gov/articles/PMC7739641/)
- [Frontiers — Elite athlete intensity distribution](https://www.frontiersin.org/journals/sports-and-active-living/articles/10.3389/fspor.2023.1258585/full)
