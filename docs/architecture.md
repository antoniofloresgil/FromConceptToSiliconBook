# Maintained architectural decisions

## Book and teaching adoption

The English-language book is a general open-SoC reference. Foundations, Complete
SoC and ASIC Design are technical entry routes. Core/Advanced activity roles and
P0–P5 milestones describe the optional twelve-week teaching adoption, whose
institutional outcomes and assessment details live in Appendix D. Keep these
identities separate without maintaining different versions of the technical RTL.

SystemVerilog remains the primary implementation language, with CORE-V Wally as
the main processor/SoC case. Chisel/FIRRTL/CIRCT is a supplemental generator
comparison, not a replacement for the main RTL flow or a claim of automatic
equivalence. Formal verification has its own chapter in Part III; required
course work uses small IP properties and explicit reachability obligations.
Whole-processor formal verification is an advanced extension.

The chapter order builds each idea on something the reader has already used.
Instruction pipelines and transport pipelines form Part II. Part III runs a first
simulation before it treats methodology, formal proof and reference models.
Part VI opens with the RTL-to-GDSII map and one complete small flow (Lab 26), so
that every later stage has a finished example to refer to. The survey of other cores sits in Part
VII, before architectural exploration, because it depends on caches, buses and
implementation cost. The order lives in `_quarto.yml`; file paths and section
identifiers do not follow it, so published links stay valid.

Each part opens with a short page in `parts/`: the question the part answers and
what the accelerator gains in it. Keep that page in step with the episodes and with
the thread table in `intro.qmd`. Chapters open with a problem before any definition,
and their technical text ends by leading into the next chapter; revise both when
the chapter order changes.

Multicore integration is advanced material in Part VII, after the accelerator
and security chapters and before architectural exploration. RVV, deeper PMU/security studies, larger Linux/RTL
campaigns and extended physical closure are selections for the Advanced Reference
Path. Basic formal verification and security evaluation remain part of the Core
adoption. New extensions must not silently increase its compulsory workload.
The approved course identity and the proposed workload/rubric implementation are
distinguished in [Appendix D](../appendices/hsd-coursework.qmd); do not restate
the proposal as an independently approved institutional policy.

Worked answers live in Appendix G and cover Preparation and Advanced activities only.
Core and Core option activities can be assessed, so their solutions stay out of this
public repository. When an exercise or a lab result changes, update its answer too.

Hardware access and provisioning requirements are maintained in
[accessibility.md](accessibility.md). The general routes and Core/Advanced views
share one complete body of technical content.

## Accelerator and platform boundaries

The AXI/DMA dot-product accelerator is the cross-book component. The complete
case study follows a common RTL/firmware/configuration manifest across reference
models, independent tests, formal checks, Wally integration and physical flows.
Lock source identities within a comparison; a changed microarchitecture needs
its own candidate identity, regression and implementation results. Keep failed
baselines and later repairs as separate evidence rather than overwriting history.

The accelerator is also the narrative thread. The introduction states the
specification and links the episodes, which are chapter sections titled "The
accelerator at this stage: …" with `sec-accelerator-*` identifiers, placed after the
technical text. An episode reports only results recorded in the labs and labels
anything else as an estimate or a question. When a recorded result changes, update
every episode that quotes it, including those that only set up the question.

The Linux extension has two distinct validation environments: a QEMU device model
for the software-facing path, and advanced Wally RTL integration. Neither stands
in for the other. MMIO, Device Tree, driver, DMA buffers, interrupt handling and
the user application must agree within the selected platform. Emulator timings
do not establish RTL or hardware performance. See
[Lab 18](../labs/18-linux-accelerator/README.md).

The Lab 18 Linux/Wally accelerator uses the dedicated MMIO page at `0x10080000`;
preserve GPIO at `0x10060000`. Check overlap against the selected Wally
configuration, including the complete reserved page, and keep RTL decode,
firmware/driver, Device Tree and map tests synchronized. This is a platform
mapping, not an absolute-address requirement for the reusable IP or every older
fixture. The recorded map is
[`wally-address-map.json`](../labs/18-linux-accelerator/reference/wally-address-map.json).

The Nexys Video implementation target is Artix-7 `xc7a200tsbg484-1`.
The complete-case serial boundary fixture and the full Wally/LiteDRAM FPGA
platform are different designs. ECP5 remains a separately identified target;
do not normalize their resource counts as if they had identical boundaries.
The case study simulates the SoC and physically implements the accelerator
boundary specified by each target profile. Board operation requires its own
evidence. Use the [common manifest](../labs/17-complete-case/manifest.json) and
[Nexys profile](../labs/17-complete-case/nexys-profile.json) for exact inputs.

## Reusable IP and clock-domain contracts

The reusable release separates accelerator RTL from platform adapters, Wally
collateral and physical deliverables. Generate register views from one schema;
declare supported parameters, interface/ABI versions and dependencies. Qualify
the same immutable RTL in the AXI harness and real-Wally integration. Keep build
results outside the release tree; a changed IP is a new release. The authoritative
packaging and qualification contract is [Lab 23](../labs/23-reusable-ip/README.md).

