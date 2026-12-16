# OCP Open Adapter Card — Platform Descriptor Record Reference

**Document Status:** Informative reference
**Companion Specification Revision:** 0.9 (Draft)
**Applies to:** OAC Metadata, CID, SCD Definition, and SCD Assignment

---

## 1. Scope and Status

This document collects every Platform Descriptor Record an OAC publishes in support of the four OAC management files: the **OAC Metadata file**, the **Connector Interface Definition (CID)**, the **SCD Definition (SCDD)**, and the **SCD Assignment (SCDA)**. It presents them record by record, in the style of DSP2061 Chapter 6, so that an implementer can work from a single list rather than from three annexes in three documents.

**This document is informative.** It states no requirement of its own. Every record field shown here is required, permitted, or recommended by one of the three companion specifications, and Section 11 gives the governing clause for each. Where this document and a companion specification differ, **the companion specification governs**, and the difference is a defect in this document.

The companion specifications are:

| Short name | Document |
|------------|----------|
| OAC-METADATA-SPEC | OCP, "OAC Metadata Specification," Version 0.9 |
| OAC-CID-SPEC | OCP, "OAC Connector Interface Definition (CID) Specification," Version 0.9 |
| OAC-SCD-SPEC | OCP, "OAC Slot Configuration Data (SCD) Specification," Version 0.9 |

---

## 2. Normative Basis

The records below are defined by the following DMTF specifications. This document reproduces no byte offsets and no field widths; consult the DMTF documents for those.

| Reference | Document |
|-----------|----------|
| DSP0236 | DMTF, "Management Component Transport Protocol (MCTP) Base Specification" |
| DSP0240 | DMTF, "PLDM Base Specification," Version 1.2 |
| DSP0241 | DMTF, "PLDM over MCTP Binding Specification," Version 1.0 |
| DSP0242 | DMTF, "PLDM for File Transfer Specification" |
| DSP0248 | DMTF, "PLDM for Platform Monitoring and Control Specification," Version 1.4.0 |
| DSP0249 | DMTF, "PLDM State Set Specification," Version 1.4.0 |
| DSP0251 | DMTF, "PLDM Platform Descriptor Record (PDR) Specification," Version 1.0.0 |
| DSP0257 | DMTF, "PLDM for FRU Data Specification," Version 2.0 |
| DSP2061 | DMTF, "PLDM for Accelerator Cards White Paper" — the record-by-record presentation style used here |

### Which document defines what

PDR definitions were carried in DSP0248 through version 1.3.1, and DMTF relocated them into DSP0251 at DSP0248 version 1.4.0. Across this repository:

- **DSP0251** is cited for every PDR record format and field — the File Descriptor PDR, the Entity Association PDR, the Numeric Sensor PDR, and the State Sensor PDR.
- **DSP0248** is cited for PLDM monitoring and control *behavior* — reading a sensor, setting an effecter, and the command set that does so.
- **DSP0242** is cited for the file transfer commands and for the sensor requirements that attach to a file characteristic.
- **DSP0249** is cited for entity type codes and state set contents.

An implementation working from DSP0248 1.3.1 will find the same record definitions there.

---

## 3. Reading This Document

Values in the tables below carry one of three markers, following the convention of the contributed reference material this document is built from:

| Marker | Meaning |
|--------|---------|
| `*` | An example. The implementation chooses the value, subject only to the uniqueness rules of Section 10. |
| `†` | The implementation chooses the value, but having chosen it once it must repeat it here. The table says which earlier record fixes it. |
| `~` | An example size. Real values vary by implementation and by the content actually served. |

A value carrying no marker is fixed by a companion specification or by a DMTF specification and is not an implementation choice.

The example record handles, sensor IDs, container IDs, and entity instance numbers used throughout are internally consistent, so the whole set can be read as one plausible implementation. **None of them is normative.** Record handles in particular need be neither contiguous nor ordered, and an upstream management controller shall not assume any ordering of the PDR repository. The example handles here happen to be both contiguous and ordered, which makes this document easier to read and is not a pattern to copy.

---

## 4. The Record Set at a Glance

