# OCP Open Adapter Card — OAC Metadata

**Document Status:** Draft  
**Specification Revision:** 0.9

---

## Overview

This directory contains the OAC Metadata specification, its JSON Schema, an annotated template, a reference example, and a validation tool. The metadata file is the entry point to the OAC management model: the upstream management controller reads it first, and uses it to locate everything else.

```
   OAC  ──── Metadata (where the management files are) ──►  Upstream management controller
                                                                      │
                   ┌──────────────────────────────────────────────────┘
                   ▼
   OAC  ──── CID  (compatibility characteristics) ───────►  Upstream management controller
   OAC  ──── SCDD (configurable fields and defaults) ────►  Upstream management controller
   OAC  ◄─── SCDA (assigned field values) ──────────────────┘
```

The file carries a mapping from file role to the `FileIdentifier` and `FileName` of the DSP0251 File Descriptor PDR that describes that file, plus two revision declarations. It carries no connector data, no power data, and no configuration data.

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/metadata-v0.9/management/metadata/OAC-Metadata-v0.9.schema.json",
  "oac_metadata": {
    "oac_metadata_spec_revision": "0.9",
    "oac_base_spec_revision": "0.9",
    "files": {
      "cid":  { "file_identifier": 3, "file_name": "OAC_CID.json"  },
      "scdd": { "file_identifier": 4, "file_name": "OAC_SCDD.json" },
      "scda": { "file_identifier": 5, "file_name": "OAC_SCDA.json" }
    }
  }
}
```

### What this replaces

Previously the CID and SCD specifications each fixed a `FileName` string, and a controller located the files by matching those strings against the File Descriptor PDRs the OAC published. The arrangement worked, but it put the file catalogue in the specifications rather than on the card: every new management file required a new reserved name in a published document, and a controller could find only the files whose names were compiled into it.

The metadata file moves the catalogue onto the card. A new file role is added by extending a JSON document in a later revision of this specification, and a controller that has never heard of that role ignores it and carries on — which is precisely the behavior that makes the extension safe to ship.

That extensibility belongs to the specification, not to the implementation. The role set is **closed**: an OAC publishes `cid`, `scdd`, and `scda`, all three required, and nothing else.

### The name does not disappear

It reduces from three reserved strings to one. The metadata file is itself a file in the PDR repository, so something has to be known in advance to find it. That something is:

```
OAC_METADATA.json
```

This is the only reserved `FileName` in the OAC management model, and an OAC shall not assign it to any other file. Specification Section 6.3 fixes it.

### Name identifies, identifier opens

Worth stating once, because it is the detail implementations get wrong. `FileName` is a `strASCII` string carried in the File Descriptor PDR; `FileIdentifier` is a `uint16` in that same record, unique relative to the PLDM Terminus ID, and it is what `DfOpen` takes. A controller therefore **matches on the name to find the record, then opens with the identifier from that record**. The metadata file carries both for every role so that a controller never has to perform the first step again after the bootstrap.

The `file_name` values remain fixed by specification, which looks at first like a contradiction of the whole exercise. It is not. Those names are no longer the discovery mechanism — they are retained so the files stay identifiable in a PDR dump, a firmware image, and diagnostic tooling.

### Transport and timing

The metadata file is published as a **Device File** classified `MetaDataFile` and read via PLDM for File Transfer (DSP0242) over MCTP on the OAC Management USB 2.0 interface — the same path the two SCD documents it points at use. The CID is the one OAC management file that is FRU data, retrieved per DSP0257. It is read-only; an OAC rejects writes to it.

`MetaDataFile` is the classification DSP0251 defines for a file that describes other files, which is exactly and only what this one does. The earlier `FRUDataFile` classification sat awkwardly beside the access path: the specification has always required a controller to find the record by `FileName` and then open it with `DfOpen`, which is file transfer, not FRU retrieval. Classification and access now agree.

It is retrieved in Operational State **O3**, before `OAC_PWR_EN` is asserted, and before the CID. If it cannot be read or fails validation, the slot is **not** energized, and a controller shall **not** fall back to matching `OAC_CID.json` directly. That fallback would reintroduce the assumption this file exists to remove, and would energize a slot on data obtained by a path the OAC never advertised.

---

## Directory Structure

```
metadata/
├── README.md                                   ← This file
├── CHANGELOG.md                                ← Revision history and porting notes
├── OAC-Metadata-v0.9.schema.json               ← JSON Schema, Draft 2020-12
├── specification/
│   └── OAC-Metadata-Specification-v0.9.md
├── templates/
│   └── OAC-METADATA-TEMPLATE.json              ← Annotated authoring template
├── examples/                                   ← One reference document (A)
└── tools/
    ├── validate-metadata.py                    ← Validator
    └── test-validate-metadata.py               ← Self-test, positive and negative cases
