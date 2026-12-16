# OCP Open Adapter Card — Platform Descriptor Record Reference

**Document Status:** Informative reference
**Companion Specification Revision:** 0.9 (Draft)
**Applies to:** OAC Metadata, CID, SCD Definition, and SCD Assignment

---

## 1. Scope and Status

This document collects, in one place, every Platform Descriptor Record an OAC publishes in support of the four OAC management files: the **OAC Metadata file**, the **Connector Interface Definition (CID)**, the **SCD Definition (SCDD)**, and the **SCD Assignment (SCDA)**. It presents them record by record, in the style of DSP2061 Chapter 6, so that an implementer can work from a single list rather than from three annexes in three documents.

**This document is informative.** It states no requirement of its own. Every record field shown here is required, permitted, or recommended by one of the three companion specifications, and Section 11 gives the governing clause for each. Where this document and a companion specification differ, **the companion specification governs**, and the difference is a defect in this document.

The companion specifications are:

| Short name | Document |
|------------|----------|
| OAC-METADATA-SPEC | OCP, "OAC Metadata Specification," Version 0.9 |
| OAC-CID-SPEC | OCP, "OAC Connector Interface Definition (CID) Specification," Version 0.9 |
| OAC-SCD-SPEC | OCP, "OAC Slot Configuration Data (SCD) Specification," Version 0.9 |

Before this document existed, the CID specification's Annex B and the SCD specification's Annex C each gave part of this material, and the OAC Metadata specification's Annex B gave another part. The same records therefore appeared in three places and could disagree. Those annexes now point here, and the records are given once.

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

Both Entity Association PDRs are children of the OAC entity and both name the same four files. They differ in what they assert about them, which is Section 5. The logical association is drawn above the physical one only so that its rail can run down the right margin to the four files it names; Section 5 takes the physical association first.

Fifteen records in all: two Entity Association PDRs, four File Descriptor PDRs, four Numeric Sensor PDRs, and five State Sensor PDRs — one Device File State Sensor per file, plus the SCDA Acceptance State Sensor, which reports on the Assignment's content rather than on the file.

The files are presented below in **retrieval order** — metadata, CID, Definition, Assignment — because that is the order an upstream management controller meets them, and the example handles are assigned in that same order: 1600 and 1601 for the two associations, then 1602 through 1614 taking each file's File Descriptor PDR and its sensors in turn.

That agreement is a convenience for reading this document and carries no requirement whatever. Handles need be neither contiguous nor ordered, a conformant implementation may assign them in any order it likes, and the caution of Section 3 stands: an upstream management controller shall not infer a record's content from its handle, nor assume any ordering of the PDR repository.

---

## 5. The Entity Model

The parent entity of all four files is the OAC itself, modeled as an **Add-In Card**, which DSP0249 assigns `EntityType` 68. This matches the model DSP2061 uses for an accelerator card. The four files are contained within it, each an entity of type 9, **PLDM Device File**.

Two Entity Association PDRs express two different relationships, and the distinction matters:

- The **physical** association (Section 5.1) says the OAC *carries* four files. Association Type 0, Physical-to-Physical Containment.
- The **logical** association (Section 5.2) says those same four files are the OAC's **management file set**. Association Type 1, Logical Containment.

Both are children of the OAC entity, and both name the same four files. The physical one is a statement about where the bytes live; the logical one is a statement about what the four files are *for*. The second is worth publishing because the first need not stand alone: where the physical association is merged with an existing card container PDR, which this section permits below, the OAC management files sit among whatever other entities that record contains, and the logical association is then what tells a consumer walking the repository which of them constitute the management file set.

> **Neither association is a file directory.** DSP0242 provides a separate mechanism — a Device File Directory PDR with the directory's identifier as the `ContainerID` — for placing files in a hierarchy. The OAC management files are a flat set, and every File Descriptor PDR below sets `SuperiorDirectoryFileIdentifier` to `0xFFFF` to say so. Entity containment and file-system containment are different relationships and the companion specifications constrain only the second.