```text
OAC (EntityType 68, Add-In Card, Instance 1, Container 0)
│
├── Entity Association PDR 1601*  — logical containment, 4 contained files  ══╗
│                                                                             ║
└── Entity Association PDR 1600*  — physical containment, 4 contained files   ║
    │                                                                         ║
    ├─> OAC_METADATA.json — File Descriptor PDR 1602*  <<═════════════════════╣
    │   ├── Numeric Sensor PDR 1603*      — metadata size                     ║
    │   └── State Sensor PDR 1604*        — metadata file state               ║
    │                                                                         ║
    ├─> OAC_CID.json      — File Descriptor PDR 1605*  <<═════════════════════╣
    │   ├── Numeric Sensor PDR 1606*      — CID size                          ║
    │   └── State Sensor PDR 1607*        — CID file state                    ║
    │                                                                         ║
    ├─> OAC_SCDD.json     — File Descriptor PDR 1608*  <<═════════════════════╣
    │   ├── Numeric Sensor PDR 1609*      — SCDD size                         ║
    │   └── State Sensor PDR 1610*        — SCDD file state                   ║
    │                                                                         ║
    └─> OAC_SCDA.json     — File Descriptor PDR 1611*  <<═════════════════════╝
        ├── Numeric Sensor PDR 1612*      — SCDA size
        ├── State Sensor PDR 1613*        — SCDA file state
        └── State Sensor PDR 1614*        — SCDA acceptance

Legend
  ─>     Physical containment — the OAC carries four files
  ══     Logical containment  — the same four files are the OAC management file set
```

Short paragraph here describing the diagram...

Every record in this document carries the same `PLDMTerminusHandle` value (the example value is "1"). They are all published by the same terminus — the OAC's management controller.

---

## 5. The Entity Model

The parent entity of all four files is the OAC itself, modeled as an **Add-In Card**, which DSP0249 assigns `EntityType` 68. This matches the model DSP2061 uses for an accelerator card. The four files are contained within it, each an entity of type 9, **PLDM Device File**.

Two Entity Association PDRs express two different relationships:

- The **physical** association (Section 5.1) says the OAC *carries* four files. Association Type 0, Physical-to-Physical Containment.
- The **logical** association (Section 5.2) says those same four files are the OAC's **management file set**. Association Type 1, Logical Containment.

Both are children of the OAC entity, and both name the same four files. The physical association PDR describes where the bytes live, while the logical association PDR describes purpose of the four files: the discovery and configuration of the OAC.

All PDRs describing the OAC entity file use the same values for:
    - `EntityType` - 68: required by the DSP0249 specification for "Add-In Card"
    - `EntityInstanceNumber` - the value "1" is used in these examples. The value must be consistent across all PDRs
    - `ContainerID` - "0" indicating that the OAC is contained by the SYSTEM (per DSP0248)

### 5.1 Entity Association PDR — OAC Files

This PDR asserts that the OAC contains the bytes that make up the metadata file, the CID, the Definition, and the Assignment. This entity association PDR may also contain physical elements such as an Accelerator, NIC, or memory as shown in DSP2061 v1.0.1 section 5.4.2. Alternatively, the OAC Files and physical elements may be in two separate entity association PDRs that are linked together as defined in DSP0248 v1.4.0 section 13.3.

The contained files are described by their `EntityType`, `EntityInstanceNumber`, and a `ContainerID`. Across this entire document, the `ContainerID` value "100" has been selected as an example, and the value must be consistent across all PDRs.

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1600* | |
| `PDRType` | 15 | Entity Association PDR |
| `ContainerID` | 100* | |
| `AssociationType` | 0 | Physical-to-Physical Containment |
| `ContainerEntityType` | 68 | Add-In Card |
| `ContainerEntityInstanceNumber` | 1* | |
| `ContainerEntityContainerID` | 0 | SYSTEM |
| `ContainedEntityCount` | 4 | CID + SCDD + SCDA + Metadata |
| `ContainedEntityType[1]` | 9 | PLDM Device File (CID) |
| `ContainedEntityInstanceNumber[1]` | 1* | See Section 6.1 |
| `ContainedEntityContainerID[1]` | 100† | |
| `ContainedEntityType[2]` | 9 | PLDM Device File (SCDD) |
| `ContainedEntityInstanceNumber[2]` | 2* | See Section 7.1 |
| `ContainedEntityContainerID[2]` | 100† | |
| `ContainedEntityType[3]` | 9 | PLDM Device File |
| `ContainedEntityInstanceNumber[3]` | 3* | See Section 8.1 |
| `ContainedEntityContainerID[3]` | 100† | |
| `ContainedEntityType[4]` | 9 | PLDM Device File |
| `ContainedEntityInstanceNumber[4]` | 4* | See Section 5.1 |
| `ContainedEntityContainerID[4]` | 100† | |

