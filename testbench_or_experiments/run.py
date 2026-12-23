"""Build and run the RTL co-simulations with Icarus Verilog.

Usage (from the repository root):
    python testbench_or_experiments/run.py           # all four conditions
    python testbench_or_experiments/run.py clean
    python testbench_or_experiments/run.py attack
    python testbench_or_experiments/run.py defended_clean
    python testbench_or_experiments/run.py defence    # re-attack with TRR
"""
import argparse
from pathlib import Path

from cocotb_tools.runner import get_runner, get_results

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

# name -> (Verilog source, top-level module, cocotb test in bridge.py)
EXPERIMENTS = {
    "clean":  (ROOT / "clean" / "benign.v",    "benign",   "clean_test"),
    "attack": (ROOT / "attack" / "attacker.v", "attacker", "hammer_test"),
    "defended_clean": (ROOT / "clean" / "benign.v", "benign", "protected_test"),
    "defence": (ROOT / "attack" / "attacker.v", "attacker", "defence_test"),
}


def run(name, interval=4):
    source, toplevel, testcase = EXPERIMENTS[name]
    build_dir = ROOT / "sim_build" / name
    runner = get_runner("icarus")
    runner.build(
        sources=[source],
        hdl_toplevel=toplevel,
        build_dir=build_dir,
        waves=True,
    )
    xml = runner.test(
        hdl_toplevel=toplevel,
        test_module="bridge",
        testcase=testcase,
        test_dir=HERE,
        extra_env={"TRR_INTERVAL": str(interval)},
        build_dir=build_dir,
        results_xml=str(ROOT / "results" / f"{name}_results.xml"),
        waves=True,
    )
    if get_results(xml) != (1, 0):
        raise SystemExit(f"{name} failed. See {xml}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help=", ".join(EXPERIMENTS))
    parser.add_argument("--interval", type=int, default=4, help="ACTs per TRR opportunity")
    args = parser.parse_args()
    if args.interval < 1:
        parser.error("--interval must be positive")
    (ROOT / "results").mkdir(exist_ok=True)
    for n in args.names or EXPERIMENTS:
        if n not in EXPERIMENTS:
            parser.error(f"unknown experiment '{n}', choose from {list(EXPERIMENTS)}")
        run(n, args.interval)
