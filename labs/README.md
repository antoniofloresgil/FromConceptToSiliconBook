# Reproducible Hardware Design Labs

Run commands from the repository root. The book's [reproduction appendix](../appendices/reproducible-labs.qmd) explains containers, native tools and external repositories.

Original code uses MIT; educational prose and original figures use CC BY-SA 4.0. See the [licensing scope](../LICENSE.md) and [third-party notices](../NOTICE.md), both included with the practice download. The [final project review](../summary.qmd) provides release-evidence and defence guidance.

**No physical FPGA is required to complete the online course.** The [route without a board](NO-FPGA.md) maps all eighteen labs to executable activities and deliverables, including replacements for programming, LEDs/UART, DDR and measurements. Physical-board activities remain available. Implementation tools/databases are separate dependencies even when no board is connected; instructor-provided report analysis covers unavailable physical-flow resources under the same coursework rubric.

The [HSD coursework guide](../appendices/hsd-coursework.qmd) defines the 12-week, 6 ECTS course's P0–P5 activities, autonomous workload, deliverables and rubrics. Students reuse these references while developing a Wally-controlled AXI/DMA dot-product accelerator. The executable reference in `10-dotproduct/` supplies the AXI/DMA IP, bounded formal checks and a real Wally firmware platform. The guide distinguishes that reference from assessed student work.

```sh
docker build -f labs/Dockerfile -t from-concept-labs:2026.10 .
docker run --rm --network none --user "$(id -u):$(id -g)" --env HOME=/tmp --mount "type=bind,source=$PWD,target=/work" from-concept-labs:2026.10
```

This **checked recipe** starts in the repository/extracted-package root on Linux or WSL. UID/GID options keep newly generated bind-mount files owned by the invoking host user; `HOME=/tmp` supplies a writable container home. CI uses the same ownership policy.

For native Windows PowerShell with Docker Desktop and a Windows checkout:

```powershell
docker build -f labs/Dockerfile -t from-concept-labs:2026.10 .
docker run --rm --network none --env HOME=/tmp `
  --mount "type=bind,source=${PWD},target=/work" from-concept-labs:2026.10
