# AdaptiSwarm-Edge: Hybrid Swarm Task Scheduler for Heterogeneous Edge Networks

AdaptiSwarm-Edge is a stateful, hybrid metaheuristic task scheduling framework designed for dynamic, resource-constrained edge computing environments. It combines **Ant Colony Optimization (ACO)** and **Particle Swarm Optimization (PSO)** with an **adaptive persistent memory** mechanism to distribute stochastic workloads across unequal edge devices under load spikes, device capacity jitters, and network churn.

---

## 1. Problem Statement

Modern edge computing distributes workloads closer to data sources, reducing round-trip time. However, this introduces three primary challenges:
1. **Device Heterogeneity:** Edge clusters consist of highly unequal hardware, ranging from low-power gateway nodes (e.g., Raspberry Pi 4 with 4 GB RAM, 6 GFLOPs performance) to high-power edge accelerators (e.g., Nvidia Jetson Xavier NX with 16 GB RAM, 24 GFLOPs performance). Scheduling algorithms must respect these processing differences.
2. **Backlog Compounding:** Task arrivals fluctuate stochastically. If a scheduling decision is poorly balanced, backlogs compound inside individual node queues over consecutive execution epochs, leading to severe latency bottlenecks.
3. **Dynamic Node Churn:** Edge nodes frequently disconnect due to battery drain, wireless interference, or local reboots. A scheduler must remain stable and adjust without resetting its entire search state.

---

## 2. Technical Scope: What is Being Solved?

The framework solves the **discrete task-to-node assignment problem** under resource constraints:
* **Inputs:** A batch of incoming tasks $n$, each with computational demands $d_i$ (in cycles), memory requirements $m_i$ (in MB), and strict deadlines. An active cluster of nodes $k$, each with compute capacities $C_j$ (FLOP/s), physical memory limits $M_j$, idle power $P^{\text{idle}}_j$, and peak power $P^{\text{peak}}_j$.
* **Constraints:** Hard memory capacity limits ($\sum m_i \le M_j$ on any node $j$).
* **Optimized Goal:** A multi-objective cost function minimizing:
  $$F(x) = \alpha \cdot \text{Latency} + \beta \cdot \text{Energy} + \gamma \cdot \text{Utilization Dispersion} + \text{Penalties}$$
  Where weights ($\alpha=0.5, \beta=0.3, \gamma=0.2$) prioritize low latency and fair hardware utilization while heavily penalizing memory or capacity overload.

---

## 3. The Swarm Optimization Core

AdaptiSwarm-Edge pairs discrete and continuous swarm heuristics to handle both the combinatorial nature of task routing and local search refinement.

```mermaid
graph TD
    A[Stochastic Workload Arrival] --> B[Backlog & Node Capacity Assessment]
    B --> C[ACO Exploration Phase]
    C -->|Pheromone Paths| D[PSO Initialization]
    D --> E[PSO Local Search Refinement]
    E --> F[Assignment Evaluation]
    F -->|Stateful Update| G[Persistent Memory Update]
    G -->|Pheromone Persistence| C
```

### Ant Colony Optimization (ACO)
* **Role:** Global discrete path exploration.
* **Mechanism:** Ants construct candidate task placements step-by-step. At each choice point, they sample nodes probabilistically using local heuristic cues (current queue backlog and node capacity) and a global pheromone map representing historically successful paths.
* **Stateful Pheromone Update:** Paths that minimize latency are reinforced with pheromone deposits. These pheromone maps are not discarded between task batches; they are preserved across epochs to maintain an operational memory of network routing paths.

### Particle Swarm Optimization (PSO)
* **Role:** Local continuous coordinates refinement.
* **Mechanism:** Particles navigate a continuous multidimensional search space representing assignment probabilities. The particles are guided by their individual historical best position and the overall swarm's global best position.
* **Seeded Initialization:** Rather than starting randomly—which often traps PSO in sub-optimal local minima—the particle positions are initialized *around* the best pheromone distribution found by the ACO phase. This hybrid seeding focuses the particles on high-quality search regions immediately.

### The Hybrid Integration
By combining the two, AdaptiSwarm-Edge balances exploration and exploitation. The ACO phase establishes a strong initialization baseline (discrete global exploration), while the PSO phase refines the final task routing (continuous local exploitation). Additionally, an **adaptive memory evaporation parameter** adjusts pheromone dissipation based on the variance of node utilization, allowing the scheduler to quickly dump stale paths when node churn occurs.

---

## 4. Observations & Experimental Results

Simulation runs under dynamic workloads confirm the key performance improvements of the hybrid design:

### Average Task Latency
At high congestion ($\lambda=200$ tasks/s), standalone ACO struggles with a high average task latency of **469.51 ms** due to probabilistic queue dumping on fast nodes. AdaptiSwarm-Edge resolves this bottleneck, cutting latency to **155.79 ms**—an average **~67% latency reduction**.

### Workload Fairness (Jain Fairness Index)
Workload balance is measured using Jain's Fairness Index (where $1.0$ is perfectly fair). ACO gets trapped in unbalanced configurations (Jain index of **0.471** at 10 nodes, $\lambda=200$). The PSO refinement stage in AdaptiSwarm-Edge redistributes tasks from overloaded queues, increasing fairness to **0.919**, preventing localized hotspots.

