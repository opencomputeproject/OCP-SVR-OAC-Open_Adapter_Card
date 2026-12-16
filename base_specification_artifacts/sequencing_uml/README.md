# Sequencing UML

**Format:** PlantUML (`.puml`)
**Related Base Specification sections:** 10.1.1 Operational States · 10.1.2 Operational Power Levels · 10.1.3 Power Brake Response and Timing · 10.2.6 Determining Electrical Interoperability · 10.2.7 Initialization and Sequencing

PlantUML sequence diagrams of the OAC operational-state transitions, from seating through power
throttling. Two participants appear throughout: **Baseboard** and **OAC**.

This directory carries **two sets** of diagrams covering the same sequence at two specification
revisions. Read the next section before using either.

---

## Two Revisions, and Which One to Cite

| Set | Suffix | Tracks | Status |
|-----|--------|--------|--------|
| v0.9 | `_v0.9.puml` | OAC Base Specification **v0.9** | Corresponds to an approved specification revision. Cite this set in anything that must reference a real spec revision |
| v1.0-Draft | `_v1.0-Draft.puml` | OAC Base Specification **v1.0-Draft** | **Draft. Not an approved OCP specification.** Under workstream review, subject to change without notice up to and including removal |

The `_v1.0-Draft` files are **not** OAC Base Specification v1.0 and carry no OCP ratification. Each
file opens with a comment banner saying so, and each rendered diagram carries a subtitle saying so,
so the warning survives being pasted into a slide or a document. Do not strip either one, and do not
rename these files to `_v1.0` — the suffix is the only thing distinguishing a draft figure from a
ratified one once a PNG has been exported.

---

## Contents

### v1.0-Draft set

| File | Covers | Description |
|------|--------|-------------|
| [OAC_IntializationSequence_Full_v1.0-Draft.puml](OAC_IntializationSequence_Full_v1.0-Draft.puml) | O0 → O7 | The complete sequence in one diagram. Master; the three phase files below are extracts |
| [OAC_IntializationSequence_O0-O3_v1.0-Draft.puml](OAC_IntializationSequence_O0-O3_v1.0-Draft.puml) | O0 → O3 | Seating, presence, auxiliary power, management bring-up, and the full management-file exchange |
| [OAC_IntializationSequence_O3-O5_v1.0-Draft.puml](OAC_IntializationSequence_O3-O5_v1.0-Draft.puml) | O3 → O5 | Acceptance gate, bus bar energization, primary power enable, reset release, enumeration |
| [OAC_IntializationSequence_O5-O7_v1.0-Draft.puml](OAC_IntializationSequence_O5-O7_v1.0-Draft.puml) | O5 → O6 → O7 | Power throttling, both the managed path and the power brake path |

### v0.9 set

| File | Covers |
|------|--------|
| [OAC_IntializationSequence_Full_v0.9.puml](OAC_IntializationSequence_Full_v0.9.puml) | O0 → O7 |
| [OAC_IntializationSequence_O0-O3_v0.9.puml](OAC_IntializationSequence_O0-O3_v0.9.puml) | O0 → O3 |
| [OAC_IntializationSequence_O3-O5_v0.9.puml](OAC_IntializationSequence_O3-O5_v0.9.puml) | O3 → O5 |
| [OAC_IntializationSequence_O5-O7_v0.9.puml](OAC_IntializationSequence_O5-O7_v0.9.puml) | O5 → O6 → O7 |

Within each set, the phase files exist because the full sequence does not fit legibly on a
specification page. They are extracts, not independent diagrams — **a change to the full diagram
must be mirrored into the affected phase file, and vice versa.**

---

## What Each Diagram Shows

The descriptions below follow the **v1.0-Draft** set. Where v0.9 differs, it is called out.

### O0 → O3 — Seating to Management Initialized

The OAC is seated, which grounds `OAC_PRSNT[0:6]#` (or is discovered via M-PESTI) and takes the slot
from **O0** to **O1**. The baseboard enables +12V_AUX, the OAC brings up its standby rails and
answers `OAC_AUX_PWR_GD`, reaching **O2**. `OAC_MC_RST#` is deasserted, the management controller
boots and enables its MCTP/PLDM services, asserts `OAC_MC_RDY`, and the baseboard enumerates the OAC
Management USB 2.0 interface on CONN0 and establishes MCTP/PLDM communication, reaching **O3**.

Seating happens in an **unpowered slot**. The OAC does not support hot insertion or hot removal, and
v1.0-Draft §10.2.7.1.1 accordingly makes gating +12V_AUX on `OAC_PRSNT[0:6]#` optional — a platform
may provide +12V_AUX continuously. The diagram carries that note explicitly, because reading the
presence edge as a hot-plug event is the most common way to misread this phase.

Everything the platform needs in order to decide whether to energize the slot happens in O3, on
auxiliary power alone. OAC slots carry up to 5 kW, so the baseboard cannot discover a card by
powering it and observing the result.

The management exchange is drawn as six labelled steps, and **the order is normative** — v1.0-Draft
§10.2.7.1 states the operations occur in the order given:

0. **Metadata discovery.** Query the **OAC Metadata file**, the only management file the baseboard
   locates by name, and resolve the `cid`, `scdd`, and `scda` roles to `FileIdentifier` values. See
   [`../../management/metadata/`](../../management/metadata/). Bypassing Metadata discovery to
   locate the CID by a predefined filename is prohibited. Failure terminates the sequence.
1. **Interoperability determination.** Retrieve and evaluate the **CID**. Failure terminates the
   sequence; the SCDD is never retrieved and the slot is never energized. See
   [`../../management/cid/`](../../management/cid/).
