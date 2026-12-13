# Terrain Search

**How much extra route cost buys a smaller search?**

At 18% wall probability, A* expanded **330 nodes** on average against **1,628** for Dijkstra. Both returned the same minimum cost on all 127 reachable maps. With a heuristic weight of 1.5 the search expanded 178 nodes but paid a mean 3.59% cost premium.

![Queue pops excluding stale entries across wall probability conditions](results.svg)

[Study design and limitations](REPORT.md) · [Raw trials](trials.csv) · [Paired intervals](summary.csv) · [Portfolio](https://github.com/the4z)

## Reproduce the experiment

Use a fresh Python 3.13 environment. From this directory run

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python study.py
python inspect_trial.py 0.18 --compare W1.5 A-star
python inspect_trial.py 0.18 --seed 96
```

The study writes fresh CSV files under `results/`. Compare them with the root snapshots. Add `--data results/trials.csv` to the comparison command to analyze the new run. For a quick smoke test use `python study.py --runs 4 --out smoke`.

Open [explore.html](explore.html) **locally after downloading** to switch metrics, compare means and medians, and inspect a selected condition. It embeds the published summary and works offline. The final command writes `trace.csv`. Each row gives one route cell, its entry cost and total expansions. Rows use zero-based coordinates. Unreachable maps have no route to export.

## Read the experiment

- [Core model](planner.py) implements the scenario and all four methods.
- [Runner](study.py) pairs trials by seed and computes bootstrap intervals.
- [Trace and pair comparison](inspect_trial.py) lets you inspect a single case or change the reference method.
- [Model tests](test_planner.py) and [study tests](test_study.py) cover numerical behavior and reproducibility.

## Tóm tắt tiếng Việt

Ở mức 18% vật cản, A* giảm khoảng 80% số lần mở rộng nút so với Dijkstra và vẫn tìm được đường có cùng chi phí. Tăng trọng số lên 1,5 giảm thêm số nút cần mở rộng, nhưng chi phí đường đi tăng trung bình 3,59% trên các bản đồ có lời giải.

This is an AI-assisted computational study with synthetic data. No hardware measurements or peer review are claimed.
