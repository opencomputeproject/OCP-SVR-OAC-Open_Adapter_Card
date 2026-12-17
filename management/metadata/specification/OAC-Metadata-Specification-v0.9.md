# OAC Metadata Specification
## Version: 0.9
### Document Identifier: OAC-METADATA-SPEC
### Document Status: Draft
### Document Language: en-US
### Normative Reference: OCP Open Adapter Card Base Specification v0.9

---

## Foreword

This specification is authored by the OCP Open Adapter Card (OAC) workstream under the Open Compute Project Foundation. It defines the OAC Metadata file, a machine-readable descriptor that an OAC exposes to the upstream management controller and that enumerates the management files the OAC publishes. The OCP OAC workstream retains editorial authority over this document. Contributions, errata reports, and change proposals shall be submitted through the OCP OAC project repository.

This document is a Draft specification. Contents are subject to revision by the OCP OAC workstream prior to final publication.

---

## Contents

1. Scope
2. Normative References
3. Terms and Definitions
4. Symbols and Abbreviated Terms
5. Metadata Overview
   - 5.1 Purpose
   - 5.2 Specification Revision and Compatibility
   - 5.3 Base Specification Revision
6. Metadata as a PLDM File
   - 6.1 General
   - 6.2 Encoding
   - 6.3 File Classification and Access
7. Metadata JSON Document Structure
   - 7.1 General
   - 7.2 oac_metadata Object
   - 7.3 files Object
   - 7.4 File Descriptor Object
8. Metadata Retrieval and Validation
   - 8.1 Retrieval Sequence
   - 8.2 Validation Requirements
   - 8.3 Failure Handling
9. Compliance
   - 9.1 OAC Implementation Requirements
   - 9.2 Upstream Management Controller Requirements

Annex A (informative) -- Example OAC Metadata Document
Annex B (informative) -- PLDM Protocol Field Value Reference

---

## 1. Scope

This specification defines the OAC Metadata file, a normative machine-readable JSON document stored in OAC firmware that enumerates the management files the OAC exposes, and for each one carries the `FileIdentifier` and `FileName` of the DSP0251 File Descriptor PDR that describes it.

The OAC Metadata file is the entry point to the OAC management model. An upstream management controller retrieves it first, in Operational State O3, and uses its contents to locate the Connector Interface Definition (CID), the Slot Configuration Definition (SCDD), and the Slot Configuration Assignment (SCDA).

The mechanism this specification replaces is worth stating plainly, because it determines what the file is for. Previously the CID and SCD specifications each fixed a `FileName` string — `OAC_CID.json`, `OAC_SCDD.json`, `OAC_SCDA.json` — and required an upstream management controller to match that string against the File Descriptor PDRs the OAC published. Each new management file therefore required a new reserved name in a specification, and a controller could locate only the files whose names were known to it at build time. The metadata file replaces that arrangement with a single indirection: one file enumerates the rest, and a new file role is added by extending a JSON document rather than by reserving a further name.

This does not eliminate the well-known name. The metadata file is itself a file in the OAC's PDR repository and must be located before it can be read, so one reserved `FileName` remains. Section 6.3 fixes it. The reduction is from three reserved names to one, and that one is the only reserved file name in the OAC management model.

The following are within the scope of this specification:

- The structure and encoding of the OAC Metadata JSON document
- The reserved `FileName` by which the metadata file is itself located
- The retrieval mechanism via DSP0242 PLDM for File Transfer
- Compliance requirements for OAC implementations and upstream management controller implementations

The following are outside the scope of this specification:

- The content, structure, and semantics of the CID (governed by the OAC Connector Interface Definition Specification)
- The content, structure, and semantics of the SCD Definition and Assignment (governed by the OAC Slot Configuration Data Specification)
- Physical connector mechanical design (governed by OCP Open Adapter Card Base Specification v0.9)
- Upstream management controller firmware implementation details

---

## 2. Normative References

The following documents are normative references for this specification. For dated references, only the edition cited applies. For undated references, the latest edition of the referenced document applies.