### 5.2 Entity Association PDR — OAC Management File Set

This PDR asserts that the metadata file, the CID, the Definition, and the Assignment together form the OAC's management file set. The container entity is the OAC itself, the same entity that contains them physically in Section 5.1; because that physical containment is the primary one, the contained entities keep the container ID they were given there.

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1601* | |
| `PDRType` | 15 | Entity Association PDR |
| `ContainerID` | 101* | A second container, distinct from the physical one of Section 5.1. Only ever contains the four OAC files. |
| `AssociationType` | 1 | Logical Containment |
| `ContainerEntityType` | 68 | Add-In Card, per DSP0249 — the OAC, the same container entity as Section 5.1 |
| `ContainerEntityInstanceNumber` | 1† | Section 5.1, `ContainerEntityInstanceNumber` |
| `ContainerEntityContainerID` | 0 | SYSTEM |
| `ContainedEntityCount` | 4 | Metadata + CID + SCDD + SCDA |
| `ContainedEntityType[1]` | 9 | PLDM Device File — the OAC Metadata file |
| `ContainedEntityInstanceNumber[1]` | 4† | Section 5.1, `ContainedEntityInstanceNumber[4]` |
| `ContainedEntityContainerID[1]` | 100† | Section 5.1, `ContainerID` |
| `ContainedEntityType[2]` | 9 | PLDM Device File — the CID |
| `ContainedEntityInstanceNumber[2]` | 1† | Section 5.1, `ContainedEntityInstanceNumber[1]` |
| `ContainedEntityContainerID[2]` | 100† | Section 5.1, `ContainerID` |
| `ContainedEntityType[3]` | 9 | PLDM Device File — the SCD Definition |
| `ContainedEntityInstanceNumber[3]` | 2† | Section 5.1, `ContainedEntityInstanceNumber[2]` |
| `ContainedEntityContainerID[3]` | 100† | Section 5.1, `ContainerID` |
| `ContainedEntityType[4]` | 9 | PLDM Device File — the SCD Assignment |
| `ContainedEntityInstanceNumber[4]` | 3† | Section 5.1, `ContainedEntityInstanceNumber[3]` |
| `ContainedEntityContainerID[4]` | 100† | Section 5.1, `ContainerID` |

---

## 6. OAC Metadata File Records

An upstream management controller locates the File Descriptor PDR whose `FileName` is `OAC_METADATA.json`, then opens the file with the `FileIdentifier` from that same record. This file shall have a `FileClassification` of `MetaDataFile`.

All PDRs describing the Metadata file use the same values for:
    - `EntityType` - 9: required by the DSP0249 specification for "PLDM Device File"
    - `EntityInstanceNumber` - the value "4" is used in these examples. The value must be consistent across all PDRs
    - `ContainerID` - as selected in Section 5.1

### 6.1 OAC Metadata File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1602* | |
| `PDRType` | 30 | File Descriptor PDR |
| `PLDMTerminusHandle` | 1* |  |
| `FileIdentifier` | 6* | |
| `FileName` | `OAC_METADATA.json` | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 4† | |
| `ContainerID` | 100† | |
| `FileMaximumSize` | 256~ | The **exact** transferred size of the metadata file being served, not a padded upper bound. |
| `FileClassification` | 11 | `MetaDataFile` |
| `FileCapabilities` | `FcWritesPermitted` = 0, `ExWriteOpen` = 0 | |