The physical association PDR may be merged with an existing card container PDR — DSP2061 v1.0.1 Figure 9 shows one — or published separately in a Linked Entity Association PDR relationship as DSP0251 describes. This document shows it separately for clarity.

### 5.1 Entity Association PDR — OAC Files

Asserts that the OAC contains the metadata file, the CID, the Definition, and the Assignment. This entity association PDR may also contain physical elements such as an Accelerator, NIC, or memory as shown in DSP2061 v1.0.1 section 5.4.2. Alternatively, the OAC Files and physical elements may be in two separate entity association PDRs that are linked together as defined in DSP0248 v1.4.0 section 13.3.

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1600* | |
| `PDRType` | 15 | Entity Association PDR |
| `ContainerID` | 100* | The container this record establishes. Every OAC management record below carries it. |
| `AssociationType` | 0 | Physical-to-Physical Containment |
| `ContainerEntityType` | 68 | Add-In Card, per DSP0249 |
| `ContainerEntityInstanceNumber` | 1* | |
| `ContainerEntityContainerID` | 0 | SYSTEM |
| `ContainedEntityCount` | 4 | Metadata + CID + SCDD + SCDA |
| `ContainedEntityType[1]` | 9 | PLDM Device File — the CID |
| `ContainedEntityInstanceNumber[1]` | 1* | |
| `ContainedEntityContainerID[1]` | 100† | Section 5.1, `ContainerID` |
| `ContainedEntityType[2]` | 9 | PLDM Device File — the SCD Definition |
| `ContainedEntityInstanceNumber[2]` | 2* | |
| `ContainedEntityContainerID[2]` | 100† | Section 5.1, `ContainerID` |
| `ContainedEntityType[3]` | 9 | PLDM Device File — the SCD Assignment |
| `ContainedEntityInstanceNumber[3]` | 3* | |
| `ContainedEntityContainerID[3]` | 100† | Section 5.1, `ContainerID` |
| `ContainedEntityType[4]` | 9 | PLDM Device File — the OAC Metadata file |
| `ContainedEntityInstanceNumber[4]` | 4* | |
| `ContainedEntityContainerID[4]` | 100† | Section 5.1, `ContainerID` |

The four `ContainedEntityInstanceNumber` values are the entity instance numbers the four File Descriptor PDRs and all nine sensor PDRs repeat. They are what associates a sensor with the file it reports on.

### 5.2 Entity Association PDR — OAC Management File Set

Asserts that the metadata file, the CID, the Definition, and the Assignment together form the OAC's management file set. The container entity is the OAC itself, the same entity that contains them physically in Section 5.1; because that physical containment is the primary one, the contained entities keep the container ID they were given there.

The contained entities are listed below in retrieval order, which is the order of Sections 6 through 9. Section 5.1 lists the same four in the order the contributed reference material used. Neither ordering carries meaning, and the `ContainedEntityInstanceNumber` values — not the list positions — are what identify the files.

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

`ContainedEntityCount` is four, and the metadata file is one of the four: the set this record names is the set of files an upstream management controller retrieves, and the metadata file is retrieved first among them.

> **This record is not the metadata file's role list.** The metadata file's own content names three files and not itself — a metadata entry describing the metadata file would describe a file the controller has already opened, which is the rule OAC-METADATA-SPEC Section 7.4 states. That rule governs the document's content and is unaffected by this record, which counts the metadata file because it is a member of the management file set rather than because the metadata file describes it. A consumer that needs to know which files the metadata file describes reads the metadata file.

---

## 6. OAC Metadata File Records

**Read first, and the only OAC management file found by name.** An upstream management controller locates the File Descriptor PDR whose `FileName` is `OAC_METADATA.json`, then opens the file with the `FileIdentifier` from that same record.

### 6.1 File Properties

| Property | Value |
|----------|-------|
| Access context | Device File, transferred per DSP0242 |
| File characteristic | Fixed Length File, per DSP0242 |
| Storage | Persistent, non-volatile storage recommended; on-demand generation permitted and required to be deterministic |
| Access | Read-only. An OAC shall not accept a write. |
| Availability | Operational State O3 or later; primary power is not required |

