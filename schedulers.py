"""Schedulers with persistent node-level pheromone (stale under churn)."""
import numpy as np
from sim import evaluate

class Ctx:
    def __init__(self, demand, mem, deadline, cls, backlog, cap, link_lat,
                 p_idle, p_peak, alpha, beta, gamma, rng, node_mem=None):
        self.demand = demand; self.mem = mem; self.deadline = deadline
        self.cls = cls; self.backlog = backlog; self.cap = cap
        self.link_lat = link_lat; self.p_idle = p_idle; self.p_peak = p_peak
        self.alpha = alpha; self.beta = beta; self.gamma = gamma
        self.rng = rng; self.node_mem = node_mem
        self.n_tasks = demand.shape[0]; self.n_nodes = cap.shape[0]
    def fit(self, assign):
        return evaluate(assign, self.demand, self.mem, self.deadline, self.cls,
                        self.backlog, self.cap, self.link_lat, self.p_idle,
                        self.p_peak, self.alpha, self.beta, self.gamma,
                        node_mem=self.node_mem)

def round_robin(ctx, **kw):
    a = np.array([i % ctx.n_nodes for i in range(ctx.n_tasks)], dtype=int)
    return a, ([ctx.fit(a)] if ctx.n_tasks else [0.0])

def least_connection(ctx, **kw):
    if ctx.n_tasks == 0:
        return np.zeros(0, dtype=int), [0.0]
    load = ctx.backlog.copy().astype(float)
    a = np.zeros(ctx.n_tasks, dtype=int)
    for idx in np.lexsort((ctx.demand, -ctx.cls)):
        n = int(np.argmin(load / ctx.cap)); a[idx] = n; load[n] += ctx.demand[idx]
    return a, [ctx.fit(a)]

def _heuristic_matrix(ctx):
    base = ctx.cap[None, :] / (1.0 + ctx.link_lat[None, :] * 50.0)
    relief = 1.0 / (1.0 + ctx.backlog[None, :] / (ctx.cap[None, :] + 1e-9))
    return base * relief + 1e-9

def _aco_construct(ctx, tau_node, eta, n_ants, alpha_p=1.0, beta_p=2.0):
    nt, nn = ctx.n_tasks, ctx.n_nodes
    ants = np.zeros((n_ants, nt), dtype=int)
    if nt == 0:
        return ants
    prob = (tau_node[None, :] ** alpha_p) * (eta ** beta_p)
    prob = prob / prob.sum(axis=1, keepdims=True)
    cum = np.cumsum(prob, axis=1)
    for k in range(n_ants):
        r = ctx.rng.random((nt, 1)); ants[k] = (r < cum).argmax(axis=1)
    return ants

def _aco_core(ctx, iters, n_ants, rho0, adaptive, sigma_u, state, key,
              alpha_p=1.0, beta_p=2.0):
    nt, nn = ctx.n_tasks, ctx.n_nodes
    tau = state.get(key)
    if tau is None or tau.shape[0] != nn:
        tau = np.ones(nn)
    eta = _heuristic_matrix(ctx)
    best, best_f = None, np.inf; curve = []
    for _ in range(iters):
        ants = _aco_construct(ctx, tau, eta, n_ants, alpha_p, beta_p)
        fits = np.array([ctx.fit(a) for a in ants])
        i = int(np.argmin(fits))
        if fits[i] < best_f:
            best_f, best = fits[i], ants[i].copy()
        if adaptive:
            iter_var = float(np.std(fits)) / (abs(np.mean(fits)) + 1e-6)
            rho = min(rho0 * (1.0 + sigma_u + iter_var), 0.9)
        else:
            rho = rho0
        tau *= (1.0 - rho)
        for a, f in zip(ants, fits):
            np.add.at(tau, a, 1.0 / (f + 1e-6))
        tau = np.clip(tau, 1e-3, 1e6)
        curve.append(best_f)
    state[key] = tau
    return best, best_f, curve

def standalone_aco(ctx, iters=60, n_ants=20, rho=0.1, state=None, **kw):
    if ctx.n_tasks == 0:
        return np.zeros(0, dtype=int), [0.0]
    if state is None:
        state = {}
    best, _, curve = _aco_core(ctx, iters, n_ants, rho, False, 0.0, state, "aco")
    return best, curve

def _decode(pos):
    return pos.argmax(axis=1)

def standalone_pso(ctx, iters=60, n_particles=30, w_max=0.9, w_min=0.4,
                   c1=1.5, c2=1.5, v_max=2.0, **kw):
    nt, nn = ctx.n_tasks, ctx.n_nodes
    if nt == 0:
        return np.zeros(0, dtype=int), [0.0]
    rng = ctx.rng
    pos = rng.random((n_particles, nt, nn)); vel = np.zeros_like(pos)
    pbest = pos.copy(); pbest_f = np.array([ctx.fit(_decode(p)) for p in pos])
    g = int(np.argmin(pbest_f)); gbest = pbest[g].copy(); gbest_f = pbest_f[g]
    curve = []
    for t in range(iters):
        w = w_max - (w_max - w_min) * (t / max(iters - 1, 1))
        r1 = rng.random(pos.shape); r2 = rng.random(pos.shape)
        vel = w * vel + c1 * r1 * (pbest - pos) + c2 * r2 * (gbest[None] - pos)
        vel = np.clip(vel, -v_max, v_max); pos = pos + vel
        fits = np.array([ctx.fit(_decode(p)) for p in pos])
        imp = fits < pbest_f; pbest[imp] = pos[imp]; pbest_f[imp] = fits[imp]
        g = int(np.argmin(pbest_f))
        if pbest_f[g] < gbest_f:
            gbest_f = pbest_f[g]; gbest = pbest[g].copy()
        curve.append(gbest_f)
    return _decode(gbest), curve

