# OCP Open Adapter Card — Slot Configuration Data (SCD)

**Document Status:** Draft  
**Specification Revision:** 0.9

---

## Overview

This directory contains the OAC Slot Configuration Data specification, JSON templates, paired reference examples, and a validation tool. SCD is the return path of the CID conversation: the OAC declares what it is, the platform tells it what to be.

```
   OAC  ──── Metadata (which files exist, and how to open them) ──►  Upstream management controller
   OAC  ──── CID  (compatibility characteristics) ────────────────►  Upstream management controller
   OAC  ──── SCDD (configurable fields and defaults) ─────────────►  Upstream management controller
   OAC  ◄─── SCDA (assigned field values) ───────────────────────────┘
```

The Metadata file comes first and is not optional. It is the only file the controller locates by
name; it maps the roles `cid`, `scdd`, and `scda` to the `FileIdentifier` values the controller
then opens. A controller that cannot retrieve or validate it stops there — falling back to matching
`FileName` is prohibited. See [`../metadata/`](../metadata/).

The **SCD Definition (SCDD)** is a PLDM file the OAC publishes: a template of every settable field, each with its type, bounds, response class, and a **mandatory default**. The **SCD Assignment (SCDA)** is a **sparse** PLDM file the controller writes back, keyed by field identifier, carrying only the fields it wants to change.

That structure is what lets a generic controller and an unfamiliar OAC still agree. A controller that does not recognize a field simply omits it, and because every field carries a default, the OAC's behavior is still fully determined. A model in which the controller must infer the configurable surface from the CID has no way to express that — an unknown capability has to be either guessed at or ignored, and neither is safe.

### What this replaces

SCD is a replacement for hardware strapping. A strapped interface commits its width at board layout: *n* inputs distinguish at most 2^*n* states, the encoding is positional and untyped, and both ends must agree on its meaning out of band. Extending it means an additional pin, its pull network, a board revision, and re-qualification — which is why strapping in practice carries a few coarse values, slot identity and link width among them, and leaves everything else to be fixed in firmware per platform.

SCD carries the same information as typed, named, self-describing fields, bounded by the 64 KB transferred Definition limit rather than by pin count. An added attribute costs a schema revision shipped by firmware update, not an electrical respin. Because identifiers are namespaced, a vendor adds fields under its own `pen.<IANA PEN>.` prefix with no OCP registration and no risk of collision, and a controller that has never heard of them omits them and lets the declared defaults stand. The fixed handful of strapped bits becomes an extensible configuration surface that each OAC describes for itself.

### How this relates to the CID

The OAC Base Specification states the relationship directly: the CID describes the characteristics, requirements, and capabilities of the OAC to the platform, whereas SCD describes the platform environment and operational configuration provided to the OAC. The two are not halves of one schema — they have different subjects. A platform reads the CID to learn what it has been handed. An OAC reads SCD to learn where it has been installed.

The platform environment an OAC needs falls into three kinds, and the OCP-defined registry of Specification Section 10 is organized around them: platform identity the OAC cannot infer, slot identity being the canonical case; the conditions the slot provides, such as the sustained power this position can supply; and the operational configuration the platform selects, such as how a subdividable protocol group is to be partitioned and what power set points the OAC starts from.

Content describing the OAC itself stays in the CID and is not restated here — connector population, lane counts, pin maps, reference clocking, discrete signals, and the Operational Power Level menu. SCD's power fields describe the slot and are bounded by the CID's, which is the general shape of the relationship: SCD selects within what the CID declares, and never beyond it.

### Transport and timing

Both SCD documents move by **PLDM for File Transfer (DSP0242)** over MCTP on the OAC Management USB 2.0 interface. The Definition is read — `DfOpen` → `DfRead` → `DfClose` — and the Assignment is written — `DfOpen` → `DfWrite` → `DfClose`. They are a matched pair: both are Device Files, both are described by a File Descriptor PDR, both are located through the OAC Metadata file, and both are opened by `FileIdentifier`. They differ in direction and in write permission, and in nothing else.

Neither SCD document is FRU data, and neither is classified `FRUDataFile`. PLDM for FRU Data (DSP0257) describes what a part *is* — manufacturer, part number, revision — which is settled before the card is installed. The Definition is a negotiation template and the Assignment is the answer to it; both exist to be exchanged with the platform, which is a different class of content. The CID is still read as a **FRU File** via DSP0257, because the CID genuinely is an inventory of what the card has on its connectors.

The Assignment is written and accepted while the OAC is in Operational State **O3**, *before* `OAC_PWR_EN` is asserted. Primary power is never enabled before the OAC has validated and accepted its configuration. The configuration latches on the O3 → O4 transition. **The accepted configuration shall not be stored in non-volatile memory** — a cached assignment that survives a slot change is a misconfiguration waiting to happen.

