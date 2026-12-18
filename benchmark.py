"""Benchmark for the Maze Solver: BFS, DFS, UCS, A*.
Same input for every algorithm, 3 grid sizes, 5 runs each, average time + charts.
Run:  python benchmark.py      (needs matplotlib:  pip install matplotlib)
"""
import csv, random
from pathlib import Path
from statistics import mean
from algorithms import NAMES, search, maze, valid
import tracemalloc

ROOT = Path(__file__).parent
SIZES = (20, 50, 100)
RUNS = 5
DENSITY = .25           # same as the "Medium" level in the GUI
SEED = 2026
SCENARIOS = ('Random maze', 'Open grid')

def build(scenario, n):
    if scenario == 'Open grid':
        return [[0] * n for _ in range(n)]
    random.seed(SEED + n)
    return maze(n, density=DENSITY)

def peak_kib(g, s, e, k):
    tracemalloc.start()
    try:
        search(g, s, e, k)
        return tracemalloc.get_traced_memory()[1] / 1024
    finally:
        tracemalloc.stop()

def main():
    rows = []
    for sc in SCENARIOS:
        for n in SIZES:
            g = build(sc, n); s, e = (0, 0), (n - 1, n - 1)
            with (ROOT / 'datasets' / f"{sc.replace(' ', '_').lower()}_{n}x{n}.txt").open('w') as f:
                f.write(f"# {sc} {n}x{n}  (0=open, 1=wall)  start=(0,0) end=({n-1},{n-1})\n")
                f.writelines(''.join(map(str, r)) + '\n' for r in g)
            for k in NAMES:
                times = []
                for _ in range(RUNS):
                    r = search(g, s, e, k); times.append(r['ms'])
                assert valid(g, s, e, r['path'])
                rows.append(dict(Scenario=sc, Size=f'{n}x{n}', Algorithm=k,
                                 Run_times_ms=' | '.join(f'{t:.3f}' for t in times),
                                 Avg_time_ms=round(mean(times), 3),
                                 Path_moves=len(r['path']) - 1, Visited=len(r['visited']),
                                 Peak_frontier=r['peak'], Peak_memory_KiB=round(peak_kib(g, s, e, k), 1)))
                print(rows[-1])
    out = ROOT / 'results'; out.mkdir(exist_ok=True)
    with (out / 'benchmark_results.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    charts(rows, out)

def charts(rows, out):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    colors = dict(zip(NAMES, ('#2a6fbb', '#d9822b', '#3a9d5d', '#b83280')))
    metrics = [('Avg_time_ms', 'Average time (ms), 5 runs', 'chart_time.png'),
               ('Visited', 'Visited cells', 'chart_visited.png'),
               ('Peak_memory_KiB', 'Peak memory (KiB)', 'chart_memory.png')]
    sizes = [f'{n}x{n}' for n in SIZES]
    for key, title, fname in metrics:
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
        for ax, sc in zip(axes, SCENARIOS):
            w = .2
            for i, k in enumerate(NAMES):
                vals = [next(r[key] for r in rows if r['Scenario'] == sc and r['Size'] == sz and r['Algorithm'] == k) for sz in sizes]
                ax.bar([x + (i - 1.5) * w for x in range(3)], vals, w, label=k, color=colors[k])
            ax.set_xticks(range(3)); ax.set_xticklabels(sizes); ax.set_title(sc); ax.set_xlabel('Grid size'); ax.set_ylabel(title)
            ax.grid(axis='y', alpha=.3)
        axes[0].legend(); fig.suptitle(title); fig.tight_layout(); fig.savefig(out / fname, dpi=150); plt.close(fig)

if __name__ == '__main__':
    main()
