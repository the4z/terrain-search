# Terrain Search · Experiment notes

How much extra route cost buys a smaller search?

## Experimental design

Generate 48 × 48 maps with independent wall draws. Overlay 24 slow rectangles of up to 5 × 4 cells before masking walls. Entering slow ground costs 4, ordinary ground costs 1. Fix both endpoints on the middle row. Keep the same random field and terrain patches while changing the wall threshold.

The priority is g + w h, where g is accumulated entry cost and h is Manhattan distance. A move reduces Manhattan distance by at most one and costs at least one. This makes h a lower bound. Weight zero gives Dijkstra and weight one gives A*. Larger weights favor progress toward the goal. The heap prefers larger g on ties, then lexicographic coordinates. Improved paths can reopen nodes.

Count non-stale pops, including the goal and any reopenings. Peak queue length includes stale entries. Check path cost against its cells, reachability against Dijkstra and the weighted bound against the reference cost. Failed searches contribute work and a solved flag. Leave both cost fields empty for these maps.

## Results

Mean across seeds for **queue pops excluding stale entries**. Lower is better for this outcome.

| Wall probability | Dijkstra | A-star | W1.5 | W2.5 |
|---|---:|---:|---:|---:|
| 0.08 | 1,763.4297 | 210.1797 | 107.5000 | 71.3828 |
| 0.18 | 1,628.3672 | 330.3672 | 177.5625 | 139.3750 |
| 0.28 | 1,358.4375 | 499.9609 | 333.1953 | 244.8750 |
| 0.34 | 1,004.4062 | 588.1250 | 467.2578 | 388.8906 |

At 0.18, W1.5 saved 152.8 expansions relative to A* (95% interval 129.4 to 174.4). It used fewer expansions on 124 maps, tied on one and used more on three. Among reachable maps it tied optimal cost 53 times and exceeded it 74 times. The mean premium interval was 2.86% to 4.39%. Seed 96 has the largest cost premium in this comparison.

At 0.34, only 95 of 128 maps connect the endpoints. Dijkstra's mean expansion count falls as disconnected components truncate searches. W2.5's 6.77% cost premium at that density describes a selected subset. Comparing it directly to the 14.56% at 0.18 would conflate terrain difficulty with which maps survive.

## Uncertainty and replication

The unit of replication is one simulated case. Each condition uses seeds 0 through 127 and evaluates all four methods on the same realization. This gives 512 seed–condition combinations and 2,048 method evaluations. Seeds recur across conditions. Treat conditions as related, and avoid pooling the rows as independent observations.

The [summary](summary.csv) uses Dijkstra as the reference. Within each condition, subtract reference values before resampling paired differences with replacement. Use 2,000 draws of the original sample size, random seed 2026 and the 2.5th and 97.5th percentiles of the simulated means. These are pointwise exploratory intervals. They do not correct for multiple comparisons or capture uncertainty about the simulator itself.

To check another pair or run on new seeds, use

```bash
python inspect_trial.py 0.18 --compare W1.5 A-star --metric expansions
python study.py --first 10000 --runs 64 --out replication
python inspect_trial.py 0.18 --compare W1.5 A-star --metric expansions --data replication/trials.csv
```

## Limits and next experiment

Node counts omit heap and memory costs. The point robot has no footprint, heading or turning penalty. A useful extension is to hold a connected map fixed and vary obstacle inflation while reporting failure rates.

## Background

[Amit Patel, Introduction to A*](https://theory.stanford.edu/~amitp/GameProgramming/AStarComparison.html) explains the roles of path cost and heuristic priority. The numbers above come from this repository's simulator. They are independent of the reference's examples.