```

Each of the four directories carries its own `README.md`, omitted above; those are where the authoring guidance lives.

The schema sits at the top of this directory rather than in a `schema/` subfolder, so that its `$id` — a raw GitHub URL pointing at this path — stays short and stable. Only the current revision is carried in the tree, following the [SCD layout](../scd/) rather than the revision-named subfolders of the [CID](../cid/).

---

## Rules That Carry the Weight

- **All three roles are mandatory.** `cid`, `scdd`, and `scda`. The CID is what the energization decision is made on, and an OAC that publishes no CID cannot be evaluated. The two SCD roles are required because the configuration exchange is part of bringing a card up, not an optional extra — an OAC with little to configure publishes a small Definition and is answered with an Assignment accepting its defaults.
- **The role set is closed.** No fourth key under `files`, and no vendor namespace. An OAC with files of its own publishes them outside the OAC management model.
- **`file_identifier` values are distinct across roles.** This is the defect the artifact exists to prevent, and the reason the validator has a semantic layer at all — JSON Schema cannot express it. Two roles sharing an identifier send the controller to the wrong file, which it then opens successfully and parses successfully. No error is raised anywhere in the transport.
- **`OAC_METADATA.json` never appears as an entry.** An entry carrying it would describe a file that is already open.
- **Unrecognized keys are ignored at every level of nesting**, not just at the root. A rule written only for the root object would leave undefined exactly the case this document's extensibility depends on.

### A closed role set, and a tolerant controller

Two rules sit next to each other here and look contradictory until you notice they govern different parties.

**An OAC publishes exactly three roles.** The schema rejects anything else. The `pen.<IANA PEN>.<name>` vendor namespace offered in the published revision was withdrawn in revision 2 and no longer validates.

**A controller ignores a role it does not recognize** rather than rejecting the document. This survives the closing of the role set, and it is aimed at a different moment in time: a later revision of this specification may define a fourth role, and a controller written today will then meet a card publishing it. Passing over the unknown role costs that controller nothing. Rejecting the card would strand every deployed controller the first time the role set grew, and the indirection this file exists to provide would buy nothing.

So the validator in this directory enforces today's closed set, and the specification requires controllers to be ready for tomorrow's larger one. Both are correct.

### Version compatibility

`oac_metadata_spec_revision` is `major.minor`, both components permitting multiple digits. A controller accepts a document whose **major** component it implements and ignores roles it does not recognize; it rejects a document whose major component it does not implement.

This is deliberately looser than the SCD, where an Assignment declaring an `oac_scd_spec_revision` the OAC does not support is rejected outright, with no minor-version tolerance. The reason is what each document is. A partially understood SCD Definition can produce a configuration both sides believe is valid and that is not. A role a controller does not recognize is simply a file it will not open, and since every conformant document carries all three defined roles, the controller still holds everything the sequence needs. Minor-version tolerance costs nothing here and is the mechanism by which the extensibility is actually realized.

Unrecognized is not the same as absent, and the two should not be collapsed. An absent role is a malformed document and the slot is not energized; an unrecognized role is a valid document from a later revision, and the controller carries on.

### Two revisions, not one

`oac_metadata_spec_revision` and `oac_base_spec_revision` are both `major.minor` strings, both required, and both read `0.9` everywhere in this tree — which is exactly why the distinction is worth stating before someone writes code that conflates them.

`oac_metadata_spec_revision` is a property of the **document**: which revision of the OAC Metadata specification its structure conforms to. `oac_base_spec_revision` is a property of the **card**: which revision of the OAC Base Specification its pinout, power behavior, and operational state machine were designed to. The two move independently, and the validator has a test case asserting a document in which they differ is accepted.

`oac_base_spec_revision` is the same field, carrying the same value, that the OAC declares in its CID and SCD Definition. Carrying it here as well means a controller learns the card's design generation from the first file it reads, before it has opened anything else. The redundancy is deliberate and the disagreement case is arbitrated rather than left open: **where the metadata file and the CID disagree, the CID governs** (Specification Section 5.3), because the CID is the document the energization decision is made on.

A controller does **not** withhold power on the strength of this field. It is not an energization criterion, and a controller shall not reject a metadata document because `oac_base_spec_revision` names a revision it does not implement — compatibility is decided on the CID.

---

## Quick Start

1. Locate the File Descriptor PDR whose `FileName` is `OAC_METADATA.json`.
2. Open it with the `FileIdentifier` from that same PDR and retrieve the file over DSP0242.
3. Validate per Specification Section 8.2 — including that each declared `file_identifier` corresponds to a PDR that actually exists. A role naming an identifier the repository does not contain is a malformed document, not a missing file.
4. Resolve the `cid` role and retrieve the CID using its identifier. Decide whether to power the OAC at all.
5. Resolve `scdd` and retrieve the Definition, compose an Assignment, and write it to the file `scda` resolves to.
6. Assert `OAC_PWR_EN`.

To author a metadata file — that is, if you are building an OAC — start from `templates/OAC-METADATA-TEMPLATE.json` and read [templates/README.md](templates/README.md). Delete every `$comment` key before shipping and minify the result.

To watch steps 1 through 6 run rather than read them, the [Insertion Emulator](../tools/interactive/oac-insertion-discovery-initialization-emulator/) takes a metadata document as the first of its three OAC files and will not open its CID slot until it has one. It draws the PDR repository of [`../pdr/`](../pdr/) alongside and lights each record as the walk reaches it, so step 1 — a `FileName` match, the only moment in the sequence where a string rather than an identifier does the finding — is visible as the single entry point it is. The identifiers it quotes in every `DfOpen` are read out of the document you load.

---

## Reference Example

One document ships here. The full write-up is in [examples/README.md](examples/README.md).

| Example | Exercises |
|---------|-----------|
| **A** | The conformant document. All three roles, distinct identifiers, the fixed names |

There is one because there is one legal shape — all three roles required, no others permitted — so the only thing that varies between cards is the three `file_identifier` values. Two examples were withdrawn in revision 2 along with the rules that permitted them: a vendor-role document and a CID-only document. Both now appear in the negative half of the self-test, as `PEN_ROLE_REJECTED` and `CID_ONLY_REJECTED`, because a validator left at the old rules still accepts them.

---

## Validation Tool

`tools/validate-metadata.py` validates a metadata document against the schema and then applies the semantic rules the schema cannot express:

```
python3 tools/validate-metadata.py examples/OAC-METADATA-0.9-ExampleA-Minimal.json
```

The schema defaults to the sibling `OAC-Metadata-v0.9.schema.json`, so `--schema` is rarely needed. `--resolve DIR` additionally checks that every advertised `file_name` exists in `DIR`; that is useful against a staged firmware image and meaningless against this repository, where the artifacts carry repository names rather than `FileName` values.

Exit status is `0` for valid, `1` for a failed instance, `2` for a schema or input error, `3` for a missing `jsonschema` dependency. `tools/test-validate-metadata.py` runs the shipped examples and template plus a suite of deliberate mutations; see [tools/README.md](tools/README.md).

---

## Revision History

See [CHANGELOG.md](CHANGELOG.md). The most recent revision, **2026-12-16**, is breaking for an
implementation: the document gained a required root `$schema` member, `schema_version` became
`oac_metadata_spec_revision`, and `oac_spec_revision` became `oac_base_spec_revision`, matching the
renames the CID and the SCD took in the same revision. Nothing the file does changed.

---

## Normative References

These are the normative references of Specification Section 2.

| Reference | Document |
|-----------|----------|
| DSP0236 | DMTF, "Management Component Transport Protocol (MCTP) Base Specification" |
| DSP0240 | DMTF, "PLDM Base Specification," v1.2 |
| DSP0242 | DMTF, "PLDM for File Transfer Specification" |
| DSP0248 | DMTF, "PLDM for Platform Monitoring and Control Specification," v1.4.0 |
| DSP0249 | DMTF, "PLDM State Set Specification," v1.4.0 |
| DSP0251 | DMTF, "PLDM Platform Descriptor Record (PDR) Specification," v1.0.0 |
| DSP0257 | DMTF, "PLDM for FRU Data Specification," v2.0 |
| ECMA-404 | ECMA International, "JSON Data Interchange Syntax," 2nd Ed. |
| OAC-CID-SPEC | OCP, "OAC Connector Interface Definition (CID) Specification," v0.9 |
| OAC-SCD-SPEC | OCP, "OAC Slot Configuration Data (SCD) Specification," v0.9 |
| OCP OAC | OCP, "Open Adapter Card Base Specification," v0.9 |

---

## License

Everything in this repository is licensed under the Apache License, Version 2.0. See
[LICENSE](../../LICENSE) at the repository root for the full text.
