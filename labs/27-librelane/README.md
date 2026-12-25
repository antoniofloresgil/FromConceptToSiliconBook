# 27 — The accumulator through LibreLane

LibreLane takes the [28-line accumulator](../07-implementation/rtl/accumulator.sv) from SystemVerilog to GDSII in 76 steps and under a minute, using the open SKY130 process. This laboratory runs it four times. The question is not whether the tool finishes. It is what "finished" means. The book discusses the results in [What the run reported](../../chapters/06-asic-implementation/librelane.qmd#sec-librelane-results).

No board is needed. If you cannot run the tools, [reference/](reference/results.json) holds the recorded reports, and they answer every question below.

## Get the tools

The image is a download of several gigabytes and takes about 7.5 GB on disk. The SKY130 files take about 2.2 GB more. Both downloads happen once. Start in the repository or extracted-package root, on Linux or WSL:

```bash
image=ghcr.io/librelane/librelane@sha256:071e8621cccdeffaa00dcc51b36f1e37b1f03aa38bb8d16884e5619fe2243868
pdk=8afc8346a57fe1ab7934ba5a6056ea8b43078e71
mkdir -p labs/work/librelane/pdk
docker pull "$image"
docker run --rm --user "$(id -u):$(id -g)" --env HOME=/tmp \
  --mount "type=bind,source=$PWD/labs/work/librelane/pdk,target=/pdk" "$image" \
  ciel fetch --pdk-root /pdk --pdk-family sky130 -l sky130_fd_sc_hd -l sky130_fd_sc_hvl \
  -l sky130_fd_io -l sky130_ml_xx_hd -l sky130_sram_macros -l sky130_fd_pr "$pdk"
```

The image is LibreLane 3.0.20. The long `pdk` value is the SKY130 version that this release expects.

## Run the four cases

```bash
docker run --rm --network none --user "$(id -u):$(id -g)" --env HOME=/tmp \
  --env PDK_ROOT=/pdk --env "LAB_IMAGE=$image" \
  --mount "type=bind,source=$PWD/labs/work/librelane/pdk,target=/pdk,readonly" \
  --mount "type=bind,source=$PWD,target=/work" -w /work \
  "$image" python3 labs/27-librelane/run.py
```

The four cases run at the same time, with four threads each. If your computer has fewer than 16 threads, add `--threads 2`. Results go to `labs/build/librelane`; add `--output-dir labs/build/another-name` to repeat the run.

| Case | Configuration | Exit code |
|---|---|---:|
| `baseline` | [config.yaml](../07-implementation/config.yaml) | 0 |
| `strict` | the same, with [strict.yaml](strict.yaml) | 2 |
| `repaired` | the same, with `strict.yaml` and [fanout.yaml](fanout.yaml) | 0 |
| `faster` | `config.yaml` with [clock-8ns.yaml](clock-8ns.yaml) | 0 |

LibreLane reads several configuration files in order, and the last value wins. Each added file changes one thing.

After the four runs, a separate Yosys proof compares the repaired gates with the RTL. The default flow does not do this. The proof then receives a netlist with one gate changed, and must reject it.

## Questions

1. **What did the first run hide?** `baseline` ends with exit code 0. Find the warning that `strict` turns into an error, in `baseline/warnings.txt`. At which temperature and voltage does it happen?
2. **Which signal is to blame?** Read the `max slew` table in `baseline/slow-corner-checks.rpt`. Eleven pins fail by nearly the same amount. What do they have in common?
3. **Was the repair free?** Compare cells, area, wire length and slack of `baseline` and `repaired` in `results.json`.
4. **Would you ship the 8 ns version?** `faster` also ends with exit code 0. Read `faster/timing-summary.rpt` before answering.
5. **What did you not write?** Compare the lines of `config.yaml` with those of `baseline/resolved.json`. Choose three values that you would want to review, and explain why.

## Experiments

- Change `MAX_FANOUT_CONSTRAINT` to 8 in your own copy. Predict whether the edges will be fast enough before you run it.
- Replace `fanout.yaml` with a file that sets `DESIGN_REPAIR_MAX_SLEW_PCT: 50`. In our trial, eleven slow edges remained. Find out why in the reports.
- Combine `strict.yaml` with `clock-8ns.yaml`. Which checks stop the flow?
- Give the flow the project's own [constraints.sdc](../07-implementation/constraints.sdc) through `PNR_SDC_FILE` and `SIGNOFF_SDC_FILE`. Compare its assumptions with the generic ones used here.

Submit the prediction, the changed file, the two results and one paragraph on what the evidence does not show.

## Limits

- Timing uses nine conditions supplied by the process files and LibreLane's generic constraints: inputs and outputs take 20% of the period. They are not the needs of a real system.
- The power figure assumes a default activity. It is not a measurement.
- The block has no pads and no scan chain. Passing these checks is not acceptance by a manufacturer.
- Do not compare its area or speed with [Lab 26](../26-rtl-to-layout/README.md) as if only the tool had changed. That laboratory uses another library, another period and other constraints.

## Check the recorded results

```bash
python3 labs/27-librelane/verify_reference.py
```

This recomputes the results from the saved reports and runs no design tool. The GDSII files are not stored; `reference/report.json` keeps their SHA-256 values. GDSII contains dates, so your files will have other values even when the layout is the same.