### 6.2 OAC Metadata File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1602* | |
| `PDRType` | 30 | File Descriptor PDR, per DSP0251 |
| `PLDMTerminusHandle` | 1* | One value across every record in this document. |
| `FileIdentifier` | 6* | A `uint16`, unique relative to the PLDM Terminus ID. This is the `DfOpen` parameter. |
| `FileName` | `OAC_METADATA.json` | Fixed by OAC-METADATA-SPEC Section 6.3. The one reserved `FileName` in the OAC management model; an OAC shall not assign it to any other file. |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 4† | Section 5.1, `ContainedEntityInstanceNumber[4]` |
| `ContainerID` | 100† | Section 5.1, `ContainerID` |
| `FileMaximumSize` | 256~ | The **exact** transferred size of the metadata file being served, not a padded upper bound: DSP0242 equates a fixed-length file's size to this field. The OAC updates it whenever a firmware update replaces the file with one of a different size. |
| `FileClassification` | `MetaDataFile` (11) | The classification for a file that describes the characteristics of other files, which is what this file does and all it does. |
| `FileCapabilities` | `FcWritesPermitted` = 0, `ExWriteOpen` = 0 | No write, no modification. Bits not listed are not constrained by OAC-METADATA-SPEC; see Section 12. |
| `SuperiorDirectoryFileIdentifier` | `0xFFFF` | Flat file set; no directory. |

> **Classification describes content; the file characteristic governs access.** `MetaDataFile` says what the file holds. It does not make the file something other than a Fixed Length File in the sense of DSP0242, and the sizing and sensor requirements below are unaffected by it. An upstream management controller shall not key its behavior on `FileClassification`.

### 6.3 OAC Metadata File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1603* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 607* | |
| `EntityType` | 9 | Matches Section 6.2. |
| `EntityInstanceNumber` | 4† | Section 6.2. This match is what associates the sensor with the file. |
| `ContainerID` | 100† | Section 6.2 |
| Reading | Current metadata file size in bytes, as transferred | |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |
| Thresholds | Should not be set | DSP0242 advises against thresholds on a fixed-length file. |

**Recommended, not required.** OAC-METADATA-SPEC requires a Device File State Sensor on the metadata file and does not require a size sensor; DSP0242 makes one a *should* for a Fixed Length File. This differs from the CID and the Definition, where the companion specifications tighten the *should* into a *shall*. A Compact Numeric Sensor is equally acceptable, with `OccurrenceRate` set to *No Occurrence Rate*.

### 6.4 OAC Metadata Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1604* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 608* | |
| `EntityType` | 9 | Matches Section 6.2. |
| `EntityInstanceNumber` | 4† | Section 6.2 |
| `ContainerID` | 100† | Section 6.2 |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2] | 1 — File has Not Changed; 2 — File is Updated |

Required by OAC-METADATA-SPEC Section 6.3. State 3, *File is at Maximum Size*, carries no information for a fixed-length file, which is always at its maximum size. States 4 and 5, *Wrapped* and *Truncated*, do not apply to a file published whole and never appended to.

---

## 7. CID Records

**The one OAC management file that is FRU data.** The CID is retrieved per DSP0257, and the File Descriptor PDR that describes it is a separate record under DSP0251. These are two different documents doing two different jobs, and the distinction is a common misreading: DSP0257 governs the *content* and its retrieval; DSP0251 governs the *record* that describes the file.

### 7.1 File Properties

| Property | Value |
|----------|-------|
| Access context | FRU Data File, per DSP0257 |
| FRU Record Type | OEM, per DSP0257 |
| File characteristic | Fixed Length File, per DSP0242 |
| Storage | Persistent, non-volatile storage recommended; on-demand generation permitted |
| Access | Read-only |

