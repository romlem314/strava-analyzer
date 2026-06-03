# Periodization — Structuring Training Around a Goal Race

## What is periodization?

Periodization is the systematic planning of training to peak at the right time. Originally developed by Soviet physiologist Leo Matveyev in the 1960s following Soviet success at the 1952 and 1956 Olympics. Now the standard framework for all endurance sports.

**Evidence**: Periodized training improves marathon performance **8–12%** vs non-periodized linear training. Bompa & Buzzichelli: athletes using periodized macrocycles improved **25% more** than those following non-periodized plans.

## The three levels

| Level | Duration | Purpose |
|---|---|---|
| **Macrocycle** | Full training block (12–52 weeks) | From current fitness to race day |
| **Mesocycle** | 3–6 weeks | One phase of training (base, build, peak, taper) |
| **Microcycle** | 1 week | Day-by-day session structure |

## The four phases (marathon / trail model)

### Phase 1 — Base (aerobic foundation)
**Duration:** 8–12 weeks
**Goal:** Build aerobic engine, increase CTL gradually
**Intensity:** 85–90% easy (Z1–Z2), very little intensity
**Volume:** Progressive increase (+10% per week max)
**Key sessions:** Easy long runs, strides, light fartlek

### Phase 2 — Build (strength + threshold)
**Duration:** 6–8 weeks
**Goal:** Raise lactate threshold, build race-specific endurance
**Intensity:** 75–80% easy, 15–20% threshold + tempo
**Key sessions:** Tempo runs, cruise intervals, medium-long runs with marathon pace segments

### Phase 3 — Specific (race simulation)
**Duration:** 4–8 weeks
**Goal:** Sharpen for the goal event
**Intensity distribution shifts toward goal-race specificity**
- **Marathon**: long runs with MP segments, MP long runs
- **Trail/Ultra**: back-to-back long efforts, vertical gain, time-on-feet
- **Key insight**: Seiler — specific training close to the event on top of a big base is the most important principle

### Phase 4 — Taper
**Duration:** 2–3 weeks (marathon), 1–2 weeks (5–10km)
**Goal:** Reduce fatigue (ATL drops), maintain fitness (CTL holds), let TSB rise to +5 to +15
**Volume:** Reduce by 40–50%
**Intensity:** Maintain — do not eliminate hard sessions entirely
**Key risk**: Taper anxiety — athletes often undertaper out of fear

## Trail running specifics

Trail ultras require additional considerations:
- Vertical gain per week is as important as distance
- Back-to-back long efforts (Saturday + Sunday) simulate cumulative fatigue
- Time-on-feet matters more than pace
- Descending training is often neglected but critical for quads

## Practical implications for the app

| Feature | Implementation |
|---|---|
| Goal input | Athlete enters race date + distance → app calculates phase boundaries |
| Current phase | Displayed on dashboard based on weeks to race |
| Session templates | Each phase has a library of appropriate session types |
| Taper detection | When race is <3 weeks away, automatically shift to taper mode |
| Volume guardrail | Never increase weekly volume >10% (injury prevention) |
| Phase transition | Alert when athlete should shift from base → build based on CTL target |

**Sources:**
- [Periodization for Runners — Marathon Handbook](https://marathonhandbook.com/periodization-training/)
- [Trail Running Periodization — Trail Runner Magazine](https://www.trailrunnermag.com/training/trail-tips-training/performance-impacts-of-periodization-and-training-intensity-distribution/)
- [Marathon Periodization Science — RunnersConnect](https://runnersconnect.net/marathon-periodization/)
- [IJSPP Systematic Review — Periodization in Elite Runners](https://journals.humankinetics.com/view/journals/ijspp/17/6/article-p820.xml)
