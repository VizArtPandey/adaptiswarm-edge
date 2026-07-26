"""Parallel experiment driver. Produces results.json + convergence.png."""
import json, time, sys, os
import numpy as np
from multiprocessing import Pool, cpu_count, freeze_support
from scipy.stats import friedmanchisquare, rankdata, wilcoxon
import runner, convergence as cv

N_STEPS = 15
ITERS = 40
TOPOS = [10, 25, 50]
LAMBDAS = [10, 50, 100, 200]
BASELINES = ["RoundRobin", "LeastConn", "ACO", "PSO", "WOA", "AdaptiSwarm"]
METRICS = ["latency_ms", "utilization", "energy", "jain", "A_deadline", "all_deadline", "conv_iter"]


def worker(args):
    name, nn, lam, seed = args
    return runner.run_episode(name, nn, lam, seed, n_steps=N_STEPS, iters=ITERS, probe_step=8)


def run_all(nn, lam, names, n_runs):
    tasks = [(n, nn, lam, s) for s in range(n_runs) for n in names]
    with Pool(processes=min(8, cpu_count())) as p:
        results = p.map(worker, tasks)
    out = {n: {k: [] for k in METRICS} for n in names}
    for r, (n, _, _, _) in zip(results, tasks):
        for k in METRICS:
            out[n][k].append(r[k])
    return out


def mean_std(v):
    a = np.array(v, dtype=float)
    return [float(a.mean()), float(a.std())]


def rank_biserial(x, y):
    """Matched-pairs rank-biserial effect size for x - y."""
    d = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    d = d[d != 0]
    if d.size == 0:
        return 0.0
    ranks = rankdata(np.abs(d))
    denom = float(ranks.sum())
    return float((ranks[d > 0].sum() - ranks[d < 0].sum()) / denom)


def holm_adjust(p_values):
    """Holm family-wise adjusted p-values in original input order."""
    p = np.asarray(p_values, dtype=float)
    order = np.argsort(p)
    adjusted = np.empty_like(p)
    running = 0.0
    m = len(p)
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * p[idx])
        adjusted[idx] = min(running, 1.0)
    return adjusted