### 6.2 OAC Metadata File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1603* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 607* | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 4† | |
| `ContainerID` | 100† | |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |

### 6.3 OAC Metadata Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1604* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 608* | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 4† | |
| `ContainerID` | 100† | |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2] | 1 — File has Not Changed; 2 — File is Updated |

---

## 7. CID Records

All PDRs describing the CID file use the same values for:
    - `EntityType` - 9: required by the DSP0249 specification for "PLDM Device File"
    - `EntityInstanceNumber` - the value "1" is used in these examples. The value must be consistent across all PDRs
    - `ContainerID` - as selected in Section 5.1

### 7.1 CID File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1605* | |
| `PDRType` | 30 | File Descriptor PDR |
| `PLDMTerminusHandle` | 1† | |
| `FileIdentifier` | 3* | |
| `FileName` | `OAC_CID.json` | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 1† | |
| `ContainerID` | 100† | |
| `FileMaximumSize` | 2048~ | The **exact** transferred size of the CID being served. |
| `FileClassification` | 7 | `FRUDataFile` |
| `FileCapabilities` | `FcWritesPermitted` = 0, `ExWriteOpen` = 0 | |

### 7.2 CID File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1606* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 600* | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 1† | |
| `ContainerID` | 100† | |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |

### 7.3 CID Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1607* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 601* | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 1† | |
| `ContainerID` | 100† | |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2] | 1 — File has Not Changed; 2 — File is Updated |

---

## 8. SCD Definition Records

All PDRs describing the SCDD file use the same values for:
    - `EntityType` - 9: required by the DSP0249 specification for "PLDM Device File"
    - `EntityInstanceNumber` - the value "2" is used in these examples. The value must be consistent across all PDRs
    - `ContainerID` - as selected in Section 5.1

### 8.2 SCD Definition File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1608* | |
| `PDRType` | 30 | File Descriptor PDR |
| `PLDMTerminusHandle` | 1† | |
| `FileIdentifier` | 4* | |
| `FileName` | `OAC_SCDD.json` | |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 2† | |
| `ContainerID` | 100† | |
| `FileMaximumSize` | 1024~ | The **exact** transferred size of the Definition being served. |
| `FileClassification` | `0xFE` | `OtherFile` |
| `FileCapabilities` | `FcWritesPermitted` = 0, `ExWriteOpen` = 0 |  |

### 8.3 SCD Definition File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1609* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 602* | |
| `EntityType` | 9 | |
| `EntityInstanceNumber` | 2† | |
| `ContainerID` | 100† | |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |

### 8.4 SCD Definition Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1610* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 603* | |
| `EntityType` | 9 |  |
| `EntityInstanceNumber` | 2† | |
| `ContainerID` | 100† | |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2] | 1 — File has Not Changed; 2 — File is Updated. |

---

## 9. SCD Assignment Records

All PDRs describing the SCDA file use the same values for:
    - `EntityType` - 9: required by the DSP0249 specification for "PLDM Device File"
    - `EntityInstanceNumber` - the value "3" is used in these examples. The value must be consistent across all PDRs
    - `ContainerID` - as selected in Section 5.1

Unlike the other three files, the SCDA file is writeable.

### 9.1 SCD Assignment File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1611* | |
| `PDRType` | 30 | File Descriptor PDR |
| `PLDMTerminusHandle` | 1† | |
| `FileIdentifier` | 5* | A `uint16`, distinct from the Definition's. Obtained from the metadata file's `scda` role. |
| `FileName` | `OAC_SCDA.json` | Fixed by OAC-SCD-SPEC Section 8.1, and assigned to no other file. |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 3† | |
| `ContainerID` | 100† |  |
| `FileMaximumSize` | 1024~ | An upper bound on the size of data that may be written to the SCDA |
| `FileClassification` | `0xFE` | `OtherFile` |
| `FileCapabilities` | `FcWritesPermitted` = 1, `ExWriteOpen` = 1, `ExReadOpen` = 0, `FileModify` = 1, `DataType` = 0, `Read Pushed` = 1 |  |

