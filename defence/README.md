# Defence (Blue Team)

`trr.py` implements a Target Row Refresh controller, adapted from the idealised
TRR_ideal model in Marazzi et al., "ProTRR: Principled yet Optimal In-DRAM
Target Row Refresh," IEEE S&P 2022.

The controller sits between the cocotb bridge and the shared `DRAMBank`:

- It keeps one disturbance counter per row. Each demand activation of row `r`
  increments the counters of rows `r - 1` and `r + 1`.
- Every `T` demand activations (`--interval`, default 4) it refreshes the row
  with the highest count (lowest address wins a tie), then clears that counter.
- A refresh writes back the row's current logical values, so a bit that has
  already flipped stays flipped. A refresh also disturbs its neighbours, but
  does not count as a demand activation.

Run it with `python testbench_or_experiments/run.py defence` (re-attack) or
`defended_clean` (benign access). See the main README for details.
