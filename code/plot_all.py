import json
import os
import matplotlib.pyplot as plt
import numpy as np

# Load results
DIR = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(DIR, "results.json"), "r") as f:
    R = json.load(f)

S = R["summary"]
topos = R["config"]["topos"]
lambdas = R["config"]["lambdas"]
baselines = R["config"]["baselines"]

# Create output dir if not exists
os.makedirs(os.path.join(DIR, "../images"), exist_ok=True)

# Color and style palette for consistency
colors = {
    "RoundRobin": "#7f7f7f",     # Gray
    "LeastConn": "#bcbd22",      # Olive
    "ACO": "#1f77b4",            # Blue
    "PSO": "#ff7f0e",            # Orange
    "WOA": "#2ca02c",            # Green
    "AdaptiSwarm": "#d62728"     # Red
}
markers = {
    "RoundRobin": "o",
    "LeastConn": "s",
    "ACO": "^",
    "PSO": "d",
    "WOA": "v",
    "AdaptiSwarm": "*"
}
linestyles = {
    "RoundRobin": ":",
    "LeastConn": "-.",
    "ACO": "--",
    "PSO": "--",
    "WOA": ":",
    "AdaptiSwarm": "-"
}
names = {
    "RoundRobin": "Round Robin",
    "LeastConn": "Least Conn.",
    "ACO": "ACO",
    "PSO": "PSO",
    "WOA": "WOA",
    "AdaptiSwarm": "AdaptiSwarm (Ours)"
}

# 1. Convergence Plot (25 nodes, lam=100)
plt.figure(figsize=(5.5, 4))
conv_methods = ["ACO", "PSO", "WOA", "AdaptiSwarm"]
curves = R["convergence"]["curves"]
iters = R["config"]["iters"]

for m in conv_methods:
    plt.plot(
        range(1, iters + 1), 
        curves[m], 
        color=colors[m], 
        linestyle=linestyles[m], 
        marker=markers[m], 
        markevery=5,
        label=names[m], 
        linewidth=2.0,
        markersize=6
    )

plt.xlabel("Iteration", fontsize=11)
plt.ylabel("Best Fitness $F(x)$", fontsize=11)
plt.title("Convergence (25-node, $\\lambda=100$)", fontsize=12, fontweight="bold")
plt.legend(fontsize=9, loc="upper right")
plt.grid(True, linestyle=":", alpha=0.6)
plt.yscale("log")
plt.tight_layout()
plt.savefig(os.path.join(DIR, "../images/convergence.png"), dpi=300)
plt.close()
print("Saved convergence.png")

# 2. Latency Trend Plot (across load levels for three node sizes)
# We will make a 1-row, 3-column figure to fit perfectly or a 3-row, 1-column stacked figure.
# Let's stack them vertically (3 rows, 1 column) as it fits nicely in a single IEEE column.
fig, axes = plt.subplots(3, 1, figsize=(5.5, 95/10)) # Adjust height for 3 subplots
fig, axes = plt.subplots(3, 1, figsize=(5.5, 8.5), sharex=True)

for idx, nn in enumerate(topos):
    ax = axes[idx]
    for m in baselines:
        means = []
        stds = []
        for lam in lambdas:
            val = S[str(nn)][str(lam)][m]["latency_ms"]
            means.append(val[0])
            stds.append(val[1])
        ax.errorbar(
            lambdas, 
            means, 
            yerr=stds, 
            color=colors[m], 
            linestyle=linestyles[m], 
            marker=markers[m], 
            label=names[m],
            linewidth=1.5,
            markersize=5,
            capsize=3,
            alpha=0.85
        )
    ax.set_ylabel("Avg Latency (ms)", fontsize=10)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.set_title(f"{nn} Edge Nodes", fontsize=11, fontweight="semibold")
    if idx == 0:
        ax.legend(fontsize=8, loc="upper left", ncol=2)

axes[-1].set_xlabel("Arrival Rate $\\lambda$ (tasks/s)", fontsize=10)
axes[-1].set_xticks(lambdas)
plt.tight_layout()
plt.savefig(os.path.join(DIR, "../images/latency_trend.png"), dpi=300)
plt.close()
print("Saved latency_trend.png")

# 3. Energy Trend Plot (at 50 nodes across load levels)
plt.figure(figsize=(5.5, 4))
for m in baselines:
    means = []
    stds = []
    for lam in lambdas:
        val = S["50"][str(lam)][m]["energy"]
        means.append(val[0])
        stds.append(val[1])
    plt.errorbar(
        lambdas, 
        means, 
        yerr=stds, 
        color=colors[m], 
        linestyle=linestyles[m], 
        marker=markers[m], 
        label=names[m],
        linewidth=1.8,
        markersize=6,
        capsize=3,
        alpha=0.85
    )

plt.xlabel("Arrival Rate $\\lambda$ (tasks/s)", fontsize=11)
plt.ylabel("Energy Consumption (J/step)", fontsize=11)
plt.title("Energy Consumption (50-node)", fontsize=12, fontweight="bold")
plt.xticks(lambdas)
plt.grid(True, linestyle=":", alpha=0.6)
plt.legend(fontsize=9, loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(DIR, "../images/energy_trend.png"), dpi=300)
plt.close()
print("Saved energy_trend.png")

# 4. Ablation Bar Plot (50 nodes, lam=200)
plt.figure(figsize=(5.5, 4))
abl_variants = ["Abl_ACOonly", "Abl_PSOrand", "Abl_PSOseed", "AdaptiSwarm"]
abl_labels = ["V1\nACO only", "V2\nPSO (random)", "V3\nSeeded PSO\n(Static)", "Full\nAdaptiSwarm"]
abl_colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]

means = []
stds = []
for v in abl_variants:
    val = R["ablation"]["episode"][v]["latency_ms"]
    means.append(val[0])
    stds.append(val[1])

bars = plt.bar(
    abl_labels, 
    means, 
    yerr=stds, 
    color=abl_colors, 
    edgecolor="black", 
    alpha=0.8,
    capsize=5,
    width=0.5
)

# Add values above bars
for bar, mean in zip(bars, means):
    yval = bar.get_height()
    plt.text(
        bar.get_x() + bar.get_width()/2.0, 
        yval + max(stds)*0.2 + 1.0, 
        f"{mean:.2f} ms", 
        ha="center", 
        va="bottom", 
        fontsize=9, 
        fontweight="bold"
    )

plt.ylabel("Avg Task Latency (ms)", fontsize=11)
plt.title("Ablation Study (50-node, $\\lambda=200$)", fontsize=12, fontweight="bold")
plt.grid(True, axis="y", linestyle=":", alpha=0.6)
plt.ylim(0, max(means) + max(stds) + 15)
plt.tight_layout()
plt.savefig(os.path.join(DIR, "../images/ablation_latency.png"), dpi=300)
plt.close()
print("Saved ablation_latency.png")
