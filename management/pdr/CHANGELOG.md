# Changelog

All notable changes to the OAC Platform Descriptor Record reference are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Version numbers are OCP OAC workstream draft revisions, not semantic versions.

Only the current revision is carried in the working tree. Superseded revisions remain retrievable from git history at the commit noted in their entry.

---

## [0.9] — 2026-12-11 — The logical association moves up to the OAC, and the handles are renumbered

Two changes, both OCP OAC workstream decisions rather than anything tracking a companion specification. The logical containment Entity Association PDR was a child of the OAC Metadata file's File Descriptor PDR; it is now a child of the OAC entity itself, alongside the physical association of Section 5.1. Separately, the example record handles are renumbered into the order the document presents them. The reference remains informative, and neither association record is required by any companion specification.

**Handles in this entry are the new ones.** The renumbering is described in its own subsection below and the full mapping is given there; where this entry needs to name a record it uses the handle the record now carries, so that a reader checking the entry against the current document finds what it names.

### Changed — the logical association's container entity is the OAC

Record **1601**, Section 5.2. It was record 1612 before the renumbering below.

- **Section 5.2 is retitled.** *Entity Association PDR — Metadata Logical Containment* becomes *Entity Association PDR — OAC Management File Set*. The section number is unchanged and every cross-reference to it still resolves.

- **Section 5.2's container entity fields are rewritten.** `ContainerEntityType` goes from 9, PLDM Device File, to 68, Add-In Card; `ContainerEntityInstanceNumber` from 4† to 1†; `ContainerEntityContainerID` from 100† to 0, SYSTEM. These are the same three values the physical association of Section 5.1 carries for its container entity, which is the point: both associations now hang off the OAC. `ContainerID` stays 101* and `AssociationType` stays 1, Logical Containment, and every `ContainedEntityContainerID` is still 100 for the reason the row has always given — 101 identifies the association, not a container any entity is placed into.

- **`ContainedEntityCount` goes from 3 to 4.** The metadata file joins the CID, the Definition, and the Assignment as a contained entity, with `ContainedEntityInstanceNumber` 4†. The four are listed in retrieval order — metadata, CID, Definition, Assignment — which is the order of Sections 6 through 9; Section 5.1 keeps the contributed material's order. Neither ordering means anything, and a new paragraph in Section 5.2 says so.

- **What the record asserts is restated.** It said the metadata file describes three other files. It now says the four files together form the OAC's management file set. Section 5's bullets and the paragraph beneath them follow: the physical association says where the bytes live, the logical one says what the four files are for, and the logical one earns its place because the physical association may be merged into an existing card container PDR — in which case it is the only record that says which of the OAC's contained entities are its management files.

- **The metadata file's own three-role rule is untouched and now called out as separate.** OAC-METADATA-SPEC Section 7.4 keeps a metadata file from describing itself; that governs the document's content. Record 1601 counts the metadata file because it is a member of the file set, not because the metadata file describes it. Section 5.2 carries a note making the distinction, so that the four-versus-three difference does not read as a contradiction.

### Changed — the Section 4 diagram

- **The record-set tree is redrawn.** The logical association is a sibling of record 1600 beneath the OAC node rather than a child of the metadata file's File Descriptor PDR, and the logical-containment rail now reaches all four File Descriptor PDRs instead of three. The legend's second line reads "the same four files are the OAC management file set." A sentence beneath the diagram notes that both association records are children of the OAC and name the same four files.

### Changed — the example record handles are renumbered

- **Handles now ascend in the order the document presents the records.** The contributed reference material numbered the files in the order *it* presented them, which put the metadata file last, and this document reordered the files into retrieval order without reordering the handles. Section 4 made a virtue of the mismatch, offering it as a demonstration that handle order carries no meaning. The handles now run 1600 and 1601 for the two association records, then 1602–1604 for the metadata file, 1605–1607 for the CID, 1608–1610 for the Definition, and 1611–1614 for the Assignment, so that a reader moving through Sections 5 to 9 meets them in ascending order.