The capability bits are not a free choice, and OAC-SCD-SPEC Section 8.1 fixes each of them for a reason:

- `FcWritesPermitted` = 1 and `ExWriteOpen` = 1 are what admit an exclusive open for write.
- `FileModify` = 1 declares updates random rather than append-only, because a re-negotiated Assignment is written again at offset zero rather than appended to its predecessor.
- `DataType` = 0 declares a regular file rather than a streaming FIFO.
- `Read Pushed` = 1 completes the combination that obliges the OAC to support the write command. An OAC advertising less would not be obliged to accept the transfer at all.
- `ExReadOpen` = 0 because the OAC is not required to serve the Assignment back.

Advertised capability describes what the transfer mechanism permits. It does not oblige the OAC to retain or serve back an Assignment it has accepted; OAC-SCD-SPEC Section 8.1 governs that question, and the SCDA Acceptance State Sensor is what replaces reading the Assignment back.

### 9.3 SCD Assignment File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1612* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 604* | |
| `EntityType` | 9 | |
| `EntityInstanceNumber` | 3† | |
| `ContainerID` | 100† | |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |
| Thresholds | `FatalHigh` should equal `FileMaximumSize` |  |

### 9.4 SCD Assignment Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1613* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 605* | |
| `EntityType` | 9 | |
| `EntityInstanceNumber` | 3† |  |
| `ContainerID` | 100† |  |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2], optionally 3 | 1 — File has Not Changed; 2 — File is Updated; 3 — File is at Maximum Size |

### 9.5 SCDA Acceptance State Sensor PDR

This sensor carries the configuration outcome. The upstream management controller reads this sensor, and ensures it reports a Valid configuration (state 1), before asserting `OAC_PWR_EN`.

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1614* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | |
| `SensorID` | 606* | |
| `EntityType` | 9 |  |
| `EntityInstanceNumber` | 3† | |
| `ContainerID` | 100† |  |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 15 | Configuration State, per DSP0249 |
| `PossibleStates` | [1, 2, 3, 4] | Ssee the state table below. |

| State | DSP0249 name | Meaning for the SCD Assignment |
|-------|--------------|-------------------------------|
| 1 | Valid Configuration | An Assignment is in force and complete: every field *in effect* that the Definition marked `required` carries an assigned value, and no field in effect is holding a sentinel value. A field is in effect when it carries no `applies_when` or its predicate is satisfied, per OAC-SCD-SPEC Section 7.9. **The only state on which the upstream management controller asserts `OAC_PWR_EN`.** |
| 2 | Invalid Configuration | The Assignment was rejected. The sequence stops. |
| 3 | Not Configured | **The post-reset default.** No Assignment has been accepted or rejected: the OAC is either awaiting one or still validating one it has received, and the sensor does not distinguish the two. The one reset that does not reach this state is the one that restores a retained Assignment, per OAC-SCD-SPEC Section 11.5.5. |
| 4 | Missing Configuration | **Not a valid configuration.** The Assignment was not rejected, but it omitted a field in effect that the Definition marked `required` and the OAC applied that field's default. The same state is reported where the OAC holds a sentinel value on a field in effect, which under a conformant Definition is the same condition and under a non-conformant one is the `optional`-classified sentinel that OAC-SCD-SPEC Section 7.6 rule 3 forbids. The upstream management controller shall not assert `OAC_PWR_EN` on this reading; it supplies the omitted field and writes a replacement Assignment, which the OAC takes at any point before the latch while it remains in O3. Where the cause is a non-conformant Definition there is no field to supply and the controller terminates instead. |

---

## 10. Open Items

The `FileCapabilities` bits that no companion specification fixes — `FileTrunc`, `DataVolatility`, `FcZeroLengthPermitted`, and `Read Polled` — are flagged for OCP OAC workstream resolution. The specifications constrain only the bits the transfer path depends on.

DMTF attaches configuration rules to several of the remainder, notably that at least one of `Read Polled` and `Read Pushed` shall be set, and that `ExReadOpen` shall be permitted wherever `FcZeroLengthPermitted` is. The workstream should settle the full pattern for all four files and record it here, and should check the bit names it adopts against the edition of the DMTF file transfer specification current at that time — these bits have not always been named identically across the DMTF specifications that reference them. This document uses the DSP0251 names throughout.

