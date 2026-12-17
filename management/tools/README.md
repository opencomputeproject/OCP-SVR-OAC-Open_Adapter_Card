# Management Tools

**Scope:** tooling that spans more than one management artifact
**Standing:** none — nothing here is a specification artifact

The four folders beside this one each hold a specification and the tooling that serves it:
[`cid/tools/`](../cid/tools/) edits and diagrams CIDs, [`scd/tools/`](../scd/tools/) validates SCD
triples, [`metadata/tools/`](../metadata/tools/) validates metadata documents. A tool that reads
only one artifact belongs with that artifact, and those three stay where they are.

This folder is for the tools that do not fit that rule — the ones that read the OAC Metadata file,
the CID and the SCD together, against the records of [`../pdr/`](../pdr/), because the thing they
model is the conversation rather than any one document in it. Filing such a tool under a single
artifact makes a claim about it that is not true, and leaves it reaching four directory levels back
out to everything else it needs.

---

## Contents

| Directory | What is in it |
|-----------|---------------|
| [interactive/](interactive/) | Self-contained browser tools — open the HTML directly, no server or build step |

Currently one tool lives here: the
[OAC Insertion, Discovery and Initialization Emulator](interactive/oac-insertion-discovery-initialization-emulator/), which
animates seating an OAC into a slot and running the full initialization sequence from mechanical
seating through to Operational State O5. It reads all four management documents — metadata, CID,
Definition, and the Assignment it composes itself — and walks the PDR repository while it does it.

---

## What does *not* live here

| Tool | Home | Why |
|------|------|-----|
| [OAC CID Editor](../cid/tools/interactive/oac-cid-editor/) | `cid/tools/` | Authors CID documents and connector profiles. Reads and writes one artifact. |
| [OAC CID Compliance Logic](../cid/tools/interactive/oac-cid-compliance-logic/) | `cid/tools/` | Draws the controller's CID compatibility check sequence. One artifact, one diagram. |
| [`validate-cid.py`](../cid/tools/) | `cid/tools/` | Validates a CID or a connector profile. Resolves profile references, but a profile is part of the CID artifact, not a second one. |
| [`validate-scd.py`](../scd/tools/) | `scd/tools/` | Validates a CID + Definition + Assignment triple. Reads a CID, but as the thing the SCD binds into — SCD is what it validates. |
| [`validate-metadata.py`](../metadata/tools/) | `metadata/tools/` | Validates one metadata document against its schema. |

The `validate-scd.py` row is the one worth reading twice, because it is the closest call. It takes a
`--cid` argument and will resolve connector profiles, so by file count it looks cross-artifact. It
is not: every check it performs is an SCD conformance check, and the CID is an input the Definition
is measured against rather than a document being evaluated in its own right. The test is not *how
many files does it open* but *whose rules is it enforcing*.

---

## Status

Nothing in this folder carries OCP standing. These are teaching and development aids; they are not
conformance testers, and no behavior they exhibit is normative. Where a tool animates sequencing
from the unratified Base Specification v1.0-Draft rather than from v0.9, it says so on screen and
its README says so too.
