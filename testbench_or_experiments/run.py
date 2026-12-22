"""Build and run the RTL co-simulations with Icarus Verilog.

Usage (from the repository root):
    python testbench_or_experiments/run.py           # clean + attack
    python testbench_or_experiments/run.py clean
    python testbench_or_experiments/run.py attack
"""
import sys
from pathlib import Path

from cocotb_tools.runner import get_runner

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# name -> (Verilog source, top-level module, cocotb test in bridge.py)
EXPERIMENTS = {
    "clean":  (ROOT / "clean" / "benign.v",    "benign",   "clean_test"),
    "attack": (ROOT / "attack" / "attacker.v", "attacker", "hammer_test"),
    # "defence": add the defended system here once it exists.
}


def run(name):
    source, toplevel, testcase = EXPERIMENTS[name]
    build_dir = ROOT / "sim_build" / name
    runner = get_runner("icarus")
    runner.build(
        sources=[source],
        hdl_toplevel=toplevel,
        build_dir=build_dir,
        waves=True,
    )
    runner.test(
        hdl_toplevel=toplevel,
        test_module="bridge",
        testcase=testcase,
        test_dir=HERE,
        build_dir=build_dir,
        results_xml=str(ROOT / "results" / f"{name}_results.xml"),
        waves=True,
    )


if __name__ == "__main__":
    names = sys.argv[1:] or list(EXPERIMENTS)
    for n in names:
        if n not in EXPERIMENTS:
            sys.exit(f"unknown experiment '{n}', choose from {list(EXPERIMENTS)}")
        run(n)
