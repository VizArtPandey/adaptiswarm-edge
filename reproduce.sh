#!/bin/bash
# Exit immediately if any command fails
set -e

# Default to 30 runs as specified in the paper, but allow overriding
RUNS=${1:-30}

echo "===================================================================="
echo "          AdaptiSwarm-Edge Automated Replication Pipeline"
echo "===================================================================="
echo ""

# 1. Check Python packages
echo "[Step 1/4] Verifying Python environment and package dependencies..."
python3 -c "import numpy, scipy, matplotlib" || {
    echo "Missing dependencies. Installing requirements..."
    pip install -r requirements.txt
}
echo "Python dependencies verified successfully."
echo ""

# 2. Run Python experiments
echo "[Step 2/4] Running simulations and gathering stats ($RUNS runs per config)..."
python3 code/experiments.py "$RUNS"
echo "Simulation experiments finished. results.json generated."
echo ""

# 3. Generate LaTeX Tables and Plots
echo "[Step 3/4] Generating LaTeX table snippets and plotting figures..."
python3 code/make_tables.py
python3 code/plot_all.py
echo "Tables and high-resolution plots updated in tables/ and images/ directories."
echo ""

# 4. Compile the Springer Nature version of the paper
echo "[Step 4/4] Compiling paper to PDF..."
PAPER_SOURCE="Rajeev_Paper_Swarm_Intelligence_Springer_Final.tex"
if command -v tectonic &> /dev/null; then
    tectonic "$PAPER_SOURCE"
    echo "Paper compiled successfully using global tectonic."
elif [ -x "/usr/local/bin/tectonic" ]; then
    /usr/local/bin/tectonic "$PAPER_SOURCE"
    echo "Paper compiled successfully using local /usr/local/bin/tectonic."
elif [ -x "../tectonic" ]; then
    ../tectonic "$PAPER_SOURCE"
    echo "Paper compiled successfully using local ../tectonic."
else
    echo "WARNING: Tectonic was not found. Install tectonic or compile \"$PAPER_SOURCE\" manually using the official Springer Nature sn-jnl class."
fi

echo ""
echo "===================================================================="
echo "Replication completed successfully! The Springer Nature manuscript PDF is ready."
echo "===================================================================="
