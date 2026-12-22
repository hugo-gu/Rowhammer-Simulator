"""DRAM bank model shared by the clean, attack and defence experiments.

Each cell holds a charge in [0, 1]; a cell reads as 1 while its charge is
above 0.5. Activating a row disturbs (removes charge from) its two physical
neighbours, scaled by a per-cell susceptibility. This disturbance is the
Rowhammer mechanism.
"""
import numpy as np


class DRAMBank():
    def __init__(self, n_rows, n_bits):
        self.n_rows = n_rows
        self.n_bits = n_bits
        self.memory = np.zeros((n_rows, n_bits), dtype=float)
        self.tau = np.full((n_rows, n_bits), 1.0)  # Time constant for decay
        self.dq = 0.01
        rng = np.random.default_rng(0)
        self.suscept = rng.lognormal(0.0, 0.4, (n_rows, n_bits))

    def write_ones(self):
        self.memory.fill(1.0)

    def read_row(self, row):

        if row < 0 or row >= self.n_rows:
            raise ValueError("row index out of bounds")
        return (self.memory[row] > 0.5).astype(int)

    def leakage(self, dt):
        self.memory *= np.exp(-dt / self.tau)

    def activate(self, row):
        if row < 0 or row >= self.n_rows:
            raise ValueError("row index out of bounds")
        if row > 0:
            self.memory[row-1] = self.memory[row-1] - self.dq * self.suscept[row-1]
        if row < self.n_rows - 1:
            self.memory[row+1] = self.memory[row+1] - self.dq * self.suscept[row+1]
