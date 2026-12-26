# Editorial review and improvement plan

Working plan for bringing the book to a publishable edition. It covers pacing,
the narrative thread, content, overflow and the obstacles to publication. On
26 December 2026 the author decided to keep the book open and not to sell it;
earlier remarks about a commercial release are superseded. Tick items as they land. Delete this file, or move it to
`docs/audits/`, when the plan is finished.

- **Baseline:** commit `be9f5a9`, 24 December 2026; PDF of 664 pages.
- **Fixed constraint:** the visual design stays as it is. Overflow fixes change
  spacing, wrapping and scrolling, never fonts, colours, page size or layout.
- **Basis of the reading:** every chapter in Parts I to VI, most of Part VII and
  Appendices E and F were skimmed (the opening of each paragraph plus chapter
  endings), and word counts and phrase counts were measured over the full text.
  This was not a line edit or a technical review. The ends of a few long
  chapters, LibreLane, physical validation and the coursework appendix were
  covered least. Read a chapter in full before cutting it.

## 1. Verdict

The material is strong enough to sell. Few books take one component from a
specification to a layout that passes LVS, with the failures kept in. The
manuscript does not yet show this to a reader who starts on page 1.

Three problems matter most:

1. **The thread breaks.** The introduction says a dot-product accelerator
   connects the book. It is absent from all six chapters of Parts I and II, and
   from 22 of the 33 chapters in all. Its story is told in Appendices E and F,
   from page 616.
2. **The best story is at the back.** A design misses its clock, a slower clock
   fails to fix hold, a repair closes timing, and then LVS finds 1,408
   unconnected power pins in a layout with zero DRC markers. That is the climax
   of the book, and it sits in the last appendix.
3. **Every chapter has the same shape and the same caution.** 28 chapters open
   with a section called "Concepts", 22 follow with "Implementation" and 31 have
   "Hands-on Experiments". The table of contents therefore says little, and
   nearly every chapter ends by asking for records to be kept.

**Promise to the reader (proposed).** *Follow one small accelerator from a
sentence of specification to a checked layout, and learn to tell at each step
what you have actually shown.*

### Preserve

- Exact claims tied to a source, configuration and tool. This is the book's
  signature; the plan reduces repetition of it, not its rigour.
- The "break the design on purpose" sections, "Three surprises" in the Yosys
  chapter, and the OpenROAD study.
- The openings of the SystemVerilog, clocking and formal chapters, which start
  from a problem.
- The route without a board, activity labels, and separation between the general
  book and its twelve-week adoption.

## 2. The measurements

| Measure | Value | Reading |
| --- | ---: | --- |
| Prose words | 156,730 | About 10% can go without losing content |
| Figures / tables | 53 / 289 | Tables carry work that figures should do |
| Chapters with no figure | 11 of 33 | Includes ISA, SystemVerilog and pipelines |
| Closing review block | 33 chapters, 6,623 words | Same sections each time |
| "says nothing about" | 26 | Refrain |
| "does not establish / prove / qualify" | 14 / 8 / 7 | Refrain |
| "Use @fig… with its numbered reading notes" | 14 | Filler |
| "Recipe status" blocks | 10 | Belongs in one place |
| Negations and hedges per 1,000 words | 10 average, 14 peak | Peak in the MMU, architecture-exploration, security and multicore chapters |

Longest chapters by words: security 6,364; boot 6,228; other architectures 5,764;
multicore 5,701; clocking 5,077. RTL-to-GDSII has only 1,584.

## 3. Phase 0: ready to apply

**Applied.** The items below record what was changed and how it was checked.

### Versions

- [x] **V1.** Visible Wally, nextpnr-Xilinx and container identities use short
  forms, such as `3b30ba6`. Full values appear once, in the "Full source and image
  identities" table of the reproduction appendix. Link targets keep the full hash.
  The pin checker covers both forms.
- [x] **V2.** Record the short-form rule in `docs/versioning.md`.

### Overflow

| Output | Before | Now |
| --- | --- | --- |
| PDF, overfull lines | 267 | 4, all under 1 pt |
| PDF, page count | 664 | 665 (680 with Lab 26 and the episodes) |
| HTML at 390 px, pages that scroll sideways | 41 of 48 | 0 |
| HTML at 1280 px, pages that scroll sideways | 1 (references) | 0 |

- [x] **O1. Contents page.** Fixed number columns in `styles/templates/book.tex.in`.
- [x] **O2. Paths and identifiers in PDF text.** `tools/book/inline-code.lua` breaks
  after separators.