| Reference | Document |
|-----------|----------|
| DSP0236 | DMTF, "Management Component Transport Protocol (MCTP) Base Specification" |
| DSP0240 | DMTF, "PLDM Base Specification," Version 1.2 |
| DSP0242 | DMTF, "PLDM for File Transfer Specification" |
| DSP0248 | DMTF, "PLDM for Platform Monitoring and Control Specification," Version 1.4.0 |
| DSP0249 | DMTF, "PLDM State Set Specification," Version 1.4.0 |
| DSP0251 | DMTF, "PLDM Platform Descriptor Record (PDR) Specification," Version 1.0.0 |
| DSP0257 | DMTF, "PLDM for FRU Data Specification," Version 2.0 |
| ECMA-404 | ECMA International, "JSON Data Interchange Syntax," 2nd Edition |
| OCP OAC v0.9 | OCP, "Open Adapter Card Base Specification," Version 0.9 |
| OAC-CID-SPEC | OCP, "OAC Connector Interface Definition (CID) Specification," Version 0.9 |
| OAC-SCD-SPEC | OCP, "OAC Slot Configuration Data (SCD) Specification," Version 0.9 |

---

## 3. Terms and Definitions

**OAC Metadata file** — the JSON document defined by this specification, enumerating the management files an OAC exposes.

**File role** — the key under which a management file appears in the `files` object. This specification defines three, `cid`, `scdd`, and `scda`, and defines no mechanism by which an implementation may add a fourth.

**File Descriptor PDR** — the Platform Descriptor Record defined in DSP0251 that describes a device file, carrying among other fields the `FileIdentifier` and `FileName` of that file. PDR definitions were carried in DSP0248 through version 1.3.1 and moved to DSP0251 at DSP0248 version 1.4.0; this specification cites DSP0251 for every PDR record format and field, and DSP0248 for PLDM monitoring and control behavior.

**`FileIdentifier`** — a `uint16` carried in a File Descriptor PDR, unique relative to the PLDM Terminus ID, and the parameter DSP0242 requires for `DfOpen`.

**`FileName`** — a `strASCII` string carried in a File Descriptor PDR, naming the file it describes.

**Upstream management controller** — the baseboard management entity that retrieves the OAC's management files and decides whether the OAC may be energized.

**Reserved file name** — a `FileName` value fixed by this specification and not available for any other use. This specification defines exactly one.

---

## 4. Symbols and Abbreviated Terms

| Term | Expansion |
|------|-----------|
| CID | Connector Interface Definition |
| MCTP | Management Component Transport Protocol |
| OAC | Open Adapter Card |
| PDR | Platform Descriptor Record |
| PLDM | Platform Level Data Model |
| SCD | Slot Configuration Data |
| SCDA | Slot Configuration Assignment |
| SCDD | Slot Configuration Definition |

---

## 5. Metadata Overview

### 5.1 Purpose

The OAC Metadata file carries a mapping from file role to the pair of values needed to open that file, and two revision declarations that let a controller judge what it is holding before it opens anything. It carries no connector data, no power data, and no configuration data, and an implementation shall not place such data in it. Its sole function is indirection, and the value of that indirection is extensibility — a management file role can be added to the OAC model in a later revision of this specification without reserving a new `FileName` and without a controller needing to know the name in advance.

That extensibility is a property of the specification, not a facility offered to an implementation. The set of roles is closed in this revision: an OAC publishes exactly the three roles of Section 7.3 and no others, and this specification defines no namespace in which an implementation may declare one of its own. An OAC with files of its own to expose publishes them by means outside this document.

The two rules are not in tension, because they govern different parties at different times. A controller shall nonetheless ignore a role it does not recognize, as Section 5.2 requires. The role set is closed as of this revision and a later revision may open it further; a controller built today will then meet a card publishing a role that did not exist when the controller was written, and the only safe behavior is to pass over it. Were a controller instead to reject the document, every future addition to the role set would strand every controller already deployed, and the indirection this file exists to provide would buy nothing.

The metadata file is read before the CID. This ordering is load-bearing and is stated normatively in Section 8.1.

### 5.2 Specification Revision and Compatibility

The `oac_metadata_spec_revision` field declares the revision of this specification the document conforms to, as `major.minor`. Both components may carry multiple digits.

An upstream management controller shall accept a metadata document whose `major` component matches a revision the controller implements, and shall ignore any file role within it that the controller does not recognize. A controller shall reject a document whose `major` component it does not implement.

