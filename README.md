# Flood study

[![tests](https://github.com/MOS92400/flood-study/actions/workflows/tests.yml/badge.svg)](https://github.com/MOS92400/flood-study/actions/workflows/tests.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A desert city floods every few years. This project does the calculation behind a flood
protection plan: how much rain falls in the worst storm, how much of it runs off the rock,
how big the flood gets, and what a dam or a channel would have to handle.

```
python3 study.py
```

## The four steps

1. **Rain.** Thirty years of the heaviest daily rain, fitted with the Gumbel method, give
   the storm expected once in 10, 25, 50 and 100 years.
2. **Runoff.** The curve number method says how much of that rain the ground soaks up.
   On bare rock almost nothing is absorbed, which is why dry places flood so badly.
3. **Flood.** Each half hour of rain sends its runoff through a triangular unit hydrograph
   and the pieces add up. A storm that drops the same rain in half the time peaks far higher.
4. **Works.** A dam has to hold the water it does not release. A channel has to be deep
   enough for the whole flood, which Manning's formula gives.

## What the result says

The 100-year flood is the design case. A dam holding it back needs a few million cubic
metres of storage. A wider lined channel is cheaper but sends the same flood downstream.
The report prints both so the trade-off is visible, which is the point of the exercise.

## Tests

```
python3 -m unittest -v
```

The tests check the physics, not just the code: runoff never exceeds the rain, the unit
hydrograph holds exactly one millimetre of water over the catchment, the flood volume
matches the runoff it came from, a steeper catchment drains faster, and a dam that releases
everything stores nothing.

## Limits

One catchment, one soil type, a triangular hydrograph, no channel routing and no infiltration
during the storm beyond the curve number. A real study uses WMS and HEC-HMS on a real
elevation model. The numbers here are invented. Nothing here should be built from.

## About this project

Part of a set of open projects covering one university subject each, listed at
[subjects explained](https://github.com/MOS92400/subjects-explained). Field: Hydrology and water resources.
Written in plain Python with no dependencies, so it runs anywhere Python runs.

**Keywords:** hydrology, flood protection, Gumbel distribution, return period, curve number, SCS runoff, unit hydrograph, Manning equation, civil engineering, water resources.

## License

MIT. See [LICENSE](LICENSE).