### 7.2 CID File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1605* | |
| `PDRType` | 30 | File Descriptor PDR, per DSP0251 |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `FileIdentifier` | 3* | A `uint16`, unique relative to the PLDM Terminus ID. A controller obtains this value from the metadata file's `cid` role rather than by matching `FileName`. |
| `FileName` | `OAC_CID.json` | Fixed by OAC-CID-SPEC Section 6.3, and assigned to no other file. Descriptive rather than the discovery mechanism; the metadata file's `cid` role carries the same string. |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 1† | Section 5.1, `ContainedEntityInstanceNumber[1]` |
| `ContainerID` | 100† | Section 5.1, `ContainerID` |
| `FileMaximumSize` | 2048~ | The **exact** transferred size of the CID being served. Updated whenever a firmware update replaces the CID with one of a different size. |
| `FileClassification` | `FRUDataFile` (7) | The file content is FRU data per DSP0257. |
| `FileCapabilities` | `FcWritesPermitted` = 0, `ExWriteOpen` = 0 | Read-only from the upstream management controller's perspective. These are the two bits OAC-CID-SPEC Section 6.3 fixes; bits not listed, `DataType` among them, are not constrained by it. See Section 12. |
| `SuperiorDirectoryFileIdentifier` | `0xFFFF` | Flat file set; no directory. OAC-CID-SPEC does not state this value; it is carried here for consistency with the other three files, for which OAC-METADATA-SPEC Section 6.3 and OAC-SCD-SPEC Section 6.3 do fix it. See Section 12. |

### 7.3 CID File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1606* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 600* | |
| `EntityType` | 9 | Matches Section 7.2. |
| `EntityInstanceNumber` | 1† | Section 7.2 |
| `ContainerID` | 100† | Section 7.2 |
| Reading | Current CID size in bytes, as transferred | The byte count in whichever encoding the OAC publishes. Changes when a firmware update replaces the CID. |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |
| Thresholds | Should not be set | DSP0242 advises against thresholds on a fixed-length file. |

**Required.** DSP0242 makes this a *should* for a Fixed Length File; OAC-CID-SPEC Section 6.3 tightens it to a *shall*, so that an upstream management controller can detect a change in CID size without a second PDR lookup. A Compact Numeric Sensor is acceptable, with `OccurrenceRate` set to *No Occurrence Rate*.

### 7.4 CID Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1607* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 601* | |
| `EntityType` | 9 | Matches Section 7.2. |
| `EntityInstanceNumber` | 1† | Section 7.2 |
| `ContainerID` | 100† | Section 7.2 |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2] | 1 — File has Not Changed; 2 — File is Updated |

Required by DSP0242 for a Fixed Length File. State 3 shall not be reported, for the reason given in Section 6.4. On observing state 2 the upstream management controller re-retrieves the CID before the next slot energization evaluation — the CID has changed, typically following a firmware update, and the energization decision rests on it.

---

## 8. SCD Definition Records

### 8.1 File Properties

| Property | Value |
|----------|-------|
| Access context | Device File, transferred per DSP0242 |
| File characteristic | Fixed Length File, per DSP0242 |
| Storage | Persistent, non-volatile storage recommended; on-demand generation permitted |
| Access | Read-only |

### 8.2 SCD Definition File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1608* | |
| `PDRType` | 30 | File Descriptor PDR, per DSP0251 |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `FileIdentifier` | 4* | A `uint16`, unique relative to the PLDM Terminus ID. Obtained from the metadata file's `scdd` role. |
| `FileName` | `OAC_SCDD.json` | Fixed by OAC-SCD-SPEC Section 6.3, and assigned to no other file. |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 2† | Section 5.1, `ContainedEntityInstanceNumber[2]` |
| `ContainerID` | 100† | Section 5.1, `ContainerID` |
| `FileMaximumSize` | 1024~ | The **exact** transferred size of the Definition being served, not greater than the OAC-SCD-SPEC Section 13.1 limit. |
| `FileClassification` | `OtherFile` (`0xFE`) | The Definition is a negotiation template, not an inventory record; it is not FRU data. OAC-SCD-SPEC Section 6.1 argues the point. |
| `FileCapabilities` | `FcWritesPermitted` = 0, `ExWriteOpen` = 0 | Wrap-versus-truncate behavior is moot for a file the controller cannot write. These are the two bits OAC-SCD-SPEC Section 6.3 fixes; bits not listed, `DataType` among them, are not constrained by it. See Section 12. |
| `SuperiorDirectoryFileIdentifier` | `0xFFFF` | Flat file set; no directory. |

