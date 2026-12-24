# Rowhammer-Simulator

A Rowhammer attack and Target Row Refresh (TRR) defence, simulated. A Python
model of a DRAM bank is driven by Verilog modules through cocotb, with an
optional TRR controller placed between them.

Experimental sequence: **Clean → Attacked → Defended → Re-Attack**

- Attack paper: Y. Kim et al., "Flipping Bits in Memory Without Accessing Them:
  An Experimental Study of DRAM Disturbance Errors," ISCA 2014,
  doi:10.1109/ISCA.2014.6853210
- Defence paper: M. Marazzi et al., "ProTRR: Principled yet Optimal In-DRAM
  Target Row Refresh," IEEE S&P 2022, doi:10.1109/SP46214.2022.9833664

Reproduction level: **Level 2** (same core mechanism, simplified model).

## Project structure

```
common/                     shared DRAM model used by every experiment
  dram_model.py             DRAMBank: per-cell charge, leakage, neighbour disturbance
clean/                      clean baseline
  benign.v                  benign RTL: walks rows in order, no repeated activations
attack/                     Red Team
  attacker.v                RTL attacker: alternates activations between rows 127 and 129
  hammer_python.py          pure-Python single-sided hammer
defence/                    Blue Team
  trr.py                    TRR controller, adapted from TRR_ideal (Marazzi et al.)
testbench_or_experiments/
  bridge.py                 cocotb tests for all four conditions
  run.py                    builds the RTL with Icarus Verilog and runs the tests
results/                    plots, waveform screenshots and test results used as evidence
```

| Condition          | Command argument | Design              | Expected result                      |
|--------------------|------------------|---------------------|--------------------------------------|
| Clean system       | `clean`          | `clean/benign.v`    | No bit flips in victim row 128       |
| Attacked system    | `attack`         | `attack/attacker.v` | Victim row flips; `HCfirst` reported |
| Defended clean     | `defended_clean` | `clean/benign.v`    | No flips anywhere in the bank        |
| Re-attack with TRR | `defence`        | `attack/attacker.v` | No flips anywhere in the bank        |

## Requirements

- Python 3.10+ (tested on 3.14)
- [Icarus Verilog](https://steveicarus.github.io/iverilog/) (`iverilog` on your `PATH`)
  - Arch: `sudo pacman -S iverilog`
  - Ubuntu/Debian: `sudo apt install iverilog`
  - macOS: `brew install icarus-verilog`
- Optional: [GTKWave](https://gtkwave.sourceforge.net/) to view waveforms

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
python testbench_or_experiments/run.py                   # all four conditions
python testbench_or_experiments/run.py clean             # clean baseline only
python testbench_or_experiments/run.py attack            # attack only
python testbench_or_experiments/run.py defended_clean    # benign access with TRR
python testbench_or_experiments/run.py defence           # re-attack with TRR
python testbench_or_experiments/run.py defence --interval 8
```

`--interval T` sets how many demand activations pass between TRR refresh
opportunities (default 4). At `T = 4` both defended tests pass. At `T = 8` the
re-attack is expected to fail its test, because bits flip despite TRR; that
failure is the result reported for the longer interval.

The log reports `HCfirst` (the clock cycle where the victim row's first bit
flips), the number of victim bits flipped, the bank-wide flip count, and for
defended runs the number of TRR refreshes. Outputs written to `results/`:

- `clean_rtl.png`, `hammer_rtl.png`, `defended_clean_rtl.png`, `defence_rtl.png`:
  bits flipped in the victim row against clock cycle
- `<condition>_results.xml`: cocotb test results

Defended runs at different intervals write to the same file names, so rename
the outputs after each run you want to keep.

Waveforms (`.fst`) are written to `testbench_or_experiments/` and open in
GTKWave, for example `gtkwave testbench_or_experiments/attacker.fst`.
`results/clean_waveform.png` and `results/attack_waveform.png` are screenshots
of these traces.

To change which rows are hammered, edit the `AGG0`/`AGG1` parameters in
`attack/attacker.v` and `VICTIM` in `testbench_or_experiments/bridge.py`.

### Pure-Python model

```bash
python attack/hammer_python.py
```

This runs a single-sided hammer on a 1024×1024 bank and saves `results/sweep.png`.

## Use of published code

No code or data from the original authors was used. All code in this
repository was written by the team. Third-party code is limited to the
open-source libraries in `requirements.txt` and Icarus Verilog.

## Generated files

`sim_build/`, `__pycache__/` and waveform files are generated on each run and
are ignored by git. Plots in `results/` are kept, because they are submission
evidence.