```

Windows mounts use Windows access controls; do not paste POSIX `id` expressions into PowerShell. For a WSL/Linux checkout, use the Linux recipe in that shell. The default command runs all nine automatic labs. Building needs network; reference execution is offline. Existing root-owned Linux output needs a scoped repair first, as explained in the [appendix](../appendices/reproducible-labs.qmd).

## Recipe status and shared contracts

**Checked recipe** means the stated command/runtime and boundary were exercised in the recorded environment. **Adaptation template** needs external paths, versions, technology or hardware inputs. **Exercise** needs student implementation or new evidence. A checked parser/netlist step does not qualify a whole physical flow.

[Recipe contracts](recipe-contracts.json) identify image, ports, runner minimum and output namespaces. Use `python labs/tools/check_recipes.py` for static Docker/path/version/interface coherence, then `python labs/run.py check` for listing consistency. Neither executes hardware simulation or checks live upstream compatibility. `labs/recipe-audit-results.json` records the controlled Linux-volume ownership reproduction, matched UID/GID run and subsequent write check.

| ID | Material | Verification boundary | Guide |
|---|---|---|---|
| `foundations` | Eleven complete RTL modules | Integer vectors, decode, registers, basic control/reset and iterative product | [01](01-foundations/README.md) |
| `memory` | Synchronous RAM and Python cache | Read-first, masks, stalls, dirty eviction/clean/refill | [02](02-memory/README.md) |
| `transport` | FIFO and queued memory | Ordering, conservation, response pressure and persistent writes | [03](03-transport/README.md) |
| `mmio` | AXI-Lite endpoint, GPIO/APB, FIFO, PWM, C drivers | Channel independence, events, masks and driver compilation | [04](04-mmio/README.md) |
| `verilator`, `cocotb` | Existing accumulator examples | C++/Python unit scoreboards | [05](05-verification/README.md) |
| `isa` | Assembly and linker script | ELF/signature check in a program-specific oracle | [06](06-isa/README.md) |
| `synthesis` | Implementation accumulator and all teaching RTL | Behavioral test, elaboration, no latches and generic synthesis | [07](07-implementation/README.md) |
| `fpga`, `asic` | Board/PDK-dependent flows | Guided integration, separate tools and acceptance criteria | [07](07-implementation/README.md) |
| `wally`, `accelerator` | Full-SoC observations and design exercise | Adaptation template / student exercise | [08](08-integration/README.md) |
| `dotproduct` | Complete signed AXI/DMA IP | Every legal length, protocol/error/security tests, reuse, synthesis and bounded formal checks | [10](10-dotproduct/README.md) |
| `dotproduct-wally` | Real pinned Wally core and RV32 firmware | External clone required; polling, DMA, interrupt and cycle measurements | [10](10-dotproduct/README.md) |
| `mmu` | Complete RV32/Sv32 assembly test | Separate Spike run and guided Wally translation/fault trace | [09](09-privileged-mmu/README.md) |
| `dse` | Real Wally divider sweep; illustrative analysis | Checked explicit script with external clone; outside `run all` | [11](11-dse/README.md) |
| `boot` | QEMU/OpenSBI supervisor ELF and Linux PID 1 source | Explicit optional boot container; Wally porting is guided, outside `run all` | [12](12-boot/README.md) |
| `vector` | RVV dot product and masked stores | Checked explicit QEMU script, one ELF at VLEN 128/256/512; no timing claim, outside `run all` | [13](13-vector/README.md) |
| `security` | PMP, real DMA, debug guard, cache-channel model and formal property | Explicit two-environment practice; scope/assumptions recorded, outside `run all` | [14](14-security/README.md) |
| `formal` | Two-entry ring and shift FIFOs | Explicit Yosys BMC/induction/equivalence, traffic/vacuity witnesses, defect and repair/regression; outside `run all` | [15](15-formal/README.md) |
| `physical-study` | Accumulator on Nangate45 | Eleven real direct OpenROAD cases, extracted timing, seven GUI captures and preserved placement failures; separate image, outside `run all` | [16](16-openroad-study/README.md) |
| `complete-case` | Same maximum-256 dot-product IP | Common manifest joins tests/formal/Wally with ECP5/Nexys Video PnR and Nangate45 GDSII, metrics and physical visuals; explicit, outside `run all` | [17](17-complete-case/README.md) |
| `linux-accelerator` | Real Linux driver and the dot-product contract | QEMU model, DT, reserved DMA pool, IRQ/poll and userspace; advanced real Wally RV64 RTL Linux route | [18](18-linux-accelerator/README.md) |
| `hardware-generators` | Chisel and direct SystemVerilog accumulators | Explicit generation through FIRRTL/CIRCT, three widths, independent model and rejected priority defect; separate image, outside `run all` | [19](19-hardware-generators/README.md) |
| `multicore` | Two Linux CPUs and the existing DMA accelerator | Pinned-CPU ownership, 96 checked jobs and explicit cache/ordering/dependency models; optional advanced image, outside `run all` | [20](20-multicore/README.md) |
| `physical-closure` | Original dot-product baseline and separately identified repair candidates | Fresh FPGA/ASIC routes, 75/100 MHz comparison, arithmetic register, extracted ASIC electrical/hold repair and netlist equivalence; outside `run all` | [21](21-physical-closure/README.md) |
| `layout-verification` | Actual GDS and transistor reference | FreePDK45 DRC/LVS, diagnosed PG/body failure, physical finish, fresh timing and geometry negative controls; reference technology, outside `run all` | [22](22-layout-verification/README.md) |
| `reusable-ip` | Autonomous packaged dot-product release | Generated register views, AXI/Wally integration with identical RTL, configuration matrix and integrity/negative evidence; outside `run all` | [23](23-reusable-ip/README.md) |
| `async-fifo` | Independent write/read clocks and a Gray-pointer FIFO | 48 simulated schedules/seeds, reset epochs, six synthesized pointer-chain reviews and four rejected defects; outside `run all` | [24](24-async-fifo/README.md) |
| `hardware-ci` | Integrated accelerator regression gate | Six stages, interface/default contract, bounded proof/witness, generic-cell budget and four rejected RTL mutations; outside `run all` | [25](25-hardware-ci/README.md) |
| `rtl-to-layout` | Accumulator, complete small ASIC flow | Area, longest path, repaired hold, power from recorded activity, RTL/gates equivalence, DRC, LVS and three rejected defects on Nangate45; separate image, outside `run all` | [26](26-rtl-to-layout/README.md) |
| `librelane` | Accumulator through LibreLane Classic | Four SKY130 runs: exit codes, nine timing conditions, slow edges, a repair, DRC, LVS and an added RTL/gates proof; separate image and process files, outside `run all` | [27](27-librelane/README.md) |

## Commands

The book's [learning-path guide](../learning-paths.qmd) distinguishes Preparation,
Core, Core option and Advanced activities and their compute classes. Core labels
map to the existing P0–P5 course milestones; the three general technical routes
remain available to independent readers. Use the downloadable activity catalogue
linked there to choose a local test, platform build, physical-report review or
physical rerun deliberately. The ordinary `run all` scope is unchanged.

```sh
python labs/run.py list
python labs/run.py doctor
python labs/run.py check
python labs/run.py run all --seed 2026
python labs/run.py run transport --seed 2027
python labs/run.py pack
```

`run all` includes only automatic labs. Missing tools, assertions, compiler errors and timeouts fail the run with a nonzero exit code. Guided labs are listed explicitly; requesting them through `run` reports their guide instead of pretending that a board/PDK test passed.

`labs/build/report.json` records actual per-lab seeds, tool versions, source hashes, commands, logs, result and artifact hashes. The existing C++/cocotb examples retain their fixed seed 2026; `--seed` controls the new randomized tests. Compile and simulation logs are in `labs/build/<id>/`. Report paths refer to the environment in which the run occurred.

Preserve the unit report: the Wally recipe sets `LAB_BUILD_DIR=/work/labs/build/wally-platform`, producing `labs/build/wally-platform/report.json`. The collector consumes both reports. DSE writes separate results; CI additionally places its builds under `dse-platform/`.

`labs/validated-environment.json` records the tested baseline. Inside the teaching image, `python labs/tools/check_environment.py` compares the installed tool versions with it and fails on any difference or missing tool; CI runs it before the labs. It checks versions only, so it is not a lab run. Run `python labs/tools/verify_harness.py` to confirm that a deliberately broken FIFO fails the tests; its expected failure evidence stays under `labs/build/fault-injection/`, preserving the reference report.

## Sources and student work

Reference RTL/models in the original unit labs are complete listings exported from the chapters. The dot-product project supplies native complete source files and a separate manifest. `labs/tools/catalog.py` records each origin. `check` detects drift; `sync` is an authoring operation that regenerates exported files after reviewing a chapter change. It overwrites those reference files, so keep student variants in `labs/work/` or a separate Git branch.

The archive produced by `pack` includes labs, standalone examples, a package quick-start README, licenses and checksum/provenance manifests. Chapter text, appendices, textbook figures, bibliography and publishing tools are excluded. Links to omitted book documents point to the published HTML book in the extracted guides. Obtain the complete book PDF separately from the HTML sidebar.

In the full repository, `check` verifies reference code against chapter listings. In an extracted ZIP, it verifies `SHA256SUMS.json` and the 29 listing origins in `LAB-PROVENANCE.json`, which record chapter/file hashes, selectors, repository revision and preview status. Chapter/code equality is checked before the archive is produced, not reconstructed from a checksum. `sync` and `pack` require the full repository. Changing packaged reference files fails integrity checks; student variants remain under `labs/work/`.

For a student variant, copy one lab's complete `rtl/` directory to `labs/work/<name>/rtl/`, edit it and run, for example, `python labs/run.py run transport --rtl-dir labs/work/transport/rtl`. The runner retains the reference tests and records the variant's hashes. The existing reference sources remain synchronized with the chapters.

## Deliverables

For each practice, submit a configuration/seed, relevant disassembly or waveforms, the result report, a minimized failing case if applicable, and an explanation of the checked requirement. For implementation work also submit timing/resource evidence and constraints. A successful syntax check, simulation, synthesis, physical route and board run are different milestones.

## Verification planning and evidence

The [verification methodology](../chapters/03-simulation-verification/verification-methodology.qmd) connects requirements to checkers at every design level. [labs/verification](verification/README.md) supplies the project plan, a template, and a collector that validates source/artifact freshness and checker completion while retaining unexecuted obligations. Run its focused gate tests with `python labs/verification/test_evidence.py`; CI also runs them and collects the scoped project dossier.

## Architectural exploration

[Lab 11](11-dse/README.md) executes a controlled divider sweep on real pinned Wally RTL and provides a separate labelled illustrative performance/Pareto exercise. It is the guided `dse` entry; its script is explicit and is not added to the nine automatic entries. The complete method, measured reference results and gem5/XS-GEM5 research extensions are in the [architecture-exploration chapter](../chapters/07-advanced-topics/architecture-exploration.qmd).