| Record | Was | Now |
|--------|-----|-----|
| Entity Association — physical containment | 1600 | **1600** |
| Entity Association — logical containment | 1612 | **1601** |
| File Descriptor — OAC Metadata | 1611 | **1602** |
| Numeric Sensor — metadata size | 1613 | **1603** |
| State Sensor — metadata file state | 1614 | **1604** |
| File Descriptor — CID | 1601 | **1605** |
| Numeric Sensor — CID size | 1602 | **1606** |
| State Sensor — CID file state | 1603 | **1607** |
| File Descriptor — SCD Definition | 1604 | **1608** |
| Numeric Sensor — Definition size | 1605 | **1609** |
| State Sensor — Definition file state | 1606 | **1610** |
| File Descriptor — SCD Assignment | 1607 | **1611** |
| Numeric Sensor — Assignment size | 1608 | **1612** |
| State Sensor — Assignment file state | 1609 | **1613** |
| State Sensor — SCDA acceptance | 1610 | **1614** |

- **Nothing depends on a handle's value, and that is now said rather than demonstrated.** Handles are implementation-chosen, marked `*` throughout. Section 4's paragraph no longer points at a scrambled example to make the point; it states instead that the agreement between handle order and presentation order is a readability convenience, that a conformant implementation may assign handles in any order, and that an upstream management controller shall not infer a record's content from its handle. Section 3 gains a matching sentence noting that the example handles happen to be contiguous and ordered and that this is not a pattern to copy.

- **No other field moves with the handle.** Sensor identifiers (600–608), entity instance numbers, container IDs, and file identifiers are all untouched, so sensor identifiers no longer ascend alongside the handles of the records that carry them. Nothing binds the two — a sensor is bound to its file by `EntityType`, `EntityInstanceNumber`, and `ContainerID`, as Section 10 says, and never by handle.

### Added — two divergence rows

- **Section 13 gains a row for the logical association record**, giving the contributed material's shape and this document's, and stating plainly that the difference is a workstream modeling decision rather than a specification conflict. Section 13's opening paragraph is qualified to match, since every other row in that table reported a specification overriding the contributed material.

- **Section 13 gains a second row for the handle assignment**, so that a reader holding the contributed material can map its handles onto this document's. It is marked editorial.

### Unchanged

- **No record is added or removed, and no field other than a record handle changes.** The total is still fifteen: two Entity Association, four File Descriptor, four Numeric Sensor, five State Sensor. Sensor identifiers, entity instance numbers, container IDs, file identifiers, file names, capability bits, and possible-state lists are all as they were. The physical association of Section 5.1, all four File Descriptor PDRs, and all nine sensor PDRs keep every field but their handles, as do the cross-cutting rules of Section 10 — the logical association still establishes a second container that does not displace the first — and the traceability table of Section 11.

---

## [0.9] — 2026-12-03 — Tracking SCD revision 8

Follows OAC-SCD-SPEC workstream review revision 8, which restated what State Set 15 state 3 means and qualified when an OAC reports it. The reference remains informative; no record, handle, sensor identifier, or field value changes, and no PDR gains or loses a state.

### Changed — the state 3 row says what the state actually covers

- **Section 9.5, the SCDA Acceptance State Sensor's state 3 row,** read "No Assignment has been written. The post-reset default." Both halves were too narrow. State 3 also covers the case where an Assignment *has* been written and the OAC has not finished validating it — the sensor does not distinguish the two, which is the point of OAC-SCD-SPEC Table 11.1-1's disposition for the state — and the post-reset default now carries one exception: a management controller that restores a valid shadow record under OAC-SCD-SPEC Section 11.5.5 reports the state of the configuration it restored rather than state 3. The row states both.

