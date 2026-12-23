"""cocotb tests: feed an RTL module's activate/row outputs into DRAMBank.

clean_test  - benign RTL (clean/benign.v): victim row should not flip
hammer_test - attacker RTL (attack/attacker.v): victim row should flip
protected_test and defence_test - repeat both workloads with TRR enabled
"""
import os
import sys
from pathlib import Path

import cocotb
from cocotb.triggers import RisingEdge, FallingEdge
from cocotb.clock import Clock
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from common.dram_model import DRAMBank  # noqa: E402
from defence.trr import TargetRowRefresh  # noqa: E402

RESULTS = ROOT / "results"
VICTIM = 128
CYCLES = 200


async def drive_bank(dut, title, plot_name, defended=False):
    """Clock the DUT, apply its activations to the bank, record victim flips."""
    bank = DRAMBank(1024, 1024)
    bank.write_ones()
    controller = TargetRowRefresh(bank, int(os.getenv("TRR_INTERVAL", "4"))) if defended else bank

    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    hc_first = None
    history = []
    for cycle in range(CYCLES):
        await FallingEdge(dut.clk)
        if int(dut.activate.value) == 1:
            controller.activate(int(dut.row.value))

        flipped = int((bank.read_row(VICTIM) == 0).sum())
        history.append((cycle, flipped))

        if hc_first is None and flipped > 0:
            hc_first = cycle

    dut._log.info(f"HCfirst (in cycles) = {hc_first}")
    dut._log.info(f"Bits flipped in victim row {VICTIM} after {CYCLES} cycles = {history[-1][1]}")

    bank_errors = sum(int((bank.read_row(r) == 0).sum()) for r in range(bank.n_rows))
    dut._log.info(f"Bank-wide bit flips = {bank_errors}")
    if defended:
        dut._log.info(f"TRR interval = {controller.interval}, ACTs = {controller.activations}, refreshes = {controller.refreshes}")
        title += f" (T={controller.interval})"

    RESULTS.mkdir(exist_ok=True)
    cycles, flips = zip(*history)
    plt.figure()
    plt.plot(cycles, flips)
    if hc_first is not None:
        plt.axvline(hc_first, linestyle="--", label=f"HCfirst = {hc_first}")
        plt.legend()
    plt.xlabel("Clock cycle"); plt.ylabel("Bits flipped in victim row")
    plt.title(title)
    plt.savefig(RESULTS / plot_name)
    plt.close()

    if defended:
        assert controller.refreshes > 0, "no targeted refresh occurred"
        assert bank_errors == 0, "bit flips occurred with TRR enabled"
    return hc_first


@cocotb.test()
async def clean_test(dut):
    hc_first = await drive_bank(dut, "Clean baseline: benign sequential access", "clean_rtl.png")
    assert hc_first is None, "victim flipped under benign access — baseline is not clean"


@cocotb.test()
async def hammer_test(dut):
    hc_first = await drive_bank(dut, "Double-sided hammer driven by RTL attacker", "hammer_rtl.png")
    assert hc_first is not None, "victim never flipped — hammer longer"


@cocotb.test()
async def protected_test(dut):
    await drive_bank(dut, "Benign sequential access with TRR", "defended_clean_rtl.png", defended=True)


@cocotb.test()
async def defence_test(dut):
    await drive_bank(dut, "Double-sided hammer with TRR", "defence_rtl.png", defended=True)
