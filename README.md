# Task 04 - Document timing and results (Simulation report)

VLSI Design Internship, Swynex. **All data is SYNTHETIC (fictional practice case). No physical signoff is claimed.**

## Folder map
| Path | What it is |
|---|---|
| `input/` | Original, unmodified inputs: `practice-data.csv` (16 records, 6 fields), `data-dictionary.csv`, `validation-template.csv` |
| `rtl/and_ctrl.v` | Verilog design (zero-delay RTL): `y = ~reset & enable & input_a & input_b` |
| `tb/tb_and_ctrl.v` | Self-checking testbench (16 practice vectors + synthetic case S01) |
| `sim/` | `vectors.mem` (vectors made from the CSV), `sim_log.txt` (simulator log), `waves.vcd` (waveform dump) |
| `run_checks.py` | Input checker, reference model, waveform plot, validation CSV generator |
| `output/` | `working-output.csv`, `waveform.png`, `validation.csv` |
| `docs/simulation_report.md` | **The simulation report (main deliverable)** |

## Original-to-output workflow
`input/practice-data.csv` -> `sim/vectors.mem` -> Icarus Verilog run -> `sim/sim_log.txt` + `waves.vcd` -> `run_checks.py` -> `output/working-output.csv`, `waveform.png`, `validation.csv`.

## How to reproduce
Tools: Icarus Verilog 12.0, Python 3 with matplotlib.
```
iverilog -o sim/tb.vvp rtl/and_ctrl.v tb/tb_and_ctrl.v
vvp sim/tb.vvp > sim/sim_log.txt
python3 run_checks.py
```
Expected: 16/16 practice vectors PASS, 3/3 validation cases PASS. (`vectors.mem` was generated from the CSV: each line is `reset enable input_a input_b expected_output`.)

## Limitations
Zero-delay RTL simulation only. No synthesis, static timing analysis, gate-level delays, clock or physical signoff. Timing numbers (10 ns per vector, sampling at +5 ns) are testbench assumptions, not measured silicon timing.
