"""Proactive target row refresh, adapted from TRR_ideal (Marazzi et al. 2022)"""

import numpy as np

from common.dram_model import DRAMBank


class TargetRowRefresh:
    """Place between the source of ACT commands and a freshly initialised bank

    Every T demand ACTs, refresh one row; controller knows the
    physical neighbours, but not the observed victim nor the original data
    """

    def __init__(self, bank: DRAMBank, interval: int = 4):
        if not isinstance(interval, int) or isinstance(interval, bool) or interval < 1:
            raise ValueError("interval must be a positive integer")
        self.bank = bank
        self.interval = interval
        self.counts = np.zeros(bank.n_rows, dtype=np.int64)
        self.activations = 0
        self.refreshes = 0

    def _disturb(self, row: int) -> None:
        # The shared bank validates the index and disturbs just these neighbours
        # ACT does not restore its own row in this model, so retain personal count
        self.bank.activate(row)
        if row > 0: # lower neighbour
            self.counts[row - 1] += 1
        if row + 1 < self.bank.n_rows: # upper neighbour
            self.counts[row + 1] += 1

    def activate(self, row: int) -> int | None:
        """Forward one demand ACT and return the row refreshed, if any"""
        self._disturb(row)
        self.activations += 1
        if self.activations % self.interval:
            return None

        # Highest count wins, on even lowest address wins for deterministic simplicity
        target = int(self.counts.argmax())
        if self.counts[target] == 0:
            return None

        # Sense and restore the CURRENT bits: 0s (bits lost) stay 0
        self.bank.memory[target] = self.bank.read_row(target)
        self.counts[target] = 0
        # A refresh also disturbs neighbours, but cannot schedule another TRR
        self._disturb(target)
        self.refreshes += 1
        return target