This rule deliberately differs from the SCD, where a document declaring an `oac_scd_spec_revision` the OAC does not support is rejected outright, with no tolerance for a differing minor component. The difference is intentional and follows from what each document is. The SCD Definition describes a configuration contract whose field semantics a controller must understand exactly or not at all; a partially understood Definition could produce a configuration both sides believe is valid and that is not. The metadata file describes only where files are. A role a controller does not recognize is a file it will not open, and because every conformant document carries the three roles of Table 7.3-1 — which no revision of this specification removes — a controller passing over an unfamiliar role still holds everything the energization sequence requires. The unopened file is one the controller had no use for. Minor-version tolerance here therefore costs nothing and is the mechanism by which the extensibility described in Section 5.1 is actually realized.

This is not the same as a role being absent, and the two shall not be conflated. An absent role is a malformed document and stops the sequence, per Section 8.2; an unrecognized role is a well-formed document from a revision the controller has not caught up with, and is passed over.

An implementation shall not infer from this rule that minor revisions may change the meaning of an existing field. A minor revision may add roles and may add optional members; it shall not alter the semantics of `cid`, `scdd`, `scda`, `file_identifier`, or `file_name`.

### 5.3 Base Specification Revision

The `oac_base_spec_revision` field declares the revision of the OCP Open Adapter Card Base Specification the OAC was designed against, as `major.minor`. It is the same field, carrying the same value, that the OAC declares in the CID at `metadata.oac_base_spec_revision` and in the SCD Definition at the same path.

`oac_metadata_spec_revision` and `oac_base_spec_revision` are different things and are not interchangeable. `oac_metadata_spec_revision` is a property of the *document* — which revision of this specification its structure conforms to. `oac_base_spec_revision` is a property of the *card* — which revision of the Base Specification its pinout, power behavior, and operational state machine were designed to. The two move independently: a revision of this specification that adds a file role implies nothing about the Base Specification, and a Base Specification revision that changes a power envelope implies nothing about this document's structure. An implementation shall not derive either value from the other, and a reader shall not assume they match because they happen to read alike in this revision.

An OAC shall declare the same `oac_base_spec_revision` in the metadata file as it declares in its CID. The two are statements about one card, and a card that makes two different statements about which specification it was built to has published a defect. Where a controller does compare them and finds them in disagreement, the CID governs. The CID is the document the energization decision is made on, and the metadata file is a pointer document that carries no connector or power data against which its claim could be checked.

An upstream management controller shall not withhold energization on the basis of `oac_base_spec_revision` alone, and shall not reject a metadata document because the value is a revision the controller does not implement. The purpose of the field here is to let a controller learn the card's design generation from the first file it reads, before it has opened anything else — useful for logging, inventory, and for selecting among retrieval behaviors. The compatibility decision itself is made on the CID, per OAC-CID-SPEC Section 9, and this specification adds no energization criterion.

---

## 6. Metadata as a PLDM File

### 6.1 General

The OAC Metadata file shall be published by the OAC's management controller as a PLDM file and retrieved by the upstream management controller using PLDM for File Transfer (DSP0242), over the MCTP session established on the OAC Management USB 2.0 interface (CONN0 Columns 10–11). This is the same access method the SCD Definition and SCD Assignment use. The CID is the one OAC management file that is FRU data, retrieved per PLDM for FRU Data (DSP0257), as OAC-CID-SPEC sets out.

**The metadata file is not FRU data.** PLDM for FRU Data (DSP0257) describes a field-replaceable unit: what the part is, who made it, and what its revision is. The metadata file describes none of those things. It describes *other files* — where they are and what they are called — and that is a different kind of content, for which DSP0251 defines the `MetaDataFile` classification. The metadata file is therefore classified `MetaDataFile` and retrieved by file transfer, as Section 6.3 sets out.

This also resolves a tension the earlier classification carried. Section 6.3 has always required a controller to locate the metadata file by `FileName` and then open it with the `FileIdentifier` from the same File Descriptor PDR — which is the DSP0242 `DfOpen` path, not a DSP0257 FRU retrieval. Classifying the file as FRU data while describing a file-transfer access path left the two halves of this clause describing different mechanisms. They now describe one.

The OAC Metadata file shall be read-only from the perspective of the upstream management controller. An OAC shall not accept a write to it. This holds even though the file may describe a writable file: the metadata file states where the SCD Assignment is, and the Assignment is written, but the metadata itself is not.