- [x] **O3. Phone layout.** `tools/book/table-scroll.lua` wraps each HTML table in a
  scrolling box, which keeps the native table and its screen-reader semantics. Long
  links wrap and wide equations scroll in place.
- [x] **O4. Phone remainder.** Unmarked signal names in the memories chapter are now
  code, and inline code may wrap in lists and tables.
- [x] **O5. Nine-column table.** Split into conditions and results.
- [x] **O6.** `READ_ONLY_CACHE` is marked as code.

### Text lost or broken

- [x] **O7.** The ohm symbol prints.
- [x] **O8.** XiangShan appears in its romanized form only.
- [x] **O9.** The nine dead links now reach "Working without a physical board" in the
  reproduction appendix. Two more were found and fixed: a Lab 23 heading link and a
  link to a folder.
- [x] **O10.** The three ASCII diagrams are now figures in the book's style, from
  `tools/figures/boundary_diagrams.py`. Long commands are split. Recorded tool
  output and one JSON excerpt still wrap, because their text must stay verbatim.

## 4. Phase 1: obstacles to publication

Start these first in calendar time. Several depend on other people.

- [x] **P1. Figure 7.13 of Harris et al.** Replaced by an original figure drawn from
  the Wally RTL at `3b30ba6` by `tools/figures/wally_datapath.py`. The reproduction and
  its three crops are gone from the current tree, along with their notices. They
  remain in the Git history and in releases already published; decide whether that
  needs action when taking legal advice under P2.
- [x] **P2. Licence and business model.** **Decided (26 December 2026):** the
  book keeps its current licences, CC BY-SA 4.0 for text and figures and MIT for
  code, and is not planned for sale. The GPL files in the labs are declared as
  exceptions in `NOTICE.md`. The former Figure 7.13 remains in the Git history;
  whether to act on that is still the author's choice.
- [x] **P3. Dependence on one textbook.** Chapters cite Harris et al. 55 times.
  `spike-sail.qmd` (19, 35, 55, 68, 169, 197), `wally-style.qmd:3` and
  `hsd-coursework.qmd` (13, 17, 35) refer to a "supplied edition", "the PDF" or
  "supplied course information" that a buyer does not have. Rewrite from primary
  sources: the RISC-V specifications, tool documentation and the Wally RTL.
- [ ] **P4. Technical review.** Commission at least three outside readers: RTL and
  verification, physical design, and someone teaching the course.
- [x] **P5. Shelf life.** State the tool versions once at the front, promise a
  maintained errata and compatibility page, and keep version numbers out of prose
  unless the result depends on them. Done: the preface points to the version tables
  and to the repository for errors. A maintained errata page is the author's commitment.
- [ ] **P6. Author's texts.** A short biography and acknowledgements. A foreword by
  a teacher or practitioner and an ISBN are optional. Back-cover copy is dropped,
  because the book is not sold.
- [x] **P7. Upstream name.** Confirm the current name of the Wally upstream
  organization and use it consistently beside the fork. It is `openhwfoundation/cvw`;
  `openhwgroup/cvw` redirects there.

## 5. Phase 2: the thread

Carry the accelerator through the book as a short recurring section,
"**The accelerator at this stage**": 120 to 250 words, near the end of the
technical text and before the experiments. Each episode poses a question,
answers it with something already in the labs, and leaves the next one open. Use
an ordinary section heading, so no new visual element is needed.

**Rule:** an episode reports only evidence that exists. Where none does, it is
labelled as a design question for the reader.