### 8.3 SCD Definition File Size Monitoring Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1609* | |
| `PDRType` | 2 | Numeric Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 602* | |
| `EntityType` | 9 | Matches Section 8.2. |
| `EntityInstanceNumber` | 2† | Section 8.2 |
| `ContainerID` | 100† | Section 8.2 |
| Reading | Current Definition size in bytes, as transferred | Changes when firmware changes the Definition. |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |
| Thresholds | Should not be set | Fixed-length file. |

**Required** by OAC-SCD-SPEC Section 6.3, which likewise tightens the DSP0242 *should*.

### 8.4 SCD Definition Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1610* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 603* | |
| `EntityType` | 9 | Matches Section 8.2. |
| `EntityInstanceNumber` | 2† | Section 8.2 |
| `ContainerID` | 100† | Section 8.2 |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2] | 1 — File has Not Changed; 2 — File is Updated. OAC-SCD-SPEC Table 6.3-1 is the governing statement. |

This sensor reports **file** state, not configuration state. Whether a valid configuration is in force is reported by the SCDA Acceptance State Sensor of Section 9.5, and the Definition has no counterpart to it.

---

## 9. SCD Assignment Records

The Assignment is the one OAC management file the upstream management controller **writes**, and the only one whose File Descriptor PDR advertises write capability. It carries one more sensor than the others.

### 9.1 File Properties

| Property | Value |
|----------|-------|
| Access context | Device File, transferred per DSP0242 |
| File characteristic | **Regular File**, per DSP0242 — not fixed length |
| Direction of use | Written by the upstream management controller; not read back |
| Transfer commands | `DfOpen` with write access and `DfOpenExclusive` set to *Exclusive*, one or more `DfWrite`, then `DfClose` with `ZeroLength` = 0 |
| Document extent | Exactly the bytes written between `DfOpen` and `DfClose`; residual file content is disregarded |
| Storage | Volatile only; lifetime bounded by +12V_AUX |

The Regular File characteristic is what makes this record set differ from the other three. It is why `FileMaximumSize` is a genuine upper bound rather than an exact size, why a threshold on the size sensor is useful rather than discouraged, and why the file state sensor may report state 3.

### 9.2 SCD Assignment File Descriptor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1611* | |
| `PDRType` | 30 | File Descriptor PDR, per DSP0251 |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `FileIdentifier` | 5* | A `uint16`, distinct from the Definition's. Obtained from the metadata file's `scda` role. |
| `FileName` | `OAC_SCDA.json` | Fixed by OAC-SCD-SPEC Section 8.1, and assigned to no other file. |
| `EntityType` | 9 | PLDM Device File |
| `EntityInstanceNumber` | 3† | Section 5.1, `ContainedEntityInstanceNumber[3]`. Distinct from the Definition's — this is what separates the two SCD files at the entity level. |
| `ContainerID` | 100† | Section 5.1, `ContainerID` |
| `FileMaximumSize` | 1024~ | A genuine **upper bound**, unlike the three fixed-length files above: a sparse Assignment varies in length. Not greater than the OAC-SCD-SPEC Section 13.2 limit. |
| `FileClassification` | `OtherFile` (`0xFE`) | The Assignment is not FRU data. |
| `FileCapabilities` | `FcWritesPermitted` = 1, `ExWriteOpen` = 1, `ExReadOpen` = 0, `FileModify` = 1, `DataType` = 0, `Read Pushed` = 1 | See below. Bits not listed are not constrained; see Section 12. |
| `SuperiorDirectoryFileIdentifier` | `0xFFFF` | Flat file set; no directory. |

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
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 604* | |
| `EntityType` | 9 | Matches Section 9.2. |
| `EntityInstanceNumber` | 3† | Section 9.2 |
| `ContainerID` | 100† | Section 9.2 |
| Reading | Size in bytes of the most recent Assignment transfer | Not a statement about what the OAC retains. |
| `BaseUnit` | Bytes | |
| `UnitModifier` | 0 | |
| `RateUnit` | None | |
| `Offset` | 0 | |
| `Resolution` | 1 | |
| Thresholds | `FatalHigh` should equal `FileMaximumSize` | DSP0242 recommends this on a Regular File for overflow detection. Per OAC-SCD-SPEC Section 8.1, the obligation sits on the OAC: it shall not permit a controller to raise `FatalHigh` above `FileMaximumSize`, and answers such an attempt with `ERROR_INVALID_DATA`. |