The OAC Metadata file should be stored in persistent, non-volatile storage on the OAC, so that it is available as soon as the OAC's management controller is ready. An OAC may instead generate it on demand from its own firmware configuration.

A metadata file generated on demand shall be deterministic for a given firmware configuration. An OAC shall not return differing metadata content for the same hardware and firmware version.

The OAC Metadata file shall be retrievable whenever the OAC is in Operational State O3 or later. An OAC shall not require primary power to serve it.

The OAC Metadata file is a Fixed Length File in the sense of DSP0242 — read, not written, after creation, and of a size that does not vary while a given metadata file is being served — and an OAC shall treat it as one. As with the CID, fixed length constrains the file within a firmware revision and not across firmware revisions; an OAC shall set `FileMaximumSize` to the exact transferred size of the metadata file it is currently serving and shall update that field whenever a firmware update replaces it with one of a different size.

### 6.2 Encoding

The OAC Metadata file shall be encoded in UTF-8 per ECMA-404. No byte order mark shall be present. The JSON document shall be syntactically valid per ECMA-404. Comments are not permitted; ECMA-404 defines no comment syntax, and a document containing `//` or `/* */` sequences outside a string literal is malformed.

The `$comment` member described in Section 7.1 is a JSON string member and is not a comment in the ECMA-404 sense. It is permitted.

The OAC shall publish the metadata file in either expanded format JSON or minified format JSON. An upstream management controller shall accept either and shall not reject a metadata file, or treat it as malformed, on the basis of its whitespace encoding. Minified format is recommended for production.

### 6.3 File Classification and Access

The OAC Metadata file shall be represented in the OAC's PDR repository by a File Descriptor PDR as defined in DSP0251, with `EntityType` set to Device File and `FileClassification` set to `MetaDataFile`. The file so described is a Device File and is retrieved as required by Section 6.1.

`FileClassification` describes content; the file characteristic governs access. `MetaDataFile` states what the metadata file holds — a description of other files — and nothing more. It does not alter the fact that the metadata file is a Fixed Length File in the sense of DSP0242, and the sizing and sensor requirements of Section 6.1 and of this section are unaffected by the classification.

The OAC shall set the `FileName` field of that File Descriptor PDR, which is a `strASCII` string, to:

```
OAC_METADATA.json
```

This value is reserved. It is the only reserved `FileName` in the OAC management model, and an OAC shall not assign it to any other file. An upstream management controller shall use this name to locate the metadata file, and shall not rely on PDR ordering to locate it.

`FileName` is how the metadata file is recognised; it is not how it is opened. The same File Descriptor PDR carries a `FileIdentifier`, a `uint16` that DSP0251 defines as unique relative to the PLDM Terminus ID, and DSP0242 requires that value, rather than the name string, as the parameter to `DfOpen`, `DfGetFileAttribute`, and `DfSetFileAttribute`. An upstream management controller shall therefore match on `FileName` to find the record and then use the `FileIdentifier` from that same record to open the file. The OAC assigns the `FileIdentifier` of the metadata file; this specification fixes no value for it, and a controller shall not assume one.

The reason only the name is fixed, and not the identifier, is that a `FileName` is a property of the specification while a `FileIdentifier` is a property of a particular OAC's PDR repository. Fixing an identifier would constrain every OAC to the same numbering, which DSP0251 does not contemplate and which no OAC can guarantee against its other device files.

The OAC shall set the `FileCapabilities` bitfield16 so that no write and no modification of the metadata file is permitted: `FcWritesPermitted` and `ExWriteOpen` shall both be zero.

The OAC shall set `SuperiorDirectoryFileIdentifier` to `0xFFFF` on the metadata file's File Descriptor PDR, absent a directory, consistent with the treatment of the CID and SCD files.

An OAC shall associate a Device File State Sensor with the metadata file, on DSP0249 State Set 68, as it does for the CID and the SCD Definition.

---

## 7. Metadata JSON Document Structure

### 7.1 General

The OAC Metadata file is a single JSON object. The document root shall contain exactly two members: `"$schema"` and `"oac_metadata"`. The value associated with `"oac_metadata"` shall be a JSON object containing three members: `"oac_metadata_spec_revision"`, `"oac_base_spec_revision"`, and `"files"`.