| ID | Chapter | Episode |
| --- | --- | --- |
| T1 | Introduction | One page: the specification, and a spoiler. It will miss its clock, and a "clean" layout will prove wrong. |
| T2 | ISA | The scalar loop: which instructions does it spend per element? |
| T3 | SystemVerilog | Signed multiply and accumulator width; the unsigned mutation that the tests reject. |
| T4 | Microarchitecture | Datapath and controller; where the multiply and add share a cycle. |
| T5 | Clocking | Set the 10 ns budget. Will that path fit? Leave it open. |
| T6 | Wally | Where an accelerator can attach to this SoC, and why it is a bus device here. |
| T7 | Verilator, cocotb | First run: independent sums at every length. |
| T8 | Methodology, formal | Early DONE: caught by simulation and by a formal counterexample. |
| T9 | Pipelines | What registering the product would cost and change. |
| T10 | Memories, MMU | Who owns the buffer? What does a physical-address DMA not see? |
| T11 | Buses, peripherals | AXI, registers and interrupt; the DMA window. |
| T12 | Boot | Firmware starts it on the real Wally RTL and checks the result. |
| T13 | Yosys, nextpnr | **First defeat:** 86.99 MHz on ECP5 against a 100 MHz target. The registered product reaches 98.19 MHz and still fails; the critical path has moved to address validation. |
| T14 | FPGA SoC | On Nexys Video, 85.42 MHz becomes 102.13 MHz with the same change. Same RTL, different verdict. |
| T15 | VLSI, OpenROAD | **Second defeat (in the OpenROAD chapter):** hold at −0.01845 ns, and a slower 75 MHz clock leaves it at exactly −0.01845 ns. |
| T16 | OpenROAD study | The physical repair: +5.20410 ns setup, +0.02968 ns hold, about 6.3% more cell area. |
| T17 | Physical validation | **The twist:** zero DRC markers, yet LVS fails with 1,408 unconnected power and ground pins. Then the repair and the match. |
| T18 | Accelerators, vectors, security, multicore | What this design would need next: data for its multiplier, a fair contest with vectors, a guard between programs, a queue for two harts. |
| T19 | Final review | Return to the specification: what was shown, at which boundary, and what remains open. |

- [x] Write T13 to T17.
- [x] Write T1 to T12.
- [x] Write T18 and T19.
- [x] Appendix E stays the build guide and Appendix F the full evidence record.
  They keep their present text by the author's decision; do not trim them.
- [x] Explain in one sentence, where they appear, why the OpenROAD study uses an
  accumulator, the accelerators chapter an FIR filter and the formal chapter a FIFO.

T1 to T19 are written. T18 is one section in each of the four chapters, and T19 opens
the final review with the specification checked promise by promise. T1 is the introduction's "One component, followed to the end",
with a table that links every episode. The others are sections titled "The accelerator
at this stage: …". Where the table above names two chapters, the episode is in cocotb
(T7), formal verification (T8), the MMU chapter (T10) and peripherals (T11). T5
names two suspect paths and T13 answers with both; T9 sets a break-even clock gain
that T14 uses. Keep those pairs consistent when editing either side.

## 6. Phase 3: order and pace

The order below is applied. It changes `_quarto.yml` only, and keeps file paths and every `sec-` identifier,
so published links survive. The routes, course table and "previous" or "next
chapter" wording follow it.

| Part | Before | Now |
| --- | --- | --- |
| I Foundations | ISA, SystemVerilog, microarchitecture, clocking | Same order; asynchronous FIFO moves out of clocking |
| II Cores | Wally, other architectures | Wally, pipelines and backpressure |
| III Verification | Methodology, formal, Verilator, Spike/Sail, cocotb | Verilator, cocotb, methodology, formal, Spike/Sail |
| IV SoC | Pipelines, memories, MMU, buses, peripherals, boot | Memories, MMU, buses, peripherals, boot |
| V FPGA | Yosys, nextpnr, Nexys Video | Same |
| VI ASIC | VLSI, RTL-to-GDSII, OpenROAD, study, LibreLane, validation | RTL-to-GDSII as the map, VLSI, OpenROAD, study, LibreLane, validation |
| VII Advanced | PMU, debug, security, vectors, accelerators, multicore, exploration | Accelerators, vectors, PMU, debug, security, multicore, other architectures, exploration |

- [x] **R1. Simulate before theorizing.** Verilator and cocotb now open Part III.
- [x] **R2. Postpone the core survey.** It is now in Part VII. The Wally chapter has a
  short "Where Wally Sits Among Open Cores", and Part II is "The Wally Core and Its
  Pipelines".
- [x] **R3. Move the asynchronous FIFO** to the buffering chapter, with its
  identifiers. Clocking keeps the synchronizer and points forward.
- [x] **R4a. Open Part VI with the map.**
- [x] **R4b.** Extend the map from 1,584 words by absorbing the flow overview that
  OpenROAD and LibreLane repeat (with C7). The map keeps the only copy of the flow
  figure, and Lab 26 gives it a complete worked example.
- [x] **R5. Trim the long chapters.** Read each in full first. Targets: security
  5,000 words, boot 5,000, other architectures 4,500, multicore 4,800, clocking
  4,000 after R3. All were read and their repetition removed; only clocking meets its
  target. In the metric of the progress note below, security keeps about 6,650 words,
  other architectures 5,830 and multicore 6,350. Going further would mean dropping
  topics. **Decided:** no chapter is withdrawn, so the present lengths stand.