---

## Directory Structure

```
scd/
├── README.md                                   ← This file
├── CHANGELOG.md                                ← Revision history and porting notes
├── OAC-SCDD-v0.9.schema.json                   ← JSON Schema, Draft 2020-12
├── OAC-SCDA-v0.9.schema.json                   ← JSON Schema, Draft 2020-12
├── specification/
│   └── OAC-SCD-Specification-v0.9.md
├── templates/
│   ├── OAC-SCDD-TEMPLATE.json                  ← Annotated Definition template
│   └── OAC-SCDA-TEMPLATE.json                  ← Annotated Assignment template
├── examples/                                   ← Matched CID + SCDD + SCDA triples (A, B, C)
└── tools/
    ├── validate-scd.py                         ← Validator
    └── test-validate-scd.py                    ← Self-test, positive and negative cases
```

Each of the four directories carries its own `README.md`, omitted above; those are where the authoring guidance lives.

The schemas sit at the top of this directory rather than in a `schema/` subfolder, so that each `$id` — a raw GitHub URL pointing at this path — stays short and stable. They state structure only. The cross-document rules — that an Assignment key names a declared field, that a value falls inside that field's bounds, that the power triple is self-consistent — are beyond what JSON Schema can express and remain the work of [`tools/validate-scd.py`](tools/validate-scd.py).

Only the current revision is carried in the tree. Superseded revisions remain retrievable from git history; CHANGELOG.md names the commit. The companion [CID directory](../cid/) is organized differently — it keeps revision-named subfolders for templates and examples. Neither layout should be harmonized to the other without raising it with the workstream.

---

## Document Structure

An SCD Definition is a JSON object with two root members — `"$schema"` and `"oac_scdd"` — and two
sections inside `"oac_scdd"`:

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/scd-v0.9/management/scd/OAC-SCDD-v0.9.schema.json",
  "oac_scdd": {
    "metadata": { "oac_scd_spec_revision": "0.9", "definition_revision": 1, ... },
    "fields":   [ { "id": "ocp.slot_id", "type": "integer", "default": 255, ... } ]
  }
}
```

An SCD Assignment is a JSON object with the same two root members — `"$schema"` and `"oac_scda"` —
also two sections, with the assignments keyed by field identifier:

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/scd-v0.9/management/scd/OAC-SCDA-v0.9.schema.json",
  "oac_scda": {
    "metadata":    { "oac_scd_spec_revision": "0.9", "definition_revision": 1 },
    "assignments": { "ocp.slot_id": 5, "ocp.max_power_w": 2000 }
  }
}
```

Field identifiers are namespaced. `ocp.` is reserved for the registry in Specification Section 10; a vendor uses `pen.<IANA PEN>.<field_name>` and needs no OCP registration to do so.

Five rules carry most of the weight:

- **Every field descriptor carries a default.** This is what makes a sparse Assignment safe, and it is not optional.
- **The Assignment is sparse.** Omission means "use the default," which is a decision, not an oversight.
- **`response` classifies the value, not the document.** An Assignment that omits a `required` field that is **in effect** is not *rejected* — validation is atomic and an absent key is not a validation failure. But neither is it a valid configuration: the OAC reports State Set 15 state 4, *Missing Configuration*, on its SCDA Acceptance State Sensor, and the upstream management controller shall not energize the slot on that reading. It supplies the field and writes a replacement Assignment while the OAC is still in O3. Because that gate is absolute, marking a field `required` has a real cost, and a vendor field under `pen.<IANA PEN>.` that a generic controller cannot know about should be classified `optional`.
- **Group names are unique within a connector, not across the document.** The binding key is the pair `(cid_connector, cid_group_name)`. Two connectors may both declare a group named `pcie_primary`, and that is conformant.
- **Contradictory power values are rejected, not reconciled.** `ocp.initial_power_max_w` shall not exceed `ocp.max_power_w`, and `ocp.initial_power_min_w` shall not exceed `ocp.initial_power_max_w`. Either violation is a cross-field failure under Section 11.3.1 and the OAC rejects the whole document.

---

## Quick Start