The `"$schema"` member shall be present and shall be a string naming the JSON Schema document this metadata file is written against. Its purpose is to let an editor, a repository check, or any general-purpose JSON Schema validator find the schema without being told where to look. It plays no part in the validation sequence of Section 8.2 and an upstream management controller shall ignore it. The value shall name a specific published revision of the schema rather than a mutable branch, so that a document continues to validate against the schema it was authored for. The schema for this revision is published as `OAC-Metadata-v0.9.schema.json`.

The root key alone identifies the document, and `"$schema"` does not change that. This specification defines no separate file-type member, and an implementation shall not add one. A document carrying both a root key and a redundant type declaration admits the case in which the two disagree, and this specification would then have to arbitrate between them. `"$schema"` is not such a member: it names a validation document, not a document type, and a controller is forbidden from reading it at all.

`oac_base_spec_revision` is a declared exception to that reasoning rather than a contradiction of it. It does restate a value the CID also carries, and the two can therefore disagree — so Section 5.3 arbitrates the disagreement explicitly, naming the CID as governing. The field is kept despite the redundancy because the metadata file is read first, and a controller that must open the CID before it can learn the card's design generation cannot use that generation to decide how to read anything. A file-type member buys no equivalent ordering advantage, which is why it is prohibited and this is not.

A `"$comment"` member of type string is permitted within any object defined by this specification, including the root object. It is an authoring aid. An upstream management controller shall ignore it. A production metadata file is minified and would not normally carry one.

An upstream management controller shall ignore unrecognized keys wherever they appear in this document, at any level of nesting, and shall not treat their presence as an error. This rule is stated for every level deliberately: a rule written only for the root object would leave the behavior of a controller encountering a new member inside `files` or inside a file descriptor object unspecified, which is precisely the case this document's extensibility depends on.

### 7.2 oac_metadata Object

**Table 7.2-1: `oac_metadata` members**

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `oac_metadata_spec_revision` | string | Required | Pattern `^[0-9]+\.[0-9]+$` | Revision of this specification the document conforms to, as `major.minor`. See Section 5.2. |
| `oac_base_spec_revision` | string | Required | Pattern `^[0-9]+\.[0-9]+$` | OAC Base Specification revision the OAC was designed against. The same value the OAC declares in its CID. See Section 5.3. |
| `files` | object | Required | Exactly the three roles of Table 7.3-1; see Section 7.3 | The management files this OAC exposes, keyed by role. |

### 7.3 files Object

The `files` object maps a file role to a File Descriptor object. Each member key is a role.

**Table 7.3-1: File roles**

| Role | Required | Describes |
|------|----------|-----------|
| `cid` | Mandatory | The Connector Interface Definition, per OAC-CID-SPEC |
| `scdd` | Mandatory | The Slot Configuration Definition, per OAC-SCD-SPEC |
| `scda` | Mandatory | The Slot Configuration Assignment, per OAC-SCD-SPEC |

An OAC shall declare all three roles. A document omitting any of them is malformed, and an upstream management controller shall not energize the slot on it.

The `cid` role is mandatory because the CID is the artifact on which the energization decision is made, and an OAC that publishes no CID cannot be evaluated.

The `scdd` and `scda` roles are mandatory because an OAC presents a connector whose configuration the slot must be able to establish, and Slot Configuration Data is the only mechanism this model defines for establishing it. A card that declines to publish a Definition is not thereby simpler to integrate; it is a card whose configurable behavior the controller must either guess at or leave at whatever the card powers up with. This specification does not provide for that. The two roles are also halves of one exchange and could not be separated in any case: a Definition with no Assignment to write gives a controller nothing to do with the fields it describes, and an Assignment with no Definition gives it no field descriptors to compose one from.

This is not a demand that every OAC be extensively configurable. An OAC with little to configure publishes a small Definition — OAC-SCD-SPEC Section 7.3 requires at least one field descriptor — and the controller answers it with an Assignment that accepts the declared defaults. OAC-SCD-SPEC Section 9.3 states that such an Assignment may carry no members at all and is complete rather than absent. The exchange still happens, and that is the point: the controller learns what the card can be told, is told that the answer is "very little," and records a configuration both parties agree on. A missing Definition conveys none of that, and under the earlier model it was indistinguishable from a card that had failed to publish one.