**Required** by DSP0242 for a Regular File.

### 9.4 SCD Assignment Device File State Sensor PDR

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1613* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 605* | |
| `EntityType` | 9 | Matches Section 9.2. |
| `EntityInstanceNumber` | 3† | Section 9.2 |
| `ContainerID` | 100† | Section 9.2 |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 68 | Device File State, per DSP0249 |
| `PossibleStates` | [1, 2], optionally 3 | 1 — File has Not Changed; 2 — File is Updated; 3 — File is at Maximum Size |

OAC-SCD-SPEC Table 8.1-1 governs. **States 4 and 5, *Wrapped* and *Truncated*, shall not be reported.** An oversize Assignment is rejected outright; it is neither wrapped nor truncated, so neither state can arise. Acceptance of an Assignment is not a file state and is not reported here.

### 9.5 SCDA Acceptance State Sensor PDR

The sensor that carries the configuration outcome. It is the mechanism that replaces reading the Assignment back, and the upstream management controller reads it before asserting `OAC_PWR_EN`.

| Field | Value | Description |
|-------|-------|-------------|
| `RecordHandle` | 1614* | |
| `PDRType` | 4 | State Sensor PDR |
| `PLDMTerminusHandle` | 1† | Section 6.2 |
| `SensorID` | 606* | |
| `EntityType` | 9 | Matches Section 9.2. |
| `EntityInstanceNumber` | 3† | Section 9.2 |
| `ContainerID` | 100† | Section 9.2 |
| `CompositeSensorCount` | 1 | |
| `StateSetID` | 15 | Configuration State, per DSP0249 |
| `PossibleStates` | [1, 2, 3, 4] | All four are reachable. State 3 is the post-reset default, except on a reset that restores a retained Assignment per OAC-SCD-SPEC Section 11.5.5; see the state table below. |

| State | DSP0249 name | Meaning for the SCD Assignment |
|-------|--------------|-------------------------------|
| 1 | Valid Configuration | An Assignment is in force and complete: every field *in effect* that the Definition marked `required` carries an assigned value, and no field in effect is holding a sentinel value. A field is in effect when it carries no `applies_when` or its predicate is satisfied, per OAC-SCD-SPEC Section 7.9. **The only state on which the upstream management controller asserts `OAC_PWR_EN`.** |
| 2 | Invalid Configuration | The Assignment was rejected. The sequence stops. |
| 3 | Not Configured | **The post-reset default.** No Assignment has been accepted or rejected: the OAC is either awaiting one or still validating one it has received, and the sensor does not distinguish the two. The one reset that does not reach this state is the one that restores a retained Assignment, per OAC-SCD-SPEC Section 11.5.5. |
| 4 | Missing Configuration | **Not a valid configuration.** The Assignment was not rejected, but it omitted a field in effect that the Definition marked `required` and the OAC applied that field's default. The same state is reported where the OAC holds a sentinel value on a field in effect, which under a conformant Definition is the same condition and under a non-conformant one is the `optional`-classified sentinel that OAC-SCD-SPEC Section 7.6 rule 3 forbids. The upstream management controller shall not assert `OAC_PWR_EN` on this reading; it supplies the omitted field and writes a replacement Assignment, which the OAC takes at any point before the latch while it remains in O3. Where the cause is a non-conformant Definition there is no field to supply and the controller terminates instead. |

