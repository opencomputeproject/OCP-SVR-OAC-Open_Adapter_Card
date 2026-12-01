# Changelog

All notable changes to the OAC Platform Descriptor Record reference are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Version numbers are OCP OAC workstream draft revisions, not semantic versions.

Only the current revision is carried in the working tree. Superseded revisions remain retrievable from git history at the commit noted in their entry.

---

## [0.9] — 2026-12-01 — Initial publication

New directory. The reference is **informative** and states no requirement of its own; the three companion specifications govern.

### Added

- **`OAC-PDR-Reference-v0.9.md`.** Fifteen records covering all four OAC management files: two Entity Association PDRs, four File Descriptor PDRs, four File Size Monitoring Sensor PDRs, and five State Sensor PDRs — one Device File State Sensor per file, plus the SCDA Acceptance State Sensor, which reports on the Assignment's content rather than on the file. Presented record by record in the style of DSP2061 Chapter 6, in the order an upstream management controller meets the files.

- **The two Entity Association PDRs**, which no companion specification carries. One expresses physical containment — the OAC carries four files — and one expresses logical containment, the metadata file describing three of them. Both are optional: an OAC that publishes the four File Descriptor PDRs and their sensors and no association records is conformant to all three specifications.

- **A traceability table** (reference Section 11) giving the governing clause for every record, and naming the two items that have no governing clause.

- **A divergence table** (reference Section 13) listing every point at which the reference departs from the contributed DSP2061-style material it was built from. The consequential one is SCDA acceptance state 4: the contributed material read it as *malformed Assignment*, where OAC-SCD-SPEC Section 11.4 defines it as a document that was not rejected but that defaulted a field the Definition marked `required`, and which is therefore not a valid configuration. Neither reading permits energization, but a controller implementing the contributed one would treat a recoverable condition as a hard failure.

### Changed elsewhere

- **OAC-CID-SPEC Annex B**, **OAC-SCD-SPEC Annex C**, and **OAC-METADATA-SPEC Annex B** keep their letters and headings; their bodies become pointers here. Cross-references into those annexes continue to resolve, and the annex letters that follow are undisturbed.

  The three annexes each gave part of this material and were each silent about the rest. The fields most likely to be got wrong — `ContainerID`, `PLDMTerminusHandle`, and the entity instance numbering that binds a sensor to its file — are shared across all four files, so they are exactly the fields a reader has to see together.

### Changed — state 4 is not an acceptance

- **Section 9.5's state table and the note beneath it no longer present state 4 as an accepted Assignment.** The row previously opened "The Assignment was **accepted**, but…", with the emphasis on the wrong word; it now opens "**Not a valid configuration.**" and states that the upstream management controller shall not assert `OAC_PWR_EN` on the reading. The note beneath it says state 4 is misread in both directions — neither malformed nor approved — rather than only guarding against the malformed reading.

- **Section 13's divergence row** is restated for the same reason, and now records that neither state 2 nor state 4 permits energization.

- **Section 8.4's cross-reference** now says the SCDA Acceptance State Sensor reports whether a valid configuration is in force, rather than whether an Assignment has been accepted.

  This tracks the corresponding change in OAC-SCD-SPEC; the reference states no requirement of its own and the specification governs.

### Notes on sourcing

Where the contributed material and a published specification disagreed, the specification was followed. The contributed material supplied what no specification carries: the Entity Association PDRs, the record-by-record presentation, and the internally consistent set of example handles, sensor IDs, container IDs, and entity instance numbers used throughout. None of the example values is normative.

Two open items carried forward from OAC-SCD-SPEC Annex C into reference Section 12: the `FileCapabilities` bits no specification fixes, and whether to ask DMTF for a classification naming configuration content in place of `OtherFile`.