The role set is closed. An OAC shall declare no role other than the three of Table 7.3-1, and a document carrying another key under `files` is malformed. This specification defines no vendor namespace and no other extension point here; a later revision may define further roles, and Section 5.2 governs how a controller treats one it does not recognize.

Role keys are case-sensitive and shall appear exactly as given.

### 7.4 File Descriptor Object

Each member of `files` is an object with the following members.

**Table 7.4-1: File Descriptor object members**

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `file_identifier` | integer | Required | 0 to 65535 inclusive | The `FileIdentifier` field of this file's DSP0251 File Descriptor PDR. This is the parameter `DfOpen` takes. |
| `file_name` | string | Required | Minimum length 1; fixed per Table 7.4-2 | The `FileName` field of that same File Descriptor PDR, as a `strASCII` string. |

The two members are snake_case renderings of the DSP0251 File Descriptor PDR fields `FileIdentifier` and `FileName`, and carry those values unchanged. The renaming is for consistency with the CID and SCD documents, which are snake_case throughout; it signifies no transformation of the values.

**Table 7.4-2: Fixed `file_name` values**

| Role | `file_name` |
|------|-------------|
| `cid` | `OAC_CID.json` |
| `scdd` | `OAC_SCDD.json` |
| `scda` | `OAC_SCDA.json` |

The `file_name` values remain fixed by specification. This may appear to contradict the purpose of the metadata file, and the distinction is worth stating. Before this specification, those names were the *discovery mechanism* — a controller had no other way to find the files. They are now descriptive: a controller locates each file by the `file_identifier` the metadata hands it, and the name is retained so that the three files remain identifiable in a PDR repository dump, in a firmware image, and to diagnostic tooling. Fixing them costs nothing, because all three roles are defined by OCP specifications that fix the names anyway.

`file_identifier` values shall be distinct across all roles within one metadata document. DSP0251 defines `FileIdentifier` as unique relative to the PLDM Terminus ID, so two roles sharing a value describe the same file and at most one of them can be correct. This is the defect with the worst failure mode in this document: a controller handed a duplicate identifier opens a file successfully, parses it successfully, and finds the wrong content, with no error raised anywhere in the transport. An OAC shall not publish such a document and a validator shall reject it.

`file_name` values shall likewise be distinct across all roles within one metadata document.

The value `OAC_METADATA.json` shall not appear as a `file_name` in any role. That name denotes the metadata file itself, per Section 6.3, and an entry carrying it would describe a file that is already open.

---

## 8. Metadata Retrieval and Validation

### 8.1 Retrieval Sequence

The upstream management controller shall perform the following sequence in Operational State O3, before asserting `OAC_PWR_EN`.

1. Locate the File Descriptor PDR whose `FileName` is `OAC_METADATA.json`, per Section 6.3.
2. Open the file using the `FileIdentifier` carried in that same PDR, specifying read access.
3. Retrieve and parse the metadata file.
4. Validate it per Section 8.2.
5. Resolve the `cid` role to a `file_identifier` and retrieve the CID using it. Evaluate slot energization eligibility per OAC-CID-SPEC Section 9.
6. If the OAC may not be energized, stop. The busbar is never energized and the remaining roles are not retrieved.
7. Resolve the `scdd` role, retrieve the SCD Definition, compose an Assignment, and write it to the file the `scda` role resolves to, per OAC-SCD-SPEC.
8. Assert `OAC_PWR_EN`.

The metadata file shall be retrieved before the CID. A controller shall not retrieve the CID by assuming a `FileName`, and an OAC shall not require it to.

Step 6 is unchanged from the previous model and remains the point at which an incompatible OAC is rejected. The metadata file introduces no new energization criterion; it changes only how the files on which that decision is made are located.

### 8.2 Validation Requirements

An upstream management controller shall verify the following before using the contents of a metadata document. A document failing any check shall be treated as malformed, and the slot shall not be energized.