- **This is an alignment, not a change of rule.** OAC-SCD-SPEC governs the sensor and already required state 3 from management controller reset onward; revision 8 qualified that requirement and this reference follows. An implementation that was correct against revision 7 and did not implement the recommended shadow record of OAC-SCD-SPEC Section 11.5.3 is unaffected.

- **No divergence is added.** Section 13's divergence table is unchanged; the contributed material's reading of state 3 was not at issue.

---

## [0.9] — 2026-12-02 — Tracking SCD revision 7

Follows OAC-SCD-SPEC workstream review revision 7, which withdrew rejection reporting from that specification in its entirety. The reference remains informative; no record, handle, sensor identifier, or field value changes, and no PDR in this reference ever carried a rejection code.

### Changed — the oversize-Assignment note drops its code citation

- **Section 9.4, the SCD Assignment Device File State Sensor PDR,** explained why states 4 and 5 — *Wrapped* and *Truncated* — cannot arise by saying that an oversize Assignment is "rejected outright with a rejection code." OAC-SCD-SPEC no longer defines a rejection code, so the note now states the outcome alone: an oversize Assignment is rejected outright, and is neither wrapped nor truncated. The prohibition on reporting states 4 and 5 is unchanged, as is its grounding in OAC-SCD-SPEC Table 8.1-1.

- **Section 9.5's prose on how state 4 is misread** said that a malformed Assignment "is rejected with a code and reports state 2." The code reference is struck; the sentence states the rejection and the state, which is what distinguishes state 2 from state 4 and is all the reference needed it to say.

- **Those two passages were the only citations of the withdrawn section.** The SCDA Acceptance State Sensor of Section 9.5 is otherwise unaffected and is now the only acceptance or rejection status mechanism OAC-SCD-SPEC defines; what it reports, and the four State Set 15 states it reports in, are unchanged. The renumbering of OAC-SCD-SPEC Section 11.6 to 11.5 touches no citation here: the only Section 11 references this reference carries are to Section 11.4 and Table 11.1-1, both of which keep their numbers.

---

## [0.9] — 2026-12-02 — Tracking SCD revision 6

Follows OAC-SCD-SPEC workstream review revision 6. The reference remains informative; no record, handle, sensor identifier, or field value changes.

### Changed — states 1 and 4 each name both of their conditions

- **Section 9.5, the SCDA Acceptance State Sensor's state 1 row,** read "An Assignment is in force and complete." It now says what complete means: every field **in effect** that the Definition marked `required` carries an assigned value, *and* no field in effect is holding a sentinel value. OAC-SCD-SPEC Section 11.4 now states the second condition as a requirement in its own right, binding an OAC even where the Definition it was given classified a sentinel-defaulted field `optional` contrary to Section 7.6 rule 3. The reference previously left that case to be inferred from the word "complete."

- **The state 4 row is widened to match.** It named only the defaulted-`required`-field route; it now also names the sentinel route and carries the same "in effect" qualifier, so the two rows are complements of one another rather than a widened state and an unwidened one. The row also records that the sentinel route has no recovery path by replacement Assignment: a controller facing a non-conformant Definition has no field to supply and terminates instead of retrying, per OAC-SCD-SPEC Table 11.1-1.

- **"In effect" is OAC-SCD-SPEC Section 7.9's term,** and is used here with that meaning: a field carrying no `applies_when`, or one whose predicate the held configuration satisfies. A field not in effect is not part of the configuration and is counted toward neither state.

- **Section 14's revision history gains a row** recording this revision. The reference carries its own history table; the initial-publication row was the only one until now.

- **Section 13's existing state 4 divergence row is restated, and no new divergence is added.** The contributed material read state 4 as *malformed Assignment*, which was already recorded as a divergence; the row's statement of the correct reading now says "not a valid configuration; a field in effect is unassigned," which covers both routes to the state rather than only the defaulted-`required`-field one. The divergence itself is unchanged — the contributed material addressed neither route — so this is a restatement of what the reference diverges *to*, not a new entry.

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