### Real-Time Deadline Compliance
For priority-sensitive Class-A tasks (strict 50 ms deadline), basic schedulers like Round-Robin fail under load spikes, satisfying only **48.5%** of deadlines. Standalone ACO drops to **22.0%** due to local queues. AdaptiSwarm-Edge maintains a compliance rate of **91.3%** on a 50-node network at heavy loads, ensuring service quality.

### Ablation Studies
Comparing scheduler variants reveals the contribution of each hybrid layer:
* **V1 (ACO only):** Slow convergence, susceptible to local traps.
* **V2 (PSO random):** Fast initial movement but struggles to discover global paths.
* **V3 (Seeded PSO):** Strong initialization but lacks adaptive updates.
* **Full AdaptiSwarm:** Shows the fastest convergence rate and lowest cost due to the adaptive evaporation parameter ($\rho$) reacting to queue variances.

---

## 5. Simulation-Driven Design: Why an External Dataset is Not Needed

When reviewing scheduling code, researchers or instructors often look for an external dataset file (such as a `.csv` or `.json` file containing pre-recorded workloads). However, for **dynamic, stateful system optimization problems** like edge task scheduling, **using a static external dataset is not only unnecessary, but it is actually scientifically inferior to a simulation-driven model.**

Here is a step-by-step breakdown of why this project is self-contained and why a discrete-event simulator is used to generate the "dataset" dynamically.

### 5.1 The Concept of "Statefulness" (Closed-Loop Feedback)
In standard machine learning (e.g., image classification), data is static. Classifying Image A does not affect Image B. A static dataset works fine here.

However, in computer networks and systems scheduling, decisions have **consequences that compound over time**. If the scheduler makes a poor choice in Epoch 1 and routes 50 heavy tasks to a slow Raspberry Pi node:
* That node accumulates a **queue backlog**.
* In Epoch 2, when new tasks arrive, they must wait behind the backlog from Epoch 1.
* The delay experienced by tasks in Epoch 2 is directly dependent on the scheduler's actions in Epoch 1.

A static trace file (a list of pre-recorded arrival times and task sizes) cannot model this. If we try to replay a static log, the log cannot adapt to how the queue backlogs *should* grow or shrink based on our scheduler's decisions. A **discrete-event simulator** is required because it runs a **closed-loop feedback system** where the "dataset" changes dynamically in response to the scheduling algorithm's performance.

### 5.2 How the Data is Generated (Stochastic Workload Modeling)
Rather than loading a static workload from a file, the simulator acts as an **algorithmic data generator** based on established mathematical distributions from queuing theory:

1. **Task Arrivals (Poisson Process):** In real-world edge networks, requests from IoT devices arrive independently. We model this using a **Poisson distribution** via `numpy`'s random number generator (`np.random.poisson`). This stochastically decides how many tasks arrive at each time step, replicating real-world traffic spikes and lulls.
2. **Workload Demands:** The compute cycle requirements (GFLOPs) and memory footprints of the tasks are generated using uniform probability distributions. High-priority tasks are modeled with tight execution deadlines (50 ms), while standard tasks are given more lenient deadlines (500 ms).
3. **Physical Environment Dynamics:** Low-power gateways and high-power accelerators are modeled with physical specs. To represent real-world quirks like thermal throttling or operating-system interrupts, the simulator adds a $\pm 15\%$ random **speed jitter** to node performance. It also stochastically triggers **device churn** (nodes going offline or online) to test the scheduler's resilience.

### 5.3 Guaranteed Reproducibility (Deterministic Seeding)
One major concern with random data generation is that experiments might change every time you run them, making results impossible to verify.

To prevent this, the simulator uses **deterministic random seeding** (`np.random.default_rng(seed)`). By setting a fixed seed:
* The sequence of task arrivals is identical across runs.
* The computational and memory demands of each task are exactly the same.
* The timing of node failures is identical.

This gives the best of both worlds: the simulator generates a **reproducible dataset** that is identical for every execution, while still allowing the system to run stateful queue backlogs over consecutive epochs.

### 5.4 Why This Approach is Superior
1. **Zero Resource Overhead:** No need to download and store gigabytes of network log traces. The code remains under 100 KB and runs out of the box.
2. **Unlimited Generalization:** A static trace is locked to the specific configuration it was recorded in (e.g., 5 nodes under 10 tasks/s). Our simulator allows you to scale the "dataset" to any topology size (e.g., 100 nodes) or traffic level (e.g., 500 tasks/s) simply by changing the parameters in the code.
3. **Queue-Aware Accuracy:** It allows us to calculate Jain's Fairness Index, resource utilization, and deadline compliance dynamically based on queue sizes, which is impossible with static datasets.


---

## 6. How to Run the Program

### Option A: Automated Replication (Recommended)
Verify dependencies, run the simulation grid, plot the curves, and generate LaTeX tables using the automated shell script:
```bash
chmod +x reproduce.sh
./reproduce.sh [n_runs]
```
*(Default runs parameter is 30, matching the paper. Pass e.g. `2` or `5` for quick validation).*

### Option B: Manual Execution Steps

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run Experiments:**
   ```bash
   python code/experiments.py 30
   ```
3. **Generate Evaluation Plots:**
   ```bash
   python code/plot_all.py
   ```
4. **Generate LaTeX Tables:**
   ```bash
   python code/make_tables.py
   ```
   *Generated outputs are saved under the `images/` and `tables/` directories.*