1. The document is syntactically valid JSON per ECMA-404 and is encoded in UTF-8 with no byte order mark.
2. The root key is `oac_metadata`.
3. `oac_metadata_spec_revision` is present, matches the pattern `^[0-9]+\.[0-9]+$`, and declares a `major` component the controller implements, per Section 5.2.
4. `oac_base_spec_revision` is present and matches the pattern `^[0-9]+\.[0-9]+$`.
5. `files` is present and declares all three roles of Table 7.3-1.
6. Every declared role carries both `file_identifier` and `file_name`.
7. Every `file_identifier` is in the range 0 to 65535 inclusive.
8. No two roles share a `file_identifier`.
9. No two roles share a `file_name`.
10. No role carries the reserved `file_name` `OAC_METADATA.json`.
11. Every `file_name` matches Table 7.4-2.

Check 5 is the whole of the role-presence rule as of this revision. A controller shall not accept a document declaring `cid` alone, nor one declaring `cid` with only one of the two SCD roles.

Check 5 concerns only the roles this specification defines. A role key the controller does not recognize is not a failure of check 5 and shall not be treated as one; per Section 5.2 the controller ignores it and validates the roles it does recognize. The distinction matters because the two cases look alike in a conformance tool and are opposite in consequence: a missing `scdd` is a card the controller cannot configure, and an unfamiliar role is a card built to a revision the controller has not caught up with.

Check 4 is a presence and syntax check only. A controller shall not extend it into a comparison against a list of revisions it implements, and shall not fail a document whose `oac_base_spec_revision` it does not recognize; per Section 5.3 the compatibility decision is made on the CID.

A controller shall additionally verify, as it resolves each role, that a File Descriptor PDR exists carrying the `file_identifier` the metadata declared. A role naming an identifier the PDR repository does not contain is a malformed document, not a missing file.

### 8.3 Failure Handling

If the metadata file cannot be located, cannot be retrieved within the retrieval timeout defined for the CID in OAC-CID-SPEC Section 9.4, or fails any check of Section 8.2, the upstream management controller shall not assert `OAC_PWR_EN`.

The failure direction is deliberate. The metadata file is the only path to the CID, and the CID is what establishes that the slot can supply the card. A controller that cannot read the metadata file does not know what it is holding, and energizing a slot on that basis is exactly the outcome the OAC management model exists to prevent.

An upstream management controller shall not fall back to matching a `FileName` of `OAC_CID.json` when metadata retrieval fails. Such a fallback would reintroduce the assumption this specification removes, and would energize a slot on data obtained by a path the OAC did not advertise.

---

## 9. Compliance

### 9.1 OAC Implementation Requirements

| Requirement | Status | Section |
|-------------|--------|---------|
| Publish an OAC Metadata file as a PLDM file retrievable per DSP0242 | Mandatory | 6.1 |
| Serve the metadata file in Operational State O3 without primary power | Mandatory | 6.1 |
| Generate a deterministic metadata file for a given firmware configuration | Mandatory | 6.1 |
| Reject writes to the metadata file | Mandatory | 6.1 |
| Encode the metadata file in UTF-8 per ECMA-404 with no byte order mark | Mandatory | 6.2 |
| Set `FileName` to `OAC_METADATA.json` on the metadata File Descriptor PDR | Mandatory | 6.3 |
| Assign `OAC_METADATA.json` to no other file | Mandatory | 6.3 |
| Set `FcWritesPermitted` and `ExWriteOpen` to zero on the metadata File Descriptor PDR | Mandatory | 6.3 |
| Set `FileMaximumSize` to the exact transferred size of the metadata file being served | Mandatory | 6.1 |
| Set `SuperiorDirectoryFileIdentifier` to `0xFFFF`, absent a directory | Mandatory | 6.3 |
| Associate a Device File State Sensor on DSP0249 State Set 68 with the metadata file | Mandatory | 6.3 |
| Use `oac_metadata` as the root key | Mandatory | 7.1 |
| Declare `$schema` at the document root | Mandatory | 7.1 |
| Declare `oac_metadata_spec_revision`, `oac_base_spec_revision`, and `files` | Mandatory | 7.2 |
| Declare the same `oac_base_spec_revision` in the metadata file as in the CID | Mandatory | 5.3 |
| Declare the `cid`, `scdd`, and `scda` roles | Mandatory | 7.3 |
| Declare no role other than the three of Table 7.3-1 | Mandatory | 7.3 |
| Use the `file_name` values of Table 7.4-2 | Mandatory | 7.4 |
| Assign distinct `file_identifier` values across roles | Mandatory | 7.4 |
| Assign distinct `file_name` values across roles | Mandatory | 7.4 |
| Omit `OAC_METADATA.json` from every role's `file_name` | Mandatory | 7.4 |
| Publish the metadata file in minified format | Recommended | 6.2 |
| Store the metadata file in persistent, non-volatile storage | Recommended | 6.1 |

