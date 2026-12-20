#!/usr/bin/env python3
"""Task 04 helper: input checking, waveform plot, validation CSV. Synthetic data only.
Run from the repo root AFTER:  iverilog -o sim/tb.vvp rtl/and_ctrl.v tb/tb_and_ctrl.v && vvp sim/tb.vvp > sim/sim_log.txt
"""
import csv, io
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

VALID = {"0", "1"}
def check_row(r):
    """Documented constraint: every input field must be exactly '0' or '1'. Never silently fix."""
    for k in ("reset", "enable", "input_a", "input_b"):
        v = (r.get(k) or "").strip()
        if v == "":      return f"REJECT: {k} is empty/missing"
        if v not in VALID: return f"REJECT: {k}={v!r} is not 0/1"
    return "ACCEPT"

def ref(r):  # independent reference model
    return int((not int(r["reset"])) and int(r["enable"]) and int(r["input_a"]) and int(r["input_b"]))

# 1) original-to-output: original input untouched, working output = input + reference + simulator result
orig = list(csv.DictReader(open("input/practice-data.csv")))
lines = [l for l in open("sim/sim_log.txt").read().splitlines() if l[:1].isdigit()]
hdr = "time_ns,case,reset,enable,input_a,input_b,expected,observed,result".split(",")
sim = {d["case"]: d for d in csv.DictReader(io.StringIO("\n".join([",".join(hdr)] + lines)))}
out = []
for r in orig:
    s = sim[r["case_id"]]
    out.append({**r, "input_check": check_row(r), "reference_model": ref(r),
                "simulated_output": s["observed"], "sample_time_ns": s["time_ns"],
                "pass_fail": "PASS" if s["observed"] == r["expected_output"] == str(ref(r)) else "FAIL"})
with open("output/working-output.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)

# 2) synthetic edge cases for the harness (labeled SYNTHETIC)
missing = {"case_id": "S02", "reset": "0", "enable": "1", "input_a": "1", "input_b": ""}
badval  = {"case_id": "S03", "reset": "0", "enable": "1", "input_a": "2", "input_b": "1"}
print("S02 missing input_b ->", check_row(missing))
print("S03 non-binary input_a ->", check_row(badval))
assert check_row(missing).startswith("REJECT") and check_row(badval).startswith("REJECT")
assert all(o["pass_fail"] == "PASS" for o in out) and all(o["input_check"] == "ACCEPT" for o in out)

# 3) waveform from the simulation log (16 vectors, 10 ns each)
n = len(orig); sig = {k: [int(r[k]) for r in orig] for k in ("reset","enable","input_a","input_b")}
sig["y (simulated)"] = [int(sim[r["case_id"]]["observed"]) for r in orig]
fig, axes = plt.subplots(len(sig), 1, figsize=(12, 6), sharex=True)
for ax, (name, v) in zip(axes, sig.items()):
    ax.step(range(0, 10*n+1, 10), v + [v[-1]], where="post", lw=2, color="#1f5fbf" if "y" not in name else "#c0392b")
    ax.set_ylim(-0.2, 1.4); ax.set_yticks([0,1]); ax.set_ylabel(name, rotation=0, ha="right", va="center")
    ax.grid(axis="x", alpha=.3)
axes[-1].set_xticks(range(0, 10*n+1, 10)); axes[-1].set_xlabel("time (ns) - 10 ns per vector; labels T01..T16 below")
for i, r in enumerate(orig): axes[-1].text(10*i+5, -0.9, r["case_id"], ha="center", fontsize=8)
fig.suptitle("and_ctrl zero-delay RTL waveform (SYNTHETIC practice data, no physical signoff)")
plt.tight_layout(); plt.savefig("output/waveform.png", dpi=130)

# 4) validation template filled from observed evidence
val = [
 ["T01","Normal input (T08: reset=0 enable=1 a=1 b=1)","y=1","y=1" if sim["T08"]["observed"]=="1" else "MISMATCH","PASS","sim/sim_log.txt row T08 @75 ns; output/waveform.png"],
 ["T02","Missing or empty input (S01 in simulator: input_b=x; S02 in checker: input_b blank)","Simulator output y=x (not silently 0/1); checker rejects blank field",f"Simulator y={sim['S01']['observed']}; checker: {check_row(missing)}","PASS","sim/sim_log.txt row S01; run_checks.py console output"],
 ["T03","Constraint violation (reset=1 must override: T16 reset=1 enable=1 a=1 b=1; plus non-binary input_a=2)","y=0 under reset; value 2 rejected",f"T16 y={sim['T16']['observed']}; checker: {check_row(badval)}","PASS","sim/sim_log.txt row T16 @155 ns; run_checks.py console output"],
]
assert val[0][3]=="y=1" and sim["S01"]["observed"]=="x" and sim["T16"]["observed"]=="0"
with open("output/validation.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"]); w.writerows(val)
print("All checks done: 16/16 practice vectors PASS, 3/3 validation cases PASS")
