# Defence (Blue Team)

Placeholder for the defended system.

Suggested interface so the attack can be re-run unchanged:

- Put the defence between the RTL's `activate`/`row` outputs and `DRAMBank`
  (for example a counter-based or probabilistic neighbour-refresh mechanism),
  or as a Verilog module that wraps `attack/attacker.v`.
- Add a cocotb test for it in `testbench_or_experiments/bridge.py` and an entry
  in `EXPERIMENTS` in `testbench_or_experiments/run.py`.
- Save plots and logs to `results/` so they sit beside the clean and attack results.
