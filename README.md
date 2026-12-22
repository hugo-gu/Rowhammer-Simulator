# Threadhammer-Simulator

A Rowhammer simulator. A Python model of a DRAM bank (charge leakage plus
disturbance from activating neighbouring rows) is driven by Verilog modules
through cocotb.

Experimental sequence: **Clean → Attacked → Defended → Re-Attack**

## Project structure

```
common/                     shared DRAM model used by every experiment
  dram_model.py             DRAMBank: per-cell charge, leakage, neighbour disturbance
clean/                      clean baseline
  benign.v                  benign RTL: walks rows in order, no repeated activations
attack/                     Red Team
  attacker.v                RTL attacker: alternates activations between two aggressor rows
  hammer_python.py          pure-Python single- and double-sided hammer
defence/                    Blue Team (in progress)
testbench_or_experiments/
  bridge.py                 cocotb tests: clean_test and hammer_test
  run.py                    builds the RTL with Icarus Verilog and runs the tests
results/                    plots, logs and test results used as evidence
```

| Condition          | Source                         | Expected result                       |
|--------------------|--------------------------------|---------------------------------------|
| Clean system       | `clean/benign.v`               | No bit flips in the victim row        |
| Attacked system    | `attack/attacker.v`            | Victim row flips; `HCfirst` reported  |
| Attacked + defence | `defence/` (to be added)       | Prevented, detected or reduced flips  |

## Requirements

- Python 3.10+ (tested on 3.14)
- [Icarus Verilog](https://steveicarus.github.io/iverilog/) (`iverilog` on your `PATH`)
  - Arch: `sudo pacman -S iverilog`
  - Ubuntu/Debian: `sudo apt install iverilog`
  - macOS: `brew install icarus-verilog`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Running

Run every command from the repository root.

### RTL co-simulation

```bash
python testbench_or_experiments/run.py           # clean, then attack
python testbench_or_experiments/run.py clean     # clean baseline only
python testbench_or_experiments/run.py attack    # attack only
```

Each experiment builds into `sim_build/<name>/` and writes waveforms there.
The log reports `HCfirst` (the clock cycle where the victim row's first bit
flips) and the number of victim bits flipped. Outputs written to `results/`:

- `clean_rtl.png`, `hammer_rtl.png`: bits flipped in the victim row against clock cycle
- `clean_results.xml`, `attack_results.xml`: cocotb test results

To change which rows are hammered, edit the `AGG0`/`AGG1` parameters in
`attack/attacker.v` and `VICTIM` in `testbench_or_experiments/bridge.py`.

### Pure-Python model

```bash
python attack/hammer_python.py
```

This runs a single-sided hammer on a 1024×1024 bank and saves `results/sweep.png`.

## Generated files

`sim_build/` and `__pycache__/` are generated on each run and are ignored by
git. Plots in `results/` are kept, because they are submission evidence.