The asynchronous FIFO transfers ownership through registered Gray pointers and
receiving synchronizer stages. Its implemented contract uses a common reset
epoch and a fall-through read memory model. Independent side-only resets or a
synchronous BRAM substitution are not drop-in supported configurations. Legal
parameters and tested configurations are specified in
[Lab 24](../labs/24-async-fifo/README.md). Simulation and synthesized structure
reviews do not establish physical CDC/RDC signoff.

## Reference edition

The HTML edition is the reference edition and stays live; it follows `main` and
shows its revision and build date on every page. The PDF is a dated companion
that readers download for printing and offline use, and it is the form a course
fixes by tagging a commit. Table and figure design is therefore done for the
screen first; PDF legibility is checked against a checklist and does not dictate
how text is written. Do not maintain a separate frozen HTML copy per course. See
[versioning.md](versioning.md).

## Tool and image pins

`tools/environments/environments.json` owns the pins that Dockerfiles, workflows,
lab manifests, lab code and recipe contracts repeat: the edition tag, base-image
digests, and the versions and hashes of downloaded archives.
`tools/environments/sync.py` rewrites the editable copies from it and fails on any
that differ. Three kinds of copy are kept apart. Machine pins are rewritten.
Sentences that name a pin are only checked, because the claim has to be reread
against the new baseline; bibliography entries that cite a version of upstream
documentation are listed as a reminder and never fail the check. Recorded evidence (`reference/`, audits, the validated
environment) keeps the value of the run that produced it and is never rewritten.
A pin without a rule is still maintained in the file that owns it. The manifest
states which versions the repository uses; it does not promise that newer
releases work. See [versioning.md](versioning.md) for the change procedure.

The teaching image (`labs/Dockerfile`) and the images derived from it install their
Ubuntu packages from one dated snapshot, `ubuntu_snapshot` in the manifest. It was
adopted on 2026-12-24, after a compiler update in the live archive made
`labs/tools/check_environment.py` fail. The base image has no CA certificates, so
`ca-certificates` and `openssl` come from the live archive first and are not pinned.
The check stays as the control that the installed tools equal the validated
baseline. The separate boot and FPGA images (`labs/12-boot/Dockerfile`,
`labs/17-complete-case/Dockerfile.fpga`) and those built on them still use the live
archive. If a course edition must rebuild without the snapshot service or with
per-package guarantees, hash-lock the packages as the publication environment
already does. Changing the snapshot changes the image identity, so the laboratories
are rerun and the validated record updated through that rerun.

## Editorial identity

The approved Design Flow identity uses the author's selected layered SoC
illustration, rebuilt with one camera for its four layers, a black cover, night blue, cyan and amber accents, and a pale
reading surface. `design/identity/palette.json` owns colors and the DejaVu
Serif/Sans/Sans Mono font choices; `tools/design/identity.py` generates the
editable covers and PDF/HTML styles. `tools/design/cover_artwork.py` builds the
illustration from the author's unmodified image. Preserve the recorded identity of
both files; show the author any change before adopting it. The illustration
is conceptual cover art, not a validated SoC diagram or implementation capture.

The editorial PDF uses the standard A4 (210 × 297 mm) format, superseding Letter.
`design/identity/pdf-layout.json` owns page dimensions, mirrored margins, text
size and numbered contents depth. An 11 pt body and mirrored 26/24 mm inner/outer
margins preserve a comfortable reading width for RTL and architectural artwork.
Chapter openings need not force empty verso pages. Prepare cover PDFs offline inside the isolated source snapshot,
extending the canvas without distorting or cropping the artwork.

The PDF order is exterior cover, half-title, interior title, credits/license,
Preface, reduced Contents, Introduction and the existing chapter sequence, ending
with the back cover. Preliminaries use Roman page labels; Arabic numbering starts
at Introduction. The contents and collapsed PDF outline retain chapters and main
sections under the parts; all deeper headings and their link destinations remain
in the body. The HTML retains its detailed navigation and uses the same cover and
palette. The PDF-only structure filter relocates the contents without moving or
duplicating the Preface/Introduction source chapters.
Production bleed, spine and press qualification are outside this digital book
edition. Source ownership and preview commands live in
[the identity guide](../design/identity/README.md).

The editorial runtime has three layers: `_quarto.yml` owns metadata, structure,
references and output wiring; `styles/book.tex` owns PDF typography and furniture;
`styles/book.scss` owns the equivalent HTML identity. Their editable rules live
in `styles/templates/`; the identity generator substitutes the shared configuration.
`styles/frontmatter.tex` separately owns covers and preliminaries. Original SVGs
remain in `figures/`, and measured captures retain their lab provenance paths.
A cover change must not require chapter edits. The maintained component specimen
and authoring conventions are described in [styles/README.md](../styles/README.md).

## Consultation data and generated pages

