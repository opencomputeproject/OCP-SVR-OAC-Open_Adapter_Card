# OCP Open Adapter Card — Platform Descriptor Records

**Document Status:** Informative reference
**Companion Specification Revision:** 0.9

---

## Overview

This directory carries one document: a consolidated, record-by-record account of every Platform Descriptor Record an OAC publishes in support of its four management files.

| | |
|---|---|
| [OAC-PDR-Reference-v0.9.md](OAC-PDR-Reference-v0.9.md) | The reference. Fifteen records, presented in DSP2061 Chapter 6 style. |

Fifteen records cover the whole model:

```
 2  Entity Association PDRs      the OAC's physical and logical containment of the
                                 four management files
 4  File Descriptor PDRs         one per management file
 4  Numeric Sensor PDRs          file size monitoring
 5  State Sensor PDRs            one device file state sensor per file,
                                 plus the SCDA Acceptance State Sensor
```

---

## This directory is informative

Nothing here is normative. Every field value in the reference is required, permitted, or recommended by one of the three companion specifications, and Section 11 of the reference names the governing clause for each. **Where the reference and a companion specification differ, the specification governs** and the difference is a defect in the reference.

The reference states no requirement of its own and contains no shall-statements attributable to it. Where it reports one, the requirement belongs to the cited specification.

---

## Why this directory exists

The same records used to appear in three places. [OAC-CID-SPEC](../cid/specification/) Annex B gave the CID's File Descriptor PDR and its two sensors; [OAC-SCD-SPEC](../scd/specification/) Annex C gave the same for both SCD files plus the acceptance sensor; [OAC-METADATA-SPEC](../metadata/specification/) Annex B gave the metadata file's. Each annex was correct about its own document and silent about the others, and nothing kept the three in step — the shared fields, `ContainerID` and `PLDMTerminusHandle` and the entity instance numbering, are precisely the ones a reader has to see together to get right.

Those three annexes now point here. Each keeps its letter and its heading so that cross-references into it still resolve; only the body is replaced.

The consolidation also made room for material no single specification could sensibly carry: the two Entity Association PDRs, which describe how the four files relate to the OAC — one physically, one as its management file set — and which belong to no one of the three documents.

---

## What the reference covers

The four files, in the order an upstream management controller meets them:

| File | Classification | Transport | Sensors |
|------|---------------|-----------|---------|
| `OAC_METADATA.json` | `MetaDataFile` | PLDM for File Transfer (DSP0242) | Device file state; size sensor recommended |
| `OAC_CID.json` | `FRUDataFile` | PLDM for FRU Data (DSP0257) | Size, device file state |
| `OAC_SCDD.json` | `OtherFile` | PLDM for File Transfer (DSP0242) | Size, device file state |
| `OAC_SCDA.json` | `OtherFile` | PLDM for File Transfer (DSP0242) | Size, device file state, **SCDA acceptance** |

The CID is the one management file that is FRU data. The File Descriptor PDR that describes it is a separate record under DSP0251 — DSP0257 governs the content and its retrieval, DSP0251 governs the record that describes the file. The two are easy to conflate and the reference says so explicitly.

The Assignment is the one file the upstream management controller writes, which is why it is a **Regular File** where the other three are **Fixed Length Files**, and why it carries a third sensor where the others carry two.

---

## Which DMTF document defines what

PDR definitions were carried in DSP0248 through version 1.3.1, and DMTF relocated them into DSP0251 v1.0.0 at DSP0248 version 1.4.0. Across this repository:

- **DSP0251** — PDR record formats and fields.
- **DSP0248** — PLDM monitoring and control behavior: reading sensors, setting effecters.
- **DSP0242** — file transfer commands, and the sensor requirements that attach to a file characteristic.
- **DSP0249** — entity type codes and state set contents.

An implementation working from DSP0248 1.3.1 will find the same record definitions there.

---

## Three things worth reading before implementing

**Classification is not access.** `FileClassification` describes what a file holds. The *file characteristic* — Fixed Length File or Regular File — is what governs how the file is accessed and which sensors DSP0242 requires. An upstream management controller should not key its behavior on the classification byte.

**`FileMaximumSize` is exact for three of the four files.** DSP0242 equates a fixed-length file's size to this field, so for the metadata file, the CID, and the Definition it is the exact transferred size rather than a padded upper bound, and the OAC updates it whenever a firmware update replaces the file. Only the Assignment's is a genuine maximum.

**A sensor is bound to its file by entity identification, and by nothing else.** Same `EntityType`, same `EntityInstanceNumber`, same `ContainerID` as the file's File Descriptor PDR. Get these wrong and the sensor silently attaches to a different file: the transport raises no error, and the controller reads a plausible value for a file it did not ask about.

---

## Example values

The reference uses one internally consistent set of example handles, sensor IDs, container IDs, and entity instance numbers, so that the whole model can be read as a single plausible implementation. **None of it is normative.** Example values carry a marker:

| Marker | Meaning |
|--------|---------|
| `*` | Implementation-chosen, subject only to the uniqueness rules |
| `†` | Implementation-chosen, but repeated from an earlier record; the table says which |
| `~` | An example size |

Record handles need be neither contiguous nor ordered, and an upstream management controller shall not assume any ordering of the PDR repository.

---

## Seeing the repository walked

The [Insertion Emulator](../tools/interactive/oac-insertion-discovery-initialization-emulator/) draws all fifteen records as a panel and lights them up as its step 0 narration reaches them, which is the quickest way to read this reference as a sequence rather than as a table. Two values in that panel are taken from live data rather than from here: each `FileIdentifier` is read out of the OAC Metadata document loaded into the tool, and each size sensor reads the real byte count of the file in hand, falling back to the example size and marking it where none was loaded.

The emulator's walk begins where a controller's does — a `FileName` match against a `PDRType` 30 record — and follows an identifier the previous step produced at every step after it. It never reads a handle to decide what a record is, for the reason the paragraph above gives.

The three `file_identifier` values in [`../metadata/examples/`](../metadata/examples/) are `3`, `4` and `5` to agree with the File Descriptor PDRs here, so the two documents can be read side by side. That agreement is editorial. A `FileIdentifier` and a `RecordHandle` are unrelated quantities, and neither document makes any value in the other normative.

---

## Open items

Section 12 of the reference carries three, all for OCP OAC workstream resolution: the `FileCapabilities` bits no specification fixes — `FileTrunc`, `DataVolatility`, `FcZeroLengthPermitted`, `Read Polled`; whether to ask DMTF for a classification that names configuration content, since `OtherFile` says only what the two SCD files are not; and the CID's `SuperiorDirectoryFileIdentifier`, which OAC-METADATA-SPEC and OAC-SCD-SPEC fix for their own files and OAC-CID-SPEC leaves unstated.

Section 13 lists every point at which the reference departs from the contributed material it was built from, with the governing clause for each. The consequential one is the meaning of SCDA acceptance state 4.

---

## Revision History

See [CHANGELOG.md](CHANGELOG.md).

---

## License

Everything in this repository is licensed under the Apache License, Version 2.0. See
[LICENSE](../../LICENSE) at the repository root for the full text.