def woa(ctx, iters=60, n_whales=30, b=1.0, **kw):
    nt, nn = ctx.n_tasks, ctx.n_nodes
    if nt == 0:
        return np.zeros(0, dtype=int), [0.0]
    rng = ctx.rng
    pos = rng.random((n_whales, nt, nn))
    fits = np.array([ctx.fit(_decode(p)) for p in pos])
    g = int(np.argmin(fits)); best = pos[g].copy(); best_f = fits[g]; curve = []
    for t in range(iters):
        a = 2 - 2 * (t / max(iters - 1, 1))
        for i in range(n_whales):
            r = rng.random(); A = 2 * a * r - a; C = 2 * rng.random(); p = rng.random()
            if p < 0.5:
                if abs(A) < 1:
                    D = abs(C * best - pos[i]); pos[i] = best - A * D
                else:
                    rand = pos[rng.integers(n_whales)]
                    D = abs(C * rand - pos[i]); pos[i] = rand - A * D
            else:
                D = abs(best - pos[i]); l = rng.uniform(-1, 1)
                pos[i] = D * np.exp(b * l) * np.cos(2 * np.pi * l) + best
            f = ctx.fit(_decode(pos[i]))
            if f < best_f:
                best_f = f; best = pos[i].copy()
        curve.append(best_f)
    return _decode(best), curve

def _pso_refine(ctx, seed_assign, seed_f, n_particles, iters, w_max, w_min,
                c1, c2, v_max, aco_bias, use_aco_seed):
    nt, nn = ctx.n_tasks, ctx.n_nodes; rng = ctx.rng
    if use_aco_seed and aco_bias is not None:
        base = aco_bias / (aco_bias.sum() + 1e-9)
        base = np.tile(base[None, :], (nt, 1))
        pos = np.stack([base + 0.1 * rng.standard_normal((nt, nn))
                        for _ in range(n_particles)])
    else:
        pos = rng.random((n_particles, nt, nn))
    vel = np.zeros_like(pos); pbest = pos.copy()
    pbest_f = np.array([ctx.fit(_decode(p)) for p in pos])
    g = int(np.argmin(pbest_f)); gbest = pbest[g].copy(); gbest_f = pbest_f[g]
    if seed_assign is not None and seed_f < gbest_f:
        elite = np.full((nt, nn), -1.0); elite[np.arange(nt), seed_assign] = 1.0
        gbest = elite.copy(); gbest_f = seed_f
        w_idx = int(np.argmax(pbest_f))
        pos[w_idx] = elite.copy(); pbest[w_idx] = elite.copy(); pbest_f[w_idx] = seed_f
    curve = []
    for t in range(iters):
        w = w_max - (w_max - w_min) * (t / max(iters - 1, 1))
        r1 = rng.random(pos.shape); r2 = rng.random(pos.shape)
        vel = w * vel + c1 * r1 * (pbest - pos) + c2 * r2 * (gbest[None] - pos)
        vel = np.clip(vel, -v_max, v_max); pos = pos + vel
        fits = np.array([ctx.fit(_decode(p)) for p in pos])
        imp = fits < pbest_f; pbest[imp] = pos[imp]; pbest_f[imp] = fits[imp]
        g = int(np.argmin(pbest_f))
        if pbest_f[g] < gbest_f:
            gbest_f = pbest_f[g]; gbest = pbest[g].copy()
        curve.append(gbest_f)
    final = _decode(gbest)
    if seed_assign is not None and ctx.fit(final) > seed_f:
        return seed_assign, curve
    return final, curve

def adaptiswarm_edge(ctx, iters=60, n_ants=20, n_particles=30, rho0=0.1,
                     w_max=0.9, w_min=0.4, c1=1.5, c2=1.5, v_max=2.0,
                     sigma_u=0.0, use_adaptive=True, use_pso=True,
                     use_aco_seed=True, state=None, key="adapti", **kw):
    nt, nn = ctx.n_tasks, ctx.n_nodes
    if nt == 0:
        return np.zeros(0, dtype=int), [0.0]
    if state is None:
        state = {}
    if use_pso:
        aco_iters = max(1, iters // 2); pso_iters = iters - aco_iters
    else:
        aco_iters = iters; pso_iters = 0
    best, best_f, curve = _aco_core(ctx, aco_iters, n_ants, rho0,
                                    use_adaptive, sigma_u, state, key)
    if not use_pso:
        return best, curve
    aco_bias = state[key]
    final, pcurve = _pso_refine(ctx, best, best_f, n_particles, pso_iters,
                                w_max, w_min, c1, c2, v_max, aco_bias, use_aco_seed)
    return final, curve + pcurve
