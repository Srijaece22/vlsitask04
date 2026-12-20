# Simulation Report - Task 04: Document timing and results
*Synthetic practice case. No physical signoff.*

## 1. Purpose
Document the waveforms and timing assumptions of the fictional controller `and_ctrl`, and record validation evidence.

## 2. Inputs
`input/practice-data.csv` (copied unchanged): 16 records, fields `case_id, reset, enable, input_a, input_b, expected_output`. All fields are single-bit logic values (0/1); `case_id` is kept as text. Because no earlier-task output was available here, the baseline was rebuilt from the supplied input: expected_output is 1 only for T08 (reset=0, enable=1, a=1, b=1), which gives the rule `y = ~reset & enable & input_a & input_b`.

## 3. Setup
Icarus Verilog 12.0 for simulation; Python 3 + matplotlib for the checker and plot. Commands are in `README.md`.

## 4. Timing assumptions
| Item | Assumption |
|---|---|
| Design style | Purely combinational, no clock; simulated as zero-delay RTL |
| Time unit / precision | `1ns / 1ps` |
| Vector period | 10 ns per vector, T01 starts at 0 ns, T16 at 150 ns |
| Sampling point | Output sampled 5 ns after inputs change (so any glitch would have settled) |
| Gate/propagation delay | None modelled (0 ns). Real delay would be known only after synthesis and STA, which are out of scope |
| Reset | Active-high, acts combinationally and dominates enable |
| Valid input values | Only `0` or `1`. Empty, `x`, or other values (e.g. `2`) violate the constraint and are rejected, never silently replaced |

## 5. Waveform
See `output/waveform.png` (and `sim/waves.vcd` for a viewer such as GTKWave). The output `y` goes high only in the window 70-80 ns (T08) and is low in every other 10 ns slot, including T16 (150-160 ns) where reset=1 forces it low.

## 6. Results
Simulator log (`sim/sim_log.txt`): all 16 practice vectors PASS, `TOTAL_ERRORS=0`. `output/working-output.csv` also matches an independent Python reference model for every row.

## 7. Validation cases
| ID | Case | Expected | Observed | Result | Evidence |
|---|---|---|---|---|---|
| T01 | Normal input (T08: reset=0, enable=1, a=1, b=1) | y=1 | y=1 | PASS | `sim_log.txt` row T08 @75 ns; waveform |
| T02 | Missing/empty input (simulator S01: input_b=x; checker S02: input_b blank) | y=x (not silently 0/1); blank field rejected | y=x; `REJECT: input_b is empty/missing` | PASS | `sim_log.txt` row S01; `run_checks.py` output |
| T03 | Constraint violation (T16 reset=1 with all else 1; non-binary input_a=2) | y=0 under reset; value 2 rejected | y=0; `REJECT: input_a='2' is not 0/1` | PASS | `sim_log.txt` row T16 @155 ns; `run_checks.py` output |

S01, S02 and S03 are **synthetic extra cases** created by me for this task; they are not in the practice file.

## 8. Changes made
Original CSV unchanged. Added columns in `working-output.csv`: `input_check`, `reference_model`, `simulated_output`, `sample_time_ns`, `pass_fail`.

## 9. Limitations
Zero-delay RTL only. No synthesis, STA, setup/hold analysis, clock-domain checks or physical signoff. The 10 ns period and 5 ns sample point are assumptions of the testbench.
