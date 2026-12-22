"""Pure-Python single- and double-sided hammer against the DRAM model.

Run from the repository root:  python attack/hammer_python.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.dram_model import DRAMBank  # noqa: E402

RESULTS = ROOT / "results"


def single_side_Hammer(bank, row, max_hammers):
    flipped = []
    i = 0
    for i in range(max_hammers):
        bank.activate(row-1)
        if (bank.read_row(row) ==0).sum() > len(flipped):
            flipped.append((i, (bank.read_row(row) ==0).sum()))
    return i, flipped

def double_side_Hammer(bank, row, max_hammers):
    flipped = []
    i = 0
    for i in range(max_hammers):
        bank.activate(row-1)
        bank.activate(row+1)
        if (bank.read_row(row) ==0).sum() > len(flipped):
            flipped.append((i, (bank.read_row(row) ==0).sum()))
    return i, flipped


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    Bank1 = DRAMBank(n_rows=1024, n_bits=1024)
    Bank1.write_ones()
    hammer = single_side_Hammer(Bank1, 3, 100)
    plt.plot([x[0] for x in hammer[1]], [x[1] for x in hammer[1]], marker="o")
    plt.xlabel("Number of hammers"); plt.ylabel("bits flipped in the victim")
    plt.savefig(RESULTS / "sweep.png")