A second open item is the `FileClassification` value used for the two SCD files. `OtherFile` is the correct classification among those DMTF currently defines, but it says only what the files are *not*. A classification naming configuration content would be more useful, and the workstream may wish to raise one with DMTF.

A third open item is the CID's `SuperiorDirectoryFileIdentifier`. OAC-METADATA-SPEC Section 6.3 and OAC-SCD-SPEC Section 6.3 each require `0xFFFF` on their own files' File Descriptor PDRs, absent a directory; OAC-CID-SPEC is silent. Nothing turns on the silence today, because the OAC management files are a flat set and no specification provides for a directory, but the four files should be stated alike. The workstream should close the gap in OAC-CID-SPEC Section 6.3.

---

## 11. Divergences From the Contributed Reference Material

This document was built from a contributed DSP2061-style representation of the OAC file PDRs. That material supplied the two Entity Association PDRs, the record-by-record presentation, and the example values used throughout, none of which appears in any companion specification. Where it differed from a published specification, the specification was followed. Two further differences — the shape of the logical association record, and the example handle assignment — are a workstream modeling decision and an editorial one rather than specification conflicts, and their rows say so. The differences are listed here so that a reader holding the contributed material can reconcile the two.

| Field | Contributed material | This document | Why |
|-------|---------------------|---------------|-----|
| `FileName`, all four files | `CID.json`, `SCDD.json`, `SCDA.json`, `OAC-Metadata.json`, marked as implementation-chosen | `OAC_CID.json`, `OAC_SCDD.json`, `OAC_SCDA.json`, `OAC_METADATA.json`, fixed | All four names are fixed by a companion specification and are not implementation choices. `OAC_METADATA.json` in particular is reserved, and discovery of the entire management model depends on it. |
| CID device file state, `PossibleStates` | [1] | [1, 2] | OAC-CID-SPEC Section 6.3 requires state 2 so that a firmware update that replaces the CID is visible. A sensor that can only ever report *Not Changed* would carry no information. |
| SCD Definition device file state, `PossibleStates` | [1] | [1, 2] | OAC-SCD-SPEC Table 6.3-1, same reasoning. |
| Metadata device file state, `PossibleStates` | [1] | [1, 2] | Consistency with the other two fixed-length files; the metadata file is likewise replaced by firmware update. |
| SCDA device file state, `PossibleStates` | [1, 2, 3, 5] | [1, 2], optionally 3 | OAC-SCD-SPEC Table 8.1-1 prohibits states 4 and 5. An oversize Assignment is rejected rather than truncated, so state 5 cannot arise. |
| SCDA `FileCapabilities` | A single bit named for a draft capability | Six bits named and fixed individually | OAC-SCD-SPEC Section 8.1 fixes `FcWritesPermitted`, `ExWriteOpen`, `ExReadOpen`, `FileModify`, `DataType`, and `Read Pushed`. The contributed material used a bit name from an unpublished draft, which this repository does not cite. |
| CID, SCDD, metadata `FileCapabilities` | `0` | Named bits set to zero | Equivalent for the bits the specifications fix, but the specifications do not fix the whole field; see Section 12. |
| SCDA acceptance state 4 | *Written SCDA is malformed and cannot be understood* | *Not a valid configuration; a field in effect is unassigned* | OAC-SCD-SPEC Section 11.4 and Table 11.4-1 govern. A malformed Assignment is rejected and reports state 2; state 4 reports a document that was not rejected but that left a field in effect unassigned — either a defaulted `required` field or a held sentinel. Neither state permits energization, and this is the most consequential of the divergences: a controller implementing the contributed reading would treat as a hard failure a condition that is usually recoverable by writing a replacement Assignment. |
| Metadata size sensor | Shown alongside the required records | Marked recommended | OAC-METADATA-SPEC requires only the state sensor on the metadata file. |
| `FileMaximumSize` | Example sizes, marked as examples | Same examples, with the fixed-length rule stated | For the three fixed-length files the field is the exact transferred size rather than an upper bound. Only the Assignment's is a true maximum. |
| Entity Association PDR note | Cites DSP0248 for the Linked Entity Association PDR relationship | Cites DSP0251 | PDR definitions moved to DSP0251 at DSP0248 1.4.0. |
| Logical association record | Container entity is the metadata file (`EntityType` 9, instance 4, container 100); `ContainedEntityCount` 3; headed *Entity Association PDR for OAC File Metadata* and drawn as *Metadata Description* | Container entity is the OAC (`EntityType` 68, instance 1, container 0); `ContainedEntityCount` 4, the metadata file among them; titled *OAC Management File Set* | An OCP OAC workstream modeling decision, not a specification conflict — neither association record is required by any companion specification. The contributed record restated in the repository what the metadata file already states in its own content, and placed the association beneath one of the files it ranks alongside. Recast, the record says what only the repository can say: which of the OAC's contained entities are its management files. The physical association of Section 5.1 is unchanged, and so is every File Descriptor and sensor PDR. |
| Example record handles | 1600 physical association; 1601–1603 CID; 1604–1606 Definition; 1607–1610 Assignment; 1611–1614 metadata, the logical association among them at 1612 | 1600 physical association, 1601 logical association, then 1602–1604 metadata, 1605–1607 CID, 1608–1610 Definition, 1611–1614 Assignment | Readability only. The contributed material numbered the files in the order it presented them, which put the metadata file last; this document presents the files in retrieval order and numbers them to match, so that a reader moving through Sections 5 through 9 meets ascending handles. Handles are implementation-chosen in both documents and nothing depends on either assignment — see Section 3 and the note following the Section 4 diagram. Every other field of every record is unaffected. |

