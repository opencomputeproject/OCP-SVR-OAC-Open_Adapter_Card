# Specification

**OAC Metadata Specification Version:** 0.9  
**OAC Base Specification Reference:** v0.9  
**Document Status:** Draft

## Contents

| File | Description |
|------|-------------|
| [OAC-Metadata-Specification-v0.9.md](OAC-Metadata-Specification-v0.9.md) | The normative specification of the OAC Metadata file |

Only the current revision is carried here. Superseded revisions remain in git history; [CHANGELOG.md](../CHANGELOG.md) names the commit.

## What the document covers

The metadata file is the entry point to the OAC management model — the first file an upstream management controller reads, and the file that tells it where the others are. The specification defines its structure, its encoding, the one reserved `FileName` by which it is itself located, and the retrieval sequence.

| Section | Subject |
|---------|---------|
| 1 | Scope, and what the metadata file replaces |
| 2 | Normative references |
| 3–4 | Terms, symbols, abbreviations |
| 5 | Purpose, schema version compatibility, and the Base Specification revision the card declares |
| 6 | The metadata file as a PLDM file — DSP0242 access, the `MetaDataFile` classification, encoding, and the reserved `OAC_METADATA.json` |
| 7 | JSON document structure — the `oac_metadata` object, the `files` object, and the file descriptor object |
| 8 | Retrieval sequence, validation requirements, failure handling |
| 9 | Compliance requirements, split between the OAC and the controller |
| Annex A | Example document (informative) |
| Annex B | Pointer to the OAC PDR Reference at `management/pdr/` (informative) |

## The sections that get misread

**Section 6.3 — the reserved name.** The metadata file does not eliminate the hard-coded `FileName`; it reduces the count from three to one. Something has to be known in advance or discovery cannot begin. `OAC_METADATA.json` is that one thing, and it is the only reserved file name in the OAC management model.

**Section 6.3 again — name versus identifier.** `FileName` is how a controller *recognizes* the record. `FileIdentifier`, a `uint16` in that same record, is what `DfOpen` *takes*. A controller matches the name, then opens with the identifier from the record it just matched. This specification fixes the name and deliberately fixes no identifier — a name is a property of a specification, an identifier is a property of a particular OAC's PDR repository, and no OAC can guarantee a fixed value against its other device files.

**Section 7.4 and Table 7.4-2 — why the names are still fixed.** All three roles carry fixed `file_name` values, which looks like the exercise undoing itself. It is not. Those names were the discovery mechanism and are now merely descriptive, retained so the files stay identifiable in a PDR dump and to diagnostic tooling.

**Section 7.3 — all three roles, and no fourth.** Both halves of this changed in revision 2 and both are easy to read past if you know the published version. `scdd` and `scda` were conditional and are now mandatory, so a CID-only document — which the published revision shipped as an example and called the conformance case — is now malformed. And the `pen.<IANA PEN>.<name>` vendor namespace is withdrawn: the role set is closed to the three roles the specification defines.

**Section 5.1 against Section 5.2 — closed set, tolerant controller.** These read as a contradiction and are not. An *OAC* may publish only the three defined roles; a *controller* must nonetheless ignore a role it does not recognize rather than reject the document. The rules bind different parties at different times. The second exists so that a later revision can define a fourth role without stranding every controller already in the field, and Section 5.1 says so explicitly rather than leaving a reader to reconcile the two.

**Section 5.2 — why version handling is looser than the SCD's.** The SCD accepts exactly `0.9` and nothing else. Metadata accepts any document whose major component the controller implements. The asymmetry is deliberate: an unrecognized SCD field can produce a configuration both sides believe is valid and that is not, whereas an unrecognized file role is a file the controller does not open — and since the three defined roles are present in every conformant document, it has lost nothing it needed. Note that this is not the same as the role being *absent*. An absent role is a malformed document and stops the sequence; Section 8.2 draws the line explicitly.

**Section 5.3 — `oac_metadata_spec_revision` is not `oac_base_spec_revision`.** Both are `major.minor` strings, both are required, and both read `0.9` in every document in this tree, which is a standing invitation to treat one as derivable from the other. One describes the document, the other describes the card. They move independently, an OAC declares the same `oac_base_spec_revision` here as in its CID, and where the two documents disagree the CID governs — the metadata file carries no connector or power data against which its claim could be checked. The field gates nothing: a controller does not withhold `OAC_PWR_EN` on it, and does not reject a document because the revision is one it does not implement.

**Section 8.3 — why there is no fallback.** A controller whose metadata retrieval fails shall not drop back to matching `OAC_CID.json`. That shim is the obvious compatibility move and it is exactly wrong: it energizes a slot on data obtained by a path the OAC never advertised.

## Related documents

- [OAC CID Specification](../../cid/specification/) — the artifact the `cid` role points at
- [OAC SCD Specification](../../scd/specification/) — the artifacts the `scdd` and `scda` roles point at
- [management/README.md](../../README.md) — how the four documents fit together