def main():
    DIR = os.path.dirname(os.path.abspath(__file__))
    n_runs = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    t0 = time.time()
    grid = {}
    for nn in TOPOS:
        grid[nn] = {}
        for lam in LAMBDAS:
            out = run_all(nn, lam, BASELINES, n_runs)
            grid[nn][lam] = {m: {k: out[m][k] for k in METRICS} for m in BASELINES}
            print(f"[grid {time.time()-t0:.0f}s] nodes={nn} lam={lam}", flush=True)

    conv_methods = ["ACO", "PSO", "WOA", "AdaptiSwarm"]
    conv_iters = {m: [] for m in conv_methods}
    curve_acc = {m: [] for m in conv_methods}
    for s in range(n_runs):
        curves, cc, tgt = cv.run_curves(25, 100, seed=s, iters=ITERS, methods=conv_methods)
        for m in conv_methods:
            conv_iters[m].append(cc[m])
            curve_acc[m].append(curves[m])
    conv_curve_mean = {m: np.mean(np.stack(curve_acc[m]), axis=0).tolist() for m in conv_methods}

    abl_ep_names = ["Abl_ACOonly", "Abl_PSOrand", "Abl_PSOseed", "AdaptiSwarm"]
    abl_cv_names = ["Abl_ACOonly", "Abl_PSOrand", "Abl_PSOseed", "AdaptiSwarm"]
    abl_ep = {m: {k: [] for k in ["latency_ms", "utilization", "jain"]} for m in abl_ep_names}
    abl_cv = {m: [] for m in abl_cv_names}
    for s in range(n_runs):
        for m in abl_ep_names:
            r = runner.run_episode(m, 50, 200, seed=s, n_steps=N_STEPS, iters=ITERS, probe_step=8)
            for k in abl_ep[m]:
                abl_ep[m][k].append(r[k])
        _, cc, _ = cv.run_curves(50, 200, seed=s, iters=ITERS, methods=abl_cv_names)
        for m in abl_cv_names:
            abl_cv[m].append(cc[m])

    W = {}
    ST = {}
    for nn in TOPOS:
        W[nn] = {}
        ST[nn] = {}
        for lam in LAMBDAS:
            W[nn][lam] = {}
            ST[nn][lam] = {"wilcoxon": {}}
            a_lat = np.array(grid[nn][lam]["AdaptiSwarm"]["latency_ms"])
            comparison_methods = [m for m in BASELINES if m != "AdaptiSwarm"]
            raw_p = []
            interim = []
            for m in comparison_methods:
                baseline_lat = np.array(grid[nn][lam][m]["latency_ms"])
                try:
                    statistic, p = wilcoxon(a_lat, baseline_lat)
                except ValueError:
                    statistic = float("nan")
                    p = float("nan")
                W[nn][lam][m] = float(p)
                raw_p.append(p)
                interim.append((m, statistic, p, rank_biserial(a_lat, baseline_lat)))
            adjusted_p = holm_adjust(raw_p)
            for (m, statistic, p, effect), p_holm in zip(interim, adjusted_p):
                ST[nn][lam]["wilcoxon"][m] = {
                    "statistic": float(statistic),
                    "p_raw": float(p),
                    "p_holm": float(p_holm),
                    "rank_biserial": float(effect),
                }

            samples = [np.array(grid[nn][lam][m]["latency_ms"]) for m in BASELINES]
            friedman_stat, friedman_p = friedmanchisquare(*samples)
            run_ranks = np.vstack(
                [rankdata([grid[nn][lam][m]["latency_ms"][i] for m in BASELINES])
                 for i in range(n_runs)]
            )
            ST[nn][lam]["friedman"] = {
                "statistic": float(friedman_stat),
                "p": float(friedman_p),
                "mean_ranks": {
                    m: float(run_ranks[:, idx].mean())
                    for idx, m in enumerate(BASELINES)
                },
            }

    S = {}
    for nn in TOPOS:
        S[nn] = {}
        for lam in LAMBDAS:
            S[nn][lam] = {m: {k: mean_std(grid[nn][lam][m][k]) for k in METRICS} for m in BASELINES}

    out = dict(
        config=dict(n_runs=n_runs, n_steps=N_STEPS, iters=ITERS, topos=TOPOS, lambdas=LAMBDAS, baselines=BASELINES),
        summary=S,
        wilcoxon=W,
        statistical_tests=ST,
        convergence=dict(iters={m: mean_std(conv_iters[m]) for m in conv_methods}, curves=conv_curve_mean),
        ablation=dict(
            episode={m: {k: mean_std(abl_ep[m][k]) for k in abl_ep[m]} for m in abl_ep},
            convergence={m: mean_std(abl_cv[m]) for m in abl_cv},
        ),
    )
    with open(os.path.join(DIR, "results.json"), "w") as f:
        json.dump(out, f, indent=2)
    print(f"[json {time.time()-t0:.0f}s]", flush=True)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.figure(figsize=(6, 4))
    styles = {"ACO": "C0--", "PSO": "C1-.", "WOA": "C2:", "AdaptiSwarm": "C3-"}
    for m in conv_methods:
        plt.plot(range(1, ITERS + 1), conv_curve_mean[m], styles[m], label=m, linewidth=1.8)
    plt.xlabel("Iteration")
    plt.ylabel("Best fitness $F(\\mathcal{A})$")
    plt.title("Convergence (25-node, $\\lambda=100$ tasks/s)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.yscale("log")
    plt.tight_layout()
    plt.savefig(os.path.join(DIR, "../images/convergence.png"), dpi=160)
    print(f"[done {time.time()-t0:.0f}s]", flush=True)


if __name__ == "__main__":
    freeze_support()
    main()