---

## 12. Revision History

| Revision | Date | Change |
|----------|------|--------|
| 0.9 | 2026-12-01 | Initial publication. Consolidates the PLDM protocol field value references formerly carried in OAC-CID-SPEC Annex B, OAC-SCD-SPEC Annex C, and OAC-METADATA-SPEC Annex B, and adds the two Entity Association PDRs. |
| 0.9 | 2026-12-02 | Tracks OAC-SCD-SPEC workstream review revision 6. The SCDA Acceptance State Sensor's state 1 and state 4 rows in Section 9.5 each name both of their conditions and carry the "in effect" qualifier of OAC-SCD-SPEC Section 7.9; the Section 13 divergence row restates what the reference diverges to. No record, handle, sensor identifier, or field value changes. |
| 0.9 | 2026-12-02 | Tracks OAC-SCD-SPEC workstream review revision 7, which withdrew rejection reporting from that specification. Section 9.4's note on why *Wrapped* and *Truncated* cannot arise, and Section 9.5's note on how state 4 is misread, each drop a citation of a rejection code and state the outcome alone. No PDR field value carried a rejection code, and no record, handle, sensor identifier, or field value changes. |
| 0.9 | 2026-12-03 | Tracks OAC-SCD-SPEC workstream review revision 8. The SCDA Acceptance State Sensor's state 3 row in Section 9.5 is restated: state 3 covers an Assignment still being validated as well as one not yet written, and the post-reset default carries one exception, the reset that restores a retained Assignment under OAC-SCD-SPEC Section 11.5.5. No record, handle, sensor identifier, or field value changes, and no divergence is added. |
| 0.9 | 2026-12-11 | Two changes. **The logical containment Entity Association PDR is recast:** its container entity is now the OAC rather than the metadata file, placing it alongside the physical association of Section 5.1 as a second child of the OAC entity, and it names all four management files rather than three. Section 5.2 is retitled *OAC Management File Set*, and Sections 4 and 5 follow. **The example record handles are renumbered** into the order the document presents them — 1600 and 1601 for the two associations, then 1602–1604 metadata, 1605–1607 CID, 1608–1610 Definition, 1611–1614 Assignment. Section 13 gains a row for each change. Handles are implementation-chosen and nothing depends on their values; no record is added or removed, no sensor identifier, entity instance number, or other field value changes, and the total is still fifteen. |

---

**End of Reference**