- [x] **R6. Finish the Nexys Video chapter.** It ends on unresolved DDR3. Close on
  the result that was obtained and make DDR3 a clearly labelled next step.
- [x] **R7. Give each part a half-page opening**: the question it answers and what
  the accelerator will gain. Seven short texts, in `parts/`.

## 7. Phase 4: chapter craft

Apply while editing each chapter, not as separate passes.

**Progress.** All seven parts are trimmed for R5, C4, C5, C7 and C8. Counts are
prose words, without code, tables or link targets: Part I from 15,905 to about 14,000
(12%), with clocking below its 4,000-word target; Part II from 12,285 to about 11,450
(7%); Part III from 16,228 to about 14,750 (9%); Part IV, whose pipelines chapter counts in
Part II, from 29,193 to about 27,650 (5%). The boot chapter falls from 6,952 to about
6,480 and stays above its 5,000-word target: what remains is not repeated, so the
length is accepted. The Wally Linux port stays in the chapter by the author's decision;
do not move it to an appendix. Part V falls from 8,777 to about 8,000 (9%),
Part VI from 23,861 to about 22,150 (7%) and Part VII from 39,615 to about 37,900 (4%).
The review block keeps key ideas,
common mistakes, try it yourself and the Wally connection. No activity or table
was removed, and the only figure removed is the repeated RTL-to-GDSII flow in the
OpenROAD and LibreLane chapters; one code excerpt that repeated the clock-enable example was. C1, C2, C3,
C6 and C7 are applied. The recipe label stays beside each recipe as one line, because it says
what was run. C5 is close: 2 "says nothing about" and 14 "does not establish/prove/qualify"
remain, several of them in table headings.
The review blocks now total about 4,600 words, near the C4 target.

- [x] **C1. Open with a problem.** Rewrite the first page of Verilator, cocotb,
  Spike/Sail, Yosys, nextpnr, OpenROAD, LibreLane, PMU and debug, which begin with
  a definition. Start with a failure, a number or a decision.
- [x] **C2. Replace generic headings.** "Concepts" and "Implementation" become
  headings that say something, for example "Why a passing test can still be
  wrong". Keep identifiers. "Hands-on Experiments" may stay as a landmark.
- [x] **C3. End with a bridge.** Close the technical text with two sentences: what
  is now settled, and the question the next chapter takes up. Move record-keeping
  instructions into the experiments.
- [x] **C4. Shorten the review block.** Keep three sections everywhere (key ideas,
  common mistakes, try it yourself). Keep the others only where they add something.
  Target: from 6,623 words to about 4,000. Update any generator or test that
  expects seven.
- [x] **C5. State limits once.** Say what a result covers where it is reported, in
  positive form: "This checks every supported length in simulation." Do not repeat it in
  the summary, caption and next chapter. Never remove the only statement of a
  limit. Targets: "says nothing about" from 26 to at most 6; "does not
  establish/prove/qualify" from 29 to at most 10. Done: 34 sentences were
  rewritten as what a result covers or what comes next. "Says nothing about" remains three
  times and the other pattern twelve, mostly table headings and plain facts. The limits stay in the tables that list them.
- [x] **C6. Remove filler.** Cut "Use @fig… with its numbered reading notes" (14)
  and say what to look for. Collect the ten "Recipe status" blocks in the
  laboratory index, leaving a one-line label.
- [x] **C7. Cut duplicates.** The RTL-to-GDSII figure and its paragraph appear in
  three chapters; keep one. Executable project and reproduction appendix share 73
  twelve-word passages; keep commands in one. Do the same for the case study and
  the OpenROAD study.
- [x] **C8. Fold in the "Verification…" sections** added to nearly every chapter.
  Keep those with a specific check; cut those that restate the methodology chapter.

## 8. Phase 5: content gaps

- [x] **G1. Figures**, in the existing diagram style, by priority:
  1. Accelerator datapath, reused and annotated in T4, T9 and T13: done
     (`accelerator-datapath`, `accelerator-datapath-registered`).
  2. A stall and a bubble moving through a pipeline: done
     (`core-v-wally-load-use-stall`).
  3. Address translation: done (`mmu-sv32-two-level-walk`, `mmu-pte-bits`).
  4. ISA register use and memory layout: done (`isa-register-map`,
     `isa-load-store-bytes`).
  5. SystemVerilog: blocking against nonblocking assignment on a time axis:
     done (`systemverilog-blocking-nonblocking`).
  6. Setup and hold: done (`clocking-setup-hold-timing`).
  7. Debug connection: done in O10.
  8. PMU event path and Yosys stages: done (`pmu-counter-path`,
     `yosys-pass-pipeline`).