State 4 is misread in both directions. It does not mean the Assignment was malformed — a malformed Assignment is rejected and reports state 2. Neither does it mean the configuration was approved: **state 4 is not a valid configuration, and the initialization sequence shall not proceed on it.** It means the document was well-formed and was not rejected, and the OAC nonetheless holds no assigned value for something the platform ought to have set — either because the Definition marked a field in effect `required` and the Assignment omitted it, or because the OAC is holding a sentinel on a field in effect, which means *not assigned* whatever response class the Definition gave it. The energization gate sits with the upstream management controller rather than in the OAC's validation path, which is why the OAC applies the document and the controller declines to power the slot. OAC-SCD-SPEC Table 11.1-1 gives the disposition of all four states at the energization step, and Table 11.4-1 gives their initialization and runtime meaning.

---

## 10. Rules That Span the Record Set

Four consistency rules run across every record above. Three are requirements of the companion specifications and one is a requirement of DSP0251.

**One `PLDMTerminusHandle`.** Every record in this document carries the same value. They are all published by the same terminus — the OAC's management controller.

**One `ContainerID` identifies the OAC.** The same value appears on all four File Descriptor PDRs and all nine sensor PDRs, so that a consumer which has found one OAC management record can find the rest. The logical association of Section 5.2 establishes a second container, which is a different relationship and does not displace this one.

**`EntityInstanceNumber` distinguishes the files.** The four files take four distinct values within the container, and each file's sensors repeat that file's value. DSP0251 requires the distinctness independently of anything the OAC specifications say: every entity within a `ContainerID` has a unique instance number.

**A sensor is bound to its file by entity identification.** A sensor PDR carries the same `EntityType`, `EntityInstanceNumber`, and `ContainerID` as the File Descriptor PDR of the file it reports on. There is no other binding, and getting these three wrong silently attaches a sensor to the wrong file — the transport raises no error, and the upstream management controller reads a plausible value for a file it did not ask about.

---

## 11. Traceability

Every record in this document is required or permitted by a clause of a companion specification. Where this document and that clause differ, the clause governs.

| Records | Governing clauses |
|---------|-------------------|
| Metadata file properties, File Descriptor PDR, state sensor (Sections 6.1, 6.2, 6.4) | OAC-METADATA-SPEC Sections 6.1 and 6.3 |
| Metadata size sensor (Section 6.3) | DSP0242, Fixed Length File *should*. Not required by OAC-METADATA-SPEC. |
| CID file properties, File Descriptor PDR, both sensors (Sections 7.1–7.4) | OAC-CID-SPEC Sections 6.1 and 6.3 |
| SCD Definition file properties, File Descriptor PDR, both sensors (Sections 8.1–8.4) | OAC-SCD-SPEC Sections 6.1 and 6.3, Table 6.3-1 |
| SCD Assignment file properties, File Descriptor PDR, size and file state sensors (Sections 9.1–9.4) | OAC-SCD-SPEC Sections 8.1 and 8.2, Table 8.1-1 |
| SCDA Acceptance State Sensor (Section 9.5) | OAC-SCD-SPEC Section 11.4, Table 11.4-1; energization disposition in Table 11.1-1 |
| Entity Association PDRs (Sections 5.1 and 5.2) | Not required by any companion specification. Modeled on DSP2061 and defined by DSP0251. |
| Cross-cutting rules (Section 10) | OAC-CID-SPEC Section 6.3; OAC-SCD-SPEC Sections 6.3 and 8.1; DSP0251 |

### What is not here

Neither Entity Association PDR is required by a companion specification. They are presented because they complete the model and because a consumer walking the PDR repository benefits from them, and an OAC that publishes the four File Descriptor PDRs and their sensors and no association records is conformant to all three specifications.