- `tools/book/learning-paths.json` owns stable activity IDs, roles and compute
  classes. Chapter labels are generated and checked against that catalogue.
- `tools/book/reference-data.json` owns glossary definitions, selected term
  destinations, lab dependency profiles and related project requirement IDs.
  `tools/book/reference.py` generates the four consultation QMD pages and matrix
  CSV. Update the source data and regenerate; do not hand edit generated pages.
- Consultation chapters are unnumbered. Preserve technical chapter/appendix
  numbers and existing section URLs when adding reference destinations. Use
  unique extra anchors for repeated headings. PDF references resolve through
  TeX labels; never maintain fixed page numbers manually.
- DP requirement identifiers refer to `labs/verification/project-plan.json`.
  A pedagogical correspondence does not assert completed verification coverage.

## Evidence and publication boundaries

Distinguish analytical examples, model execution, RTL simulation, bounded checks,
unbounded proofs, synthesis, routing, board observations and manufacturing
qualification. Keep assumptions, negative controls, counterexamples and residual
obligations visible. An integrity verifier checks recorded evidence; it does not
rerun the underlying experiment. Document generated scripts, adaptation templates
and student exercises according to their actual completeness.

ASIC timing qualification includes extracted setup **and** hold, electrical
limits and constraint coverage under stated corners and interface budgets.
A lower requested frequency is a revised requirement, and does not by itself
repair hold or electrical failures. DRC/LVS checks apply to the actual layout,
reference netlist and selected decks; FreePDK45/Nangate45 reference results are
not foundry qualification. Lab 22's retained implementation uses KLayout-based
geometry/extraction checks. See the separate contracts in
[Lab 21](../labs/21-physical-closure/README.md) and
[Lab 22](../labs/22-layout-verification/README.md).

Lab 26 is the complete introductory flow; Lab 16 deliberately keeps the same
accumulator unrepaired. Keep the two results distinct. A power figure states the
switching activity behind it, and a recorded activity counts only when the tool
reports that it annotated the netlist.

Lab 27 takes that accumulator through LibreLane on SKY130. Its lesson is that an exit
code of zero depends on which checks the configuration turns into errors, so keep the
permissive, strict and repaired runs together. Its library, period and constraints
differ from Labs 16 and 26; do not present the results as a comparison of tools.

Report area, frequency and power with units, technology, boundary, constraints
and measurement/estimation method. Preserve `null` or an explicit unestimated
status where a characterized FPGA power model or measurement is unavailable.
LUT/generic-cell counts are not watts or technology-normalized silicon area.
Vectorless ASIC block power and virtual SoC cycle counts do not establish
whole-system energy per job.

The book builder renders a source snapshot in isolation and preserves validated
immutable releases under `_book/`. Generated source-folder HTML must not satisfy
release validation. Rendering prose does not execute hardware experiments.

The standalone practice ZIP contains executable practices and provenance, not the
book's chapter text or illustrations. Links to omitted QMD documents must target
the published HTML book. Keep that behavior covered by extracted-package tests.

Physical captures and measured reports retain their source identities. An edited
diagram or a grayscale proof is not new implementation evidence. Original
architectural artwork uses editable SVG and maintained generators where present;
special third-party attribution and license exceptions remain in `NOTICE.md`.

Continuous hardware verification uses
`Lint → Elaboration → Simulation → Formal → Synthesis → Reports` as a fast gate.
Contract violations, failed assertions, incomplete stages and unjustified metric
regressions reject a candidate; do not silently loosen warning policies or
thresholds. A source/tool change requires reviewed baselines and fresh evidence.
Full physical regression is a separate, explicitly invoked campaign tied to the
same candidate revision. Publication depends on both the hardware gate and the
broader laboratory workflow. Workflow definitions alone do not demonstrate a
hosted run or enable branch protection. The policies and boundaries live in
[Lab 25](../labs/25-hardware-ci/README.md) and the
[workflow files](../.github/workflows/).

For navigation maintenance and visual-review procedures, see
[consultation-and-print.md](consultation-and-print.md). Accessibility requirements
are maintained separately in [accessibility.md](accessibility.md).

Original schematic figures share labelled, monochrome-readable component marks
from the architectural drawing primitive. Conceptual diagrams, retained-trace
visualizations and experimental captures have distinct evidence categories.
Capture reading panels preserve original image bytes and link to full resolution;
all embedded figures require unique IDs and automatic prose references. Source
ownership and the detailed rules live in [illustrations.md](illustrations.md).

## Bibliography

`references.bib` cites the version that the text describes: a release, a tag or
the pinned Wally revision `3b30ba6`, never a moving branch when a fixed address
exists. A web page without a publication date has no `year`; it carries the date
on which it was consulted in `urldate`. Titles are written in double braces so
that names such as RISC-V keep their capitals. Each source has one entry, and
`tools/book/check_bibliography.py` rejects duplicates, uncited entries and
unprotected titles in every build. Run it with `--online` before a release to
find addresses that have moved.
