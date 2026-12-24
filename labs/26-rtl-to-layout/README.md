# 26 — From SystemVerilog to a checked layout

A complete ASIC flow that fits in your head. The [28-line accumulator](../07-implementation/rtl/accumulator.sv) goes from SystemVerilog to GDSII, and every step leaves a report you can read. Allow about half a minute for the tools once the image is installed. The book walks through the same run in [From 28 lines to a checked layout](../../chapters/06-asic-implementation/rtl-to-gdsii.qmd#sec-small-asic).

No board is needed. If you cannot run the tools, the reports of the recorded run are in [reference/](reference/results.json) and answer every question below.

## Run it

The image is the one used by Labs 16, 21 and 22, a download of about 1.8 GB. Start in the repository or extracted-package root. Linux or WSL:

```bash
image=openroad/orfs@sha256:fd3e27cf1788815be526e86fbe449310d1114bf256fd6c7af9dced6eaf12c699
docker pull "$image"
docker run --rm --network none --user "$(id -u):$(id -g)" --env HOME=/tmp \
  --env "LAB_IMAGE=$image" --mount "type=bind,source=$PWD,target=/work" -w /work \
  "$image" bash -lc 'source /OpenROAD-flow-scripts/env.sh; python3 labs/26-rtl-to-layout/run.py'
```

Windows PowerShell with Docker Desktop:

```powershell
$image = 'openroad/orfs@sha256:fd3e27cf1788815be526e86fbe449310d1114bf256fd6c7af9dced6eaf12c699'
docker pull $image
docker run --rm --network none --env HOME=/tmp --env "LAB_IMAGE=$image" `
  --mount "type=bind,source=${PWD},target=/work" -w /work $image `
  bash -lc 'source /OpenROAD-flow-scripts/env.sh; python3 labs/26-rtl-to-layout/run.py'
```

The results go to `labs/build/rtl-to-layout`. The command ends with a list of PASS and FAIL lines and returns an error if any check fails. It never overwrites a previous run: add `--output-dir labs/build/another-name` to repeat it.

## What each step answers

| Step | Question | Read this |
|---|---|---|
| Simulation | Does the RTL add correctly? | `simulate-rtl.txt` |
| Synthesis | Which library cells, and how much area? | `synthesis.txt` |
| Placement, clock tree, repair, routing | Which path is the longest? Is any path too short? | `final-setup.rpt`, `final-hold.rpt` |
| Equivalence and gate simulation | Is the routed circuit still the same circuit? | `equivalence.txt`, `simulate-gates.txt` |
| Power | How much, and for which activity? | `power-assumed.rpt`, `power-simulated.rpt` |
| DRC | Does the geometry obey the rules? | `drc.lyrdb` |
| LVS | Do the drawn transistors form this netlist? | `lvs.json`, `ports.json` |

`results.json` gathers the numbers. `critical-path.png` shows the longest path on the layout. Open `accumulator.gds` in KLayout to explore the layout itself.

Three checks receive a damaged input on purpose: a netlist with one altered gate, a layout with a strip of metal 1 nm wide and a layout with its supplies joined. All three must be rejected.

## Experiments

1. **Ask for a faster clock.** Add `--period 0.90` and a new `--output-dir`. Which checks fail? Which still pass, and why? Compare your answer with `reference/periods.json`, which holds seven periods.
2. **Find the price of speed.** Compare cell area, power and the number of `CLKBUF_X1` cells in `final-cells.csv` at 1.00 and 0.80 ns.
3. **Skip the hold repair.** In your own copy of `flow.tcl`, remove the `repair_timing -hold` line. Predict the failing check before running.
4. **Read the longest path.** Use `final-setup.rpt` to add up the time spent in cells and in wires. Which SystemVerilog operator does it belong to?

Submit the prediction, the changed line, the two results and one paragraph on what the evidence does not show.

## Limits

- Nangate45 is an open teaching library. Nobody manufactures it, so a clean result is not a foundry approval.
- Timing uses one typical condition: 1.10 V, 25 °C. A real chip is checked at several.
- Input and output delays are assumptions written in [constraints.sdc](constraints.sdc).
- The power figures are estimates. The simulated activity comes from random operands and zero-delay gates, so it contains no glitches.
- The block has no pads, no scan chain and no analysis of voltage drop.

The LVS recipe is shared with [Lab 22](../22-layout-verification/README.md) and keeps its GPL-3.0 licence; see [NOTICE.md](../../NOTICE.md).

## Check the recorded results

```bash
python3 labs/26-rtl-to-layout/verify_reference.py
```

This reads the saved reports again and recomputes every result. It runs no design tool. The GDSII, layout databases and extracted wires are not stored; `reference/report.json` keeps their SHA-256 values. After running your own flow, keep a compact copy with `collect.py` and its `--reference-dir` option.

Lab 16 studies the same accumulator without repair, to see how each choice moves the results. Labs 21 and 22 apply the full flow to the larger dot-product accelerator.