### 9.2 Upstream Management Controller Requirements

| Requirement | Status | Section |
|-------------|--------|---------|
| Locate the metadata file by the `FileName` `OAC_METADATA.json` | Mandatory | 6.3 |
| Open the metadata file using the `FileIdentifier` from its File Descriptor PDR | Mandatory | 6.3 |
| Retrieve the metadata file before the CID | Mandatory | 8.1 |
| Resolve the CID and SCD files through the metadata file rather than by assuming a `FileName` | Mandatory | 8.1 |
| Accept a document whose `oac_metadata_spec_revision` major component the controller implements | Mandatory | 5.2 |
| Reject a document whose `oac_metadata_spec_revision` major component the controller does not implement | Mandatory | 5.2 |
| Ignore the `$schema` member | Mandatory | 7.1 |
| Refrain from withholding `OAC_PWR_EN` on the basis of `oac_base_spec_revision` alone | Mandatory | 5.3 |
| Treat the CID's `oac_base_spec_revision` as governing where the two documents disagree | Mandatory | 5.3 |
| Ignore unrecognized file roles | Mandatory | 5.1, 5.2 |
| Ignore unrecognized keys at any level of nesting | Mandatory | 7.1 |
| Ignore `$comment` members | Mandatory | 7.1 |
| Perform every check of Section 8.2 before using the document | Mandatory | 8.2 |
| Treat a `file_identifier` with no corresponding File Descriptor PDR as a malformed document | Mandatory | 8.2 |
| Withhold `OAC_PWR_EN` when metadata retrieval or validation fails | Mandatory | 8.3 |
| Treat a document omitting any role of Table 7.3-1 as malformed | Mandatory | 7.3, 8.2 |
| Refrain from falling back to a `FileName` match when metadata retrieval fails | Mandatory | 8.3 |
| Accept either expanded or minified JSON | Mandatory | 6.2 |

---

## Annex A (informative) -- Example OAC Metadata Document

One example accompanies this specification in `../examples/`. It is pretty-printed for readability; a production metadata file is minified.

| File | Illustrates |
|------|-------------|
| `OAC-METADATA-0.9-ExampleA-Minimal.json` | The conformant document. All three roles, distinct identifiers, fixed names. |

There is one example because the role set is closed and all three roles are mandatory, so every conformant metadata document has this shape. What varies between one card's metadata file and another's is three `file_identifier` values, and nothing else.

A template for authoring is provided at `../templates/OAC-METADATA-TEMPLATE.json`, and the JSON Schema at `../OAC-Metadata-v0.9.schema.json`. The schema expresses the structural rules of Section 7; the rules of Section 8.2 that JSON Schema cannot express — identifier uniqueness, name uniqueness, the reserved-name prohibition, and the fixed names of Table 7.4-2 — are implemented in `../tools/validate-metadata.py`.

### A.1 Conformant document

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

---

## Annex B (informative) -- PLDM Protocol Field Value Reference

The PLDM field values an OAC sets on the records describing the OAC Metadata file are collected in the OAC PDR Reference, published at [`management/pdr/`](../../pdr/) in the OAC repository. That document carries the File Descriptor PDR for the metadata file, the Entity Association PDRs that place it and the other management files under the OAC, and the sensor PDRs associated with each, in one place and in a single record-by-record format. Each constrained value is traced there back to the clause of this specification, OAC-CID-SPEC, or OAC-SCD-SPEC that constrains it.

The normative requirements themselves remain in this document, not in the PDR Reference, which is informative throughout. Section 6.3 fixes the `FileClassification`, the reserved `FileName`, the `FileCapabilities` bits, and `SuperiorDirectoryFileIdentifier`, and requires the Device File State Sensor; Section 6.1 fixes the access path, the Fixed Length File characteristic, and the `FileMaximumSize` rule. Where the PDR Reference and this specification differ, this specification governs.

---

**End of Specification**