1. Read the OAC Metadata file and resolve the `cid`, `scdd`, and `scda` roles to their `FileIdentifier` values. Everything below depends on this step; nothing is found by name.
2. Read the OAC's CID over PLDM for FRU Data. Decide whether to power it at all.
3. Read the OAC's SCD Definition over PLDM for File Transfer, and resolve any `connector_profile` references in the CID.
4. Copy `templates/OAC-SCDA-TEMPLATE.json` and compose an Assignment. Supply a value for every field the Definition marks `required` — restating the declared default is a valid way to satisfy one you are content with — and omit the `optional` fields you have no opinion about.
5. Echo the Definition's `definition_revision` in your Assignment metadata if you like. It is informational provenance; the OAC does not check it, and a cached Definition is instead discarded when `OAC_MC_RDY` deasserts.
6. Delete every `$comment` key — ECMA-404 permits no comments, so the annotations are an authoring convenience only.
7. Validate with `tools/validate-scd.py`.
8. Minify. The transferred size limit is 64 KB for a Definition and 64 KB for an Assignment — the same figure, because an Assignment composed against a Definition cannot be larger than it.
9. Transfer with `DfOpen`/`DfWrite`/`DfClose` while the OAC is in O3.
10. Read the SCDA Acceptance State Sensor. Assert `OAC_PWR_EN` only on state 1, *Valid Configuration*. On state 4, *Missing Configuration*, supply the omitted `required` fields in effect and return to step 9 — the OAC is still in O3 and will accept a replacement. Where state 4 is instead caused by a Definition that flagged a sentinel default on a field it classified `optional`, there is nothing to supply: treat the OAC as non-conformant and stop.

To author a Definition rather than an Assignment — that is, if you are building an OAC — start from `templates/OAC-SCDD-TEMPLATE.json` and read `templates/README.md`.

---

## Reference Examples

Three matched triples ship here. Full write-ups are in [examples/README.md](examples/README.md).

| Triple | Exercises |
|--------|-----------|
| **A** | The smallest legal pair. CONN0 by profile reference, no subdividable group, no settable power band, so the Definition declares two fields and no `protocol_group` binding at all |
| **B** | The common case. One subdividable group, both response classes, both `cid_binding` kinds, the sentinel default, both namespaces, the cross-field power relation — and a sparse Assignment whose *omissions* are the instructive half |
| **C** | **The conformance triple.** Two connectors each declare a group named `pcie_primary`. That duplicate is deliberate and conformant; a validator enforcing document-wide name uniqueness will reject this CID, which is exactly the failure this triple exists to catch |

The size asymmetry is the point. A CID carries per-lane pin maps and runs to tens of kilobytes. A Definition is dominated by prose descriptions and runs to a few kilobytes. An Assignment is a handful of scalars and stays under a kilobyte.

---

## Validation Tool

`tools/validate-scd.py` validates a Definition, optionally an Assignment against it, and optionally both against the CID:

```
python3 tools/validate-scd.py \
    --cid  examples/OAC-CID-0.9-TripleC-MultiConnector-NameReuse.json \
    --scdd examples/OAC-SCDD-0.9-TripleC-MultiConnector-NameReuse.json \
    --scda examples/OAC-SCDA-0.9-TripleC-Slot1-PartialSubdivision.json
```

Exit status is `0` for accepted, and energizable where an Assignment was supplied, `1` for rejected, `2` for a tool or input error, and `3` for an Assignment that was not rejected but reports State Set 15 state 4 and therefore does not energize the slot. `tools/test-validate-scd.py` runs the shipped examples plus a suite of deliberate mutations; see [tools/README.md](tools/README.md).

---

## Revision History

See [CHANGELOG.md](CHANGELOG.md). The most recent revision, **2026-12-16**, is the first that is
breaking for an implementation: both documents gained a required root `$schema` member, and the
metadata revision fields were renamed — `schema_version` became `oac_scd_spec_revision` and, in the
Definition, `oac_spec_revision` became `oac_base_spec_revision`. Two JSON Schemas were published
alongside. No negotiation behaviour changed.

---

## Normative References

These are the normative references of Specification Section 2.

| Reference | Document |
|-----------|----------|
| DSP0236 | DMTF, "Management Component Transport Protocol (MCTP) Base Specification," v1.3 |
| DSP0240 | DMTF, "PLDM Base Specification," v1.2 |
| DSP0241 | DMTF, "PLDM over MCTP Binding Specification," v1.0 |
| DSP0242 | DMTF, "PLDM for File Transfer Specification" |
| DSP0248 | DMTF, "PLDM for Platform Monitoring and Control Specification," v1.4.0 |
| DSP0249 | DMTF, "PLDM State Set Specification," v1.4.0 |
| DSP0251 | DMTF, "PLDM Platform Descriptor Record (PDR) Specification," v1.0.0 |
| DSP0257 | DMTF, "PLDM for FRU Data Specification," v2.0 |
| ECMA-404 | ECMA International, "JSON Data Interchange Syntax," 2nd Ed. |
| OAC-CID-SPEC | OCP, "OAC Connector Interface Definition (CID) Specification," v0.9 |
| OCP OAC | OCP, "Open Adapter Card Base Specification," v0.9 |

DSP0247 is cited in the specification as informative precedent for the Definition/Assignment split, not as a normative reference.

---

## License

Everything in this repository is licensed under the Apache License, Version 2.0. See
[LICENSE](../../LICENSE) at the repository root for the full text.
