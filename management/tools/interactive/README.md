# Cross-Artifact Interactive Tools

Self-contained single-file HTML tools that read more than one OAC management artifact. Open
directly in any modern browser — no server, no build step, no external dependencies, no network
access.

| Tool | File | Purpose |
|------|------|---------|
| [OAC Insertion, Discovery and Initialization Emulator](#insertion-emulator) | `oac-insertion-discovery-initialization-emulator/OAC-Insertion-Discovery-Initialization-Emulator.html` | Animated simulation of OAC seating, PDR and metadata discovery, CID evaluation, SCD configuration, and O-state sequencing |

Single-artifact tools live with their artifact: the CID Editor and the Compliance Logic diagram in
[`../../cid/tools/interactive/`](../../cid/tools/interactive/), `validate-scd.py` in
[`../../scd/tools/`](../../scd/tools/), `validate-metadata.py` in
[`../../metadata/tools/`](../../metadata/tools/).

---

## Insertion Emulator

Full name: **OAC Insertion, Discovery and Initialization Emulator**. The tool is named for what it
does — it evaluates the CID, the SCD Definition, the composed Assignment, and the resulting SCDA
Acceptance State Sensor reading before it will model `OAC_PWR_EN`. "Insertion Emulator" is the
short form used throughout these documents.

It moved here from `cid/tools/interactive/` on 2026-12-15. Four documents cross its loaders and
exactly one of them is the CID; the old location had stopped describing it. Links to the old path
are stale.

**Configure the virtual baseboard first**, then load the three OAC files in the order a controller
meets them — the OAC Metadata file, then the CID, then the SCD Definition (SCDD) — and start the
sequence. The configuration is a prerequisite, not a convenience: the CID is evaluated against the
slot and the Assignment is composed from platform values the slot supplies, so no loader opens
until the slot exists. The metadata file then gates the two below it, because a `FileIdentifier` is
the only thing either of them can be opened with and the role list is the only place one comes
from. An animated seating visualization plays while the engine works through the full v1.0-Draft
§10.2.7.1 operation order, and the event log on the right panel records every step in real time.
The log runs **newest first**, because it is read while the sequence is still playing; the exported
`.txt` runs chronologically, because it is read afterwards. **Copy** and **Export** controls sit in
the log panel's own header — the same text either way, one to the clipboard and one to a file.

The visualization is drawn to the Base Specification mechanical geometry: the stepped board
outline, the bulkhead bracket and its status LEDs at the west edge, the two-blade power connector
on the busbar centerline, the seven-position high-speed field ordered CONN0 through CONN6 west to
east at the published pitch — CONN0 at four pair by eleven columns, CONN1 through CONN6 at four
pair by eight — and the MQD manifold filling the cutout at the east end, with its two quick
disconnects hanging from its underside. Both connector fields are data-driven: the receptacles are
the positions the committed baseboard configuration wires and the card's connectors are the
positions the loaded CID declares, each at its true pitch, so a connector with no receptacle under
it and a receptacle with no connector over it are both visible on sight. The drawing is
hand-authored inline SVG; nothing is copied out of the specification document.

The **Controller Profile Library** lives inside that configuration. It holds the connector profiles
this platform's controller firmware recognises, and it is the thing a CID's `connector_profile`
reference is resolved against. An empty library is a legitimate configuration and a useful one to
demonstrate: a profile-declared connector carries no pin map of its own, so an unresolvable
reference leaves the controller with nothing to validate and the slot stays dark.

The emulator exists to show that under v1.0-Draft there are **two** gates before the slot is
energized, not one: CID-based compatibility validation **and** SCDA acceptance. A card whose CID is
perfectly compatible will still sit unpowered if its Assignment is rejected or incomplete. The
configuration and all three files are therefore required; there is no branch that reaches
`OAC_PWR_EN` on the CID alone.

### What it discovers, and what it is handed

A CID does not arrive from nowhere. Locating it is the job of the **OAC Metadata file** — the first
file the upstream management controller reads and the only one it finds by name. The single-artifact
tools take the CID as already in hand; the Compliance Logic diagram shows the discovery step but
does not perform it.

This tool does. It asks for a metadata document as the first of its three OAC files, validates it,
and resolves the `cid`, `scdd` and `scda` roles out of it to the `FileIdentifier` values the rest of
its run quotes — the CID slot does not open until that has happened. What it does *not* do is
transfer anything: it is an offline tool and there is no OAC to query, so the
`DfOpen`/`DfRead`/`DfClose` exchanges around the documents you hand it are narration. See
[`../../metadata/`](../../metadata/) for what happens before the CID is opened.

**PDR discovery (step 0):** the panel above the status banner holds the fifteen records of the
[OAC PDR Reference](../../pdr/) — two Entity Association PDRs, then a File Descriptor PDR and its
sensors for each of the four management files. It is drawn dimmed and in full before the run,
because the repository belongs to the card rather than to the run, and rows light as the walk
reaches them. Two of its values come from live data rather than from the Reference: each
`FileIdentifier` is read out of the loaded metadata document, and each File Size Monitoring Sensor
reads the real byte count of the document in hand, falling back to the Reference's example with a
marker where none was loaded. Nothing in the walk reads a record handle to decide what a record is
— the one entry point is a `FileName` string match against a `PDRType` 30 record, and every step
after it follows an identifier the step before produced.

**CID compatibility checks (step 1):** twelve, in order — input voltage, connector type
(100A/125A), OPL-MAX power budget, OPL-EMG declaration, declared power excursion profile, connector
profile resolution, connector impedance, high-speed lane parameters, lane pin assignments, reference
clocking, required discrete signals, spec revision.

Profile resolution sits at check 6 because everything after it compares pin-level sections, and a
connector declared by profile has none until the reference is expanded. Its outcomes follow the
[Compliance Logic](../../cid/tools/interactive/oac-cid-compliance-logic/) diagram: an unrecognised
`OAC-PROF-` identifier fails, a missing `VENDOR-` profile FRU File fails, a populated connector
declaring neither a profile nor an explicit `high_speed_lanes` fails, and a connector declaring
**both** fails — Specification Section 8.2 makes them mutually exclusive, because a profile is not a
set of defaults to be partially overridden.

The excursion check compares the OAC's declared transient demand against the slot's transient
capability in **absolute watts**, not ratio against ratio, because each document's ratios are
normalized to its own `opl_max_w`. A baseboard that declares no excursion profile is assumed to
support the full Base Specification Section 10.1.4 envelope, since the specification requires it to
tolerate any conformant OAC. A malformed OAC profile is rejected rather than budgeted against — the
log says the transient budget was not evaluated rather than reporting a PASS it did not earn.

**SCD configuration (steps 2 through 6):** Definition conformance against the CID, `cid_binding`
resolution, Annex B Assignment composition, delivery over PLDM file transfer, the nine §11.3.1
validation checks, and the resulting **SCDA Acceptance State Sensor** state. A Platform Policy panel
lets the operator play the controller — set each field's value, or omit it to model a controller
that does not recognise the identifier. Rows the baseboard configuration already answers are
pre-filled and locked with a provenance marker, because `ocp.slot_id` and the slot budget are
platform facts rather than policy choices.

The composed Assignment is shown as a complete `oac_scda` document and can be exported. It is
written out before validation runs, so a rejected Assignment — the one most worth examining — is
still available. Its contents follow the configuration: a slot configured as slot 7 produces
`"ocp.slot_id": 7`. The exported file is accepted by [`validate-scd.py`](../../scd/tools/), so a run
can be cross-checked against the independent validator.

**Outcomes:** the sequence terminates at step 1 (CID failure), step 2 (non-conformant Definition),
or step 6 (sensor not reporting state 1), in each case leaving `OAC_PWR_EN` deasserted. Reaching O5
yields DEGRADED (CID warnings, constrained operation) or NORMAL (full declared capability).

See [oac-insertion-discovery-initialization-emulator/README.md](oac-insertion-discovery-initialization-emulator/README.md) for full documentation.

---

## Baseboard Configuration Format

The Insertion Emulator describes the slot with its own `oac_baseboard_config` document rather than
with a second CID. The format carries platform identity, the slot's power envelope, its connector
wiring, and the controller's capability — including the profile library and the identifier
namespaces its firmware recognises. It is authored in the tool's configuration dialog and can be
exported and reloaded.

A baseboard is not a card, and a CID is a document an OAC publishes about itself; asking a
baseboard to publish one worked arithmetically and misled conceptually. The emulator projects the
configuration into a CID-comparable capability view at the single point the compatibility engine
needs one, which is why every check, profile resolution, and `cid_binding` resolution reads the
same shape it always did.

The configuration format is a tool input. It carries no OCP standing, it is not referenced by the
OAC Base Specification, and no OAC or controller is expected to produce or consume one.

The structure, the validation rules the dialog enforces, and three worked examples with their
expected outcomes are documented in
[oac-insertion-discovery-initialization-emulator/baseboards/](oac-insertion-discovery-initialization-emulator/baseboards/).

In the CID itself, note that `high_speed_lanes` is polymorphic — a single object or an **array** of
named protocol groups. `link_role` is not part of the v0.9 schema; it was removed because link
topology has no bearing on the power decision.

---

## Version Alignment

The Insertion Emulator carries **two** independent versions and they must not be conflated:

| What | Version | Where it is stated |
|------|---------|--------------------|
| Artifact schemas it reads (Metadata, CID, SCDD, SCDA) | v0.9 | Header subtitle; the `STEP 1 — INTEROPERABILITY DETERMINATION (CID v0.9)` log banner |
| Initialization and power-enable sequencing it animates | **v1.0-Draft, unratified** | The `draft-badge` element below the header |

The draft badge is load-bearing. It is the only thing on screen distinguishing a draft ordering
from a ratified requirement once a screenshot leaves the browser, so it stays until v1.0 is
actually approved — at which point the badge comes off and the `_v1.0-Draft` sequencing diagrams in
[`../../../base_specification_artifacts/sequencing_uml/`](../../../base_specification_artifacts/sequencing_uml/)
are renamed in the same pass.

When the tool is revised for a future schema version, the version strings to check are the header
subtitle, the draft badge, and the step 1 log banner. The corresponding strings for the CID Editor
and the Compliance Logic diagram are listed in
[`../../cid/tools/interactive/README.md`](../../cid/tools/interactive/README.md).