The CID's FRU record structure is also outside this document: the records here describe the *file*, and DSP0257 together with OAC-CID-SPEC Section 6 describes what is inside it.

---

## 12. Open Items

The `FileCapabilities` bits that no companion specification fixes — `FileTrunc`, `DataVolatility`, `FcZeroLengthPermitted`, and `Read Polled` — are flagged for OCP OAC workstream resolution. The specifications constrain only the bits the transfer path depends on.

DMTF attaches configuration rules to several of the remainder, notably that at least one of `Read Polled` and `Read Pushed` shall be set, and that `ExReadOpen` shall be permitted wherever `FcZeroLengthPermitted` is. The workstream should settle the full pattern for all four files and record it here, and should check the bit names it adopts against the edition of the DMTF file transfer specification current at that time — these bits have not always been named identically across the DMTF specifications that reference them. This document uses the DSP0251 names throughout.

A second open item is the `FileClassification` value used for the two SCD files. `OtherFile` is the correct classification among those DMTF currently defines, but it says only what the files are *not*. A classification naming configuration content would be more useful, and the workstream may wish to raise one with DMTF.

A third open item is the CID's `SuperiorDirectoryFileIdentifier`. OAC-METADATA-SPEC Section 6.3 and OAC-SCD-SPEC Section 6.3 each require `0xFFFF` on their own files' File Descriptor PDRs, absent a directory; OAC-CID-SPEC is silent. Nothing turns on the silence today, because the OAC management files are a flat set and no specification provides for a directory, but the four files should be stated alike. The workstream should close the gap in OAC-CID-SPEC Section 6.3.

---

## 13. Divergences From the Contributed Reference Material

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

## 14. Revision History

| Revision | Date | Change |
|----------|------|--------|
| 0.9 | 2026-12-01 | Initial publication. Consolidates the PLDM protocol field value references formerly carried in OAC-CID-SPEC Annex B, OAC-SCD-SPEC Annex C, and OAC-METADATA-SPEC Annex B, and adds the two Entity Association PDRs. |
| 0.9 | 2026-12-02 | Tracks OAC-SCD-SPEC workstream review revision 6. The SCDA Acceptance State Sensor's state 1 and state 4 rows in Section 9.5 each name both of their conditions and carry the "in effect" qualifier of OAC-SCD-SPEC Section 7.9; the Section 13 divergence row restates what the reference diverges to. No record, handle, sensor identifier, or field value changes. |
| 0.9 | 2026-12-02 | Tracks OAC-SCD-SPEC workstream review revision 7, which withdrew rejection reporting from that specification. Section 9.4's note on why *Wrapped* and *Truncated* cannot arise, and Section 9.5's note on how state 4 is misread, each drop a citation of a rejection code and state the outcome alone. No PDR field value carried a rejection code, and no record, handle, sensor identifier, or field value changes. |
| 0.9 | 2026-12-03 | Tracks OAC-SCD-SPEC workstream review revision 8. The SCDA Acceptance State Sensor's state 3 row in Section 9.5 is restated: state 3 covers an Assignment still being validated as well as one not yet written, and the post-reset default carries one exception, the reset that restores a retained Assignment under OAC-SCD-SPEC Section 11.5.5. No record, handle, sensor identifier, or field value changes, and no divergence is added. |
| 0.9 | 2026-12-11 | Two changes. **The logical containment Entity Association PDR is recast:** its container entity is now the OAC rather than the metadata file, placing it alongside the physical association of Section 5.1 as a second child of the OAC entity, and it names all four management files rather than three. Section 5.2 is retitled *OAC Management File Set*, and Sections 4 and 5 follow. **The example record handles are renumbered** into the order the document presents them — 1600 and 1601 for the two associations, then 1602–1604 metadata, 1605–1607 CID, 1608–1610 Definition, 1611–1614 Assignment. Section 13 gains a row for each change. Handles are implementation-chosen and nothing depends on their values; no record is added or removed, no sensor identifier, entity instance number, or other field value changes, and the total is still fifteen. |

---

**End of Reference**
