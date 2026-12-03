"""Matplotlib charts (headless-safe)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

GOOD, BAD, NEUTRAL = "#3aa655", "#d9534f", "#5b7fbf"


def chart_single(rows, path, title=""):
    names = [r["algorithm"] for r in rows]
    colors = [GOOD if r["optimal"] else (NEUTRAL if r["cut_off"] or not r["found"] else BAD) for r in rows]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    panels = [("Cells expanded (time)", [r["expanded"] for r in rows]),
              ("Max frontier size (memory)", [r["max_frontier"] for r in rows]),
              ("Gap over optimal cost (0 = optimal)", [r["gap"] or 0 for r in rows])]
    for ax, (t, vals) in zip(axes, panels):
        ax.bar(names, vals, color=colors)
        ax.set_title(t)
        ax.tick_params(axis="x", rotation=45)
    fig.suptitle((title + "   " if title else "") + "green = optimal, red = not optimal, blue = no path / cut off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def chart_benchmark(stats, path, title=""):
    names = list(stats)
    runs = next(iter(stats.values()))["runs"]
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
    axes[0].bar(names, [s["expanded_mean"] for s in stats.values()],
                yerr=[s["expanded_sd"] for s in stats.values()], color=NEUTRAL, capsize=3)
    axes[0].set_yscale("log")
    axes[0].set_title("Cells expanded: mean +- sd (log scale)")
    axes[1].bar(names, [s["optimal_rate"] * 100 for s in stats.values()], color=GOOD)
    axes[1].set_ylim(0, 105)
    axes[1].set_title("% of mazes solved OPTIMALLY")
    axes[2].bar(names, [s["gap_mean"] for s in stats.values()],
                yerr=[s["gap_sd"] for s in stats.values()], color=BAD, capsize=3)
    axes[2].set_title("Mean gap over optimal cost")
    for ax in axes:
        ax.tick_params(axis="x", rotation=45)
    fig.suptitle(f"{title}   ({runs} seeds)")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