- [x] **G2. Sail example.** It has not been run with the current command line. Run
  it and keep the evidence, or label it as reading only. Labelled: the current command is
  for reading, and the older one is the checked recipe.
- [x] **G3. PMU chapter.** It is a design proposal. Say so in the opening, or
  implement a small counter and measure it. Done: the opening says it is a proposal
  that has not been implemented.
- [x] **G4. LibreLane.** Its listings are templates. Run the accumulator through it
  and compare with OpenROAD, or reduce the chapter to a comparison of flows. Done as
  Lab 27: four runs on SKY130 with LibreLane 3.0.20. A direct comparison with the OpenROAD
  results is not made, because those use another library.
- [x] **G7. A complete small ASIC flow.** Added at the author's request: the section "From 28 lines to a checked layout"
  and Lab 26 take the accumulator from 28 lines of SystemVerilog to a layout that
  passes DRC and LVS, with area, longest path, hold repair and power.
- [x] **G5. gem5.** It is orientation only. Reduce to a pointer or add an experiment.
  Reduced: the unexecuted script is gone.
- [x] **G6. Answers.** Appendix G answers 14 of the 232 labelled activities, at least
  one per part. Each value was simulated, calculated or taken from a recorded lab
  report. Only Preparation and Advanced exercises are answered.
- [ ] **G6b. Instructor set.** Answers to Core and Core option exercises can be assessed
  material, so they must not go into this public repository. Author decision.

## 9. Sequence and acceptance

| Step | Items | Size | Depends on |
| --- | --- | --- | --- |
| 1 | O1–O10, P1, R1–R4a | Done | Nothing |
| 2 | P2 and P7 done; P4 open | Letters to reviewers | Author |
| 3 | T1–T19 | Done | Step 1 |
| 4 | R4b, R7 | About 1,500 words | Step 1 |
| 5 | C1–C8, R5, R6 and P3 per chapter | The main edit; one part per pull request | Step 4 |
| 6 | G1–G6 | Eight figures and two or more lab runs | Step 5 for placement |
| 7 | P4 review results, P5, P6, final proof | Whole book | Steps 5 and 6 |

A step is finished when:

- `python3 tools/environments/sync.py check`, `python3 tools/design/identity.py
  --check`, `python3 tools/book/learning_paths.py --check`, the reference checks
  and `python3 labs/run.py check` pass;
- HTML and PDF render, with no undefined link and no missing character;
- no line in the PDF overflows by 3 pt or more, and no page scrolls sideways at 390 or
  1280 px;
- changed numbers still match their evidence file, and any result whose input
  changed has been rerun;
- a reader who has not seen the chapter can say what question it answered and
  what comes next.

## Bibliography review (25 December 2026)

- [x] Every address requested; eleven had moved or disappeared, including the
  branch of the Wally fork that three clone commands also named.
- [x] Wally sources cited at `3b30ba6`, the revision that the text describes,
  and specifications and tools at a fixed version where one exists.
- [x] Eight duplicate entries merged and one unused entry removed.
- [x] Capitals of names such as RISC-V restored in the printed list; access
  dates now shown for pages without a publication date.
- [x] Claims checked against their sources, with three sentences corrected
  (OpenROAD installation, two of them, and the first SKY130 shuttle) and one
  citation moved to the chapter of the standard that supports it.
- [x] Primary sources added: IEEE 1800 and 1149.1, AMBA APB and AHB, Hill,
  gem5, OpenROAD, Yosys with nextpnr, Sail and Spike.
- [x] The FPGA chapter describes DDR3 at `3b30ba6` as unresolved, while later
  revisions of the fork document Linux booting from it. **Decided:** the
  chapter stays at `3b30ba6`, a note points to the later result, and the
  section closes with the two tool-flow faults that the fork's report found.

## 10. Decisions for the author

| # | Decision | Recommendation |
| --- | --- | --- |
| D1 | Figure 7.13: permission or redraw | **Decided:** redrawn |
| D2 | Open licence with paid print, or a conventional contract | **Decided:** current open licences kept; not sold |
| D3 | New chapter order | **Decided:** accepted and applied |
| D4 | Name of the episodes | "The accelerator at this stage" |
| D5 | LibreLane and PMU: run or reduce | Run LibreLane; relabel the PMU chapter |
| D6 | Length target | About 140,000 words, including the new text |