2–3. **Configuration.** Retrieve the **SCDD**, resolve its `cid_binding` objects against the CID,
   and derive the **SCDA**. See [`../../management/scd/`](../../management/scd/).
4–5. **Delivery and validation.** Write the SCDA, which the OAC validates, applies, and reflects in
   the **SCDA Acceptance State Sensor**.
6. **Acceptance gate.** Read that sensor back.

The v0.9 diagrams compress steps 2 through 6 and do not show the acceptance gate as a distinct
operation. That is the single largest difference between the two sets.

### O3 → O5 — Primary Power to Operational

Two gates must both pass before the slot is energized, per v1.0-Draft §10.2.6.2: successful
CID-based compatibility validation, **and** SCDA acceptance as reported by the SCDA Acceptance State
Sensor. The baseboard then energizes the primary bus bar at the CID-declared voltage and **confirms
it present and in range before** asserting `OAC_PWR_EN` — the ordering matters and is drawn
explicitly, because asserting `OAC_PWR_EN` into an unenergized bus bar is the natural wrong guess.

The OAC brings up its primary voltage regulators and clocks and answers with `OAC_PWR_GD`, which
*is* **O4**. The accepted SCD configuration latches on this transition, and the latch is an
OAC-side action. `OAC_PLT_RST#` is then deasserted, the OAC initializes its primary-domain devices,
the baseboard enumerates them, and the slot reaches **O5**.

The diagram carries an explicit note that when several OACs share a platform, primary power may be
applied sequentially, so the interval between one card's `OAC_PWR_GD` and the next power-up event is
platform-dependent and must not be assumed.

### O5 → O6 → O7 — Throttling and Power Brake

Two distinct mechanisms, deliberately drawn together:

**Managed throttling (O5 → O6).** Either the baseboard writes a new Operational Power Limit, or the
OAC reduces power on its own initiative. Either way the OAC emits an OPL PLDM transition event and
the slot is **Power Constrained**.

**Power brake (O5 or O6 → O7).** The baseboard asserts `OAC_PWRBRK#`. The OAC reduces to **OPL-EMG**
and emits a transition event, reaching **Emergency Power Constrained**. This path takes precedence
over every software- and firmware-configured limit, and its timing is a compliance requirement — see
[`../timing_json/`](../timing_json/). The managed path has no comparable deadline, which is the
reason the two are separate mechanisms rather than one.

---

## Rendering

```
plantuml OAC_IntializationSequence_Full_v1.0-Draft.puml          # requires Java + Graphviz
plantuml -tsvg OAC_IntializationSequence_Full_v1.0-Draft.puml    # SVG, preferred for spec builds
```

Or paste the file contents into [plantuml.com/plantuml](https://www.plantuml.com/plantuml). No local
installation is needed for review.

---

## Editing Conventions

- Operational state labels are PlantUML `note left of Baseboard` blocks containing only the state
  identifier (`O0`, `O3`, `O5/O6`). Keep them that way — they read as a state gutter down the left
  edge of the diagram, which is the point.
- Phase boundaries are `== ... ==` separators whose text names the state range covered.
- Normative step groupings are `group Step N — ...` blocks. The step numbers are the numbered
  operations of Base Specification §10.2.7.1, not an invention of the diagram.
- Use exact Base Specification signal names, including the active-low `#` suffix.
- Explanatory prose goes in `note right of Baseboard` blocks, so that notes and state labels do not
  compete for the same column.
- The card is the **OAC**, never "the adapter".
- The draft banner and the draft subtitle are part of the artifact. Do not remove them from a
  `_v1.0-Draft` file.

---

## Known Issues

Carried here so they are not rediscovered.

### Affecting both sets

| Issue | Where |
|-------|-------|
| `Intialization` is misspelled in all filenames | Filenames, both sets |

Renaming the files is a breaking change for anything linking to them, so it is deferred to a
coordinated revision rather than done piecemeal. The v1.0-Draft files keep the misspelling
deliberately, so that the two sets sort together and differ only by suffix.

### Affecting the v0.9 set only

These are fixed in the v1.0-Draft set. They remain in the v0.9 files because those correspond to an
approved specification revision and are not edited in place.

| Issue | Where |
|-------|-------|
| `@startuml OAC power up to S5` — should read `O5`; `S5` is an ACPI system state and does not exist in the OAC model | All four v0.9 files, line 1 |
| `Intialize devices in primary power domain` | `O3-O5_v0.9`, and the corresponding line in `Full_v0.9` |
| `Check OAC Adapter Presence` — should be `Check OAC Presence` | `Full_v0.9` and `O0-O3_v0.9` |
| `else adapter initialized` — should be `else OAC initiated` | `O5-O7_v0.9`, and the corresponding line in `Full_v0.9` |
| `Assert PWRBRK#` — should be `Assert OAC_PWRBRK#` | `O5-O7_v0.9`, and the corresponding line in `Full_v0.9` |
| Phase title reads `O5 to O7` but the phase ends at O6; `Full_v0.9` labels the same phase `O5 to O6` correctly | `O5-O7_v0.9`, first `==` separator |
| `Auxliary` misspelled | `O0-O3_v0.9`, and the corresponding line in `Full_v0.9` |

### Not carried forward

Earlier drafts of the 1.0 diagrams included `O3-O6` and `O6-O8` phase files. Those used an
operational-state numbering that no longer exists — the model ends at **O7**, not O8. They are not
present in this directory and must not be reintroduced.
