# Changelog

All notable changes to the OAC Metadata specification, schema, template, examples, and validator are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Version numbers are OCP OAC workstream draft revisions, not semantic versions; a minor increment may still be a breaking change, and each entry says so explicitly.

Only the current revision is carried in the working tree. Superseded revisions remain retrievable from git history at the commit noted in their entry.

---

## [0.9] — 2026-12-17 — Tooling only: the validator's self-test withdrawn

No change to the specification, the schema, the template, the example, or `tools/validate-metadata.py`.
Every check the validator makes, every exit status, and every message is exactly as it was.

### Removed — `tools/test-validate-metadata.py`

The self-test is withdrawn, together with the equivalent harnesses beside the CID and SCD
validators. The workstream does not publish tools whose only purpose is to test the repository's own
tools. A self-test is an authoring instrument: it has no reader outside the people who maintain the
validator, it doubles the surface a consumer has to read before trusting the directory, and it
invites the mistake of treating an assertion as a statement of the specification.

Nothing it recorded is lost. The behaviours a reader would not otherwise infer are now written in
prose under *Behaviours Worth Stating* in [`tools/README.md`](tools/README.md) — that the published
example and template are accepted and why that is the standing bar, that two document shapes
conformant at initial publication are now rejected, that multi-digit revision components are legal,
that a document whose two revision fields differ is accepted, that both legacy field spellings are
rejected, and that `$comment` is accepted at all four levels. Earlier entries in this changelog
describe the harness as it stood at the time and are left as written; they are accurate statements
about the past, and the file itself remains retrievable from git history.

---

## [0.9] — 2026-12-16 — Workstream review revision 7: document identity — a root `$schema`, and the revision fields renamed

In-place revision of the v0.9 document; the version identifier is unchanged. **Breaking for an
implementation.** The metadata file changes shape at the root and both revision fields change name,
so a document conformant to revision 6 is not conformant to this one, and a controller reading
`schema_version` finds nothing. `oac_metadata_spec_revision` still reads `0.9` — this revision
renames the field, it does not move the specification version.

Nothing about what the metadata file *does* changes. The three roles remain closed for producers and
open for controllers, Table 7.4-2 still fixes the file name per role, the reserved
`OAC_METADATA.json` is still the only reserved name in the OAC management model, the identifiers
must still be distinct, and the major-component version tolerance of Section 5.2 is untouched. The
CID and the SCD take the matching renames in the same revision, so all three documents now spell the
Base Specification field identically.

### Added — a `$schema` member at the document root, required

The file is now an object with exactly two members, `"$schema"` and `"oac_metadata"`:

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/metadata-v0.9/management/metadata/OAC-Metadata-v0.9.schema.json",
  "oac_metadata": { "...": "..." }
}
```

The URI is **pinned to a release tag, never to `main`**, so a document keeps validating against the
schema it was authored against. Nothing fetches it at runtime.

This needed reconciling with a rule the specification already had. Section 7.1 said the root key
alone identifies the document type, which a second root member appears to contradict. It does not,
and the section now says why: `$schema` names a *validation document*, not a document type, and a
controller is forbidden from reading it at all. The conformance tables carry both halves — producers
must declare `$schema`, controllers must ignore it.

### Changed — the two revision fields are renamed

| Was | Is |
|---|---|
| `schema_version` | `oac_metadata_spec_revision` |
| `oac_spec_revision` | `oac_base_spec_revision` |

`schema_version` did not name a schema version, and with a real `$schema` member now present the
word would name the wrong thing. What the field carries is the revision of *this* specification the
document conforms to, and it now says so. The version-tolerance rule of Section 5.2 reads on the new
name and is otherwise unchanged: a controller matches on the major component, tolerates any minor
component, and rejects a document whose major component it does not implement.

`oac_spec_revision` becomes `oac_base_spec_revision` for the reason it needed a qualifier all along —
it is the OAC **Base** Specification revision, the same value the card declares in its CID and SCD
Definition, and in a document declaring two revisions the unqualified name was the one a reader
could misattribute. Section 5.3's warning that the two fields are different things, move
independently, and are not derivable from one another now has names that say as much. Where this
field and the CID disagree, **the CID still governs**, and a controller still does not withhold
`OAC_PWR_EN` on the strength of it.

### Changed — schema, example, template, validator, and the self-test

`OAC-Metadata-v0.9.schema.json` requires the root `$schema`, carries the renamed properties, and —
as of this revision — also carries two rules that previously lived in `tools/validate-metadata.py`:
the Table 7.4-2 per-role file names (former semantic check 11) and the reserved `OAC_METADATA.json`
exclusion (former check 10). **What is checked did not change, and no document's verdict changes.**
Both rules are plain enumeration and `not`/`const` constraints that JSON Schema states directly, and
holding them in one layer rather than two stops a single defect from producing two findings that a
reader then has to recognize as the same defect. `validate-metadata.py` keeps a comment at each site
recording where the rule went.

`tools/test-validate-metadata.py` grows from 32 cases to 37. The five new cases cover the absent
root `$schema`, a `$schema` pinned to mutable `main` rather than to a tag, and the rename — the
latter as `LEGACY_FIELD_NAMES_REJECTED`, which asserts that a document carrying either old spelling
is reported *both* as missing a required member and as carrying an unrecognized one. A validator
that reported only the first would let the old name through as a harmless extra, which is exactly
how a card ends up shipping a revision declaration no controller reads.

### Migration

Add the `$schema` member at the root. Rename `schema_version` to `oac_metadata_spec_revision` and
`oac_spec_revision` to `oac_base_spec_revision`. Nothing else moves, and no value changes.

---

## [0.9] — 2026-12-15 — Workstream review revision 6

In-place revision of the v0.9 document. **Not breaking in any respect, and not a conformance change.** Three example values move. No normative clause, schema keyword, validator rule, or self-test case changes, and a document conformant to revision 5 is conformant to this one.

### Changed — the example `file_identifier` values agree with the OAC PDR Reference

- **`cid` `1608` → `3`, `scdd` `1601` → `4`, `scda` `1604` → `5`,** in `examples/OAC-METADATA-0.9-ExampleA-Minimal.json` and in the three places the example document is quoted: `README.md`, `examples/README.md`, and Specification Annex A.1. These are the values the [OAC PDR Reference](../pdr/) carries on the `FileIdentifier` field of the File Descriptor PDR for each of these same three files, so the two documents can now be read side by side without the reader reconciling two sets of numbers for one field.

  The old values were worse than merely different. `1608`, `1601` and `1604` all fall inside the band the PDR Reference uses for its example **record handles**, where `1608` is the SCDD's File Descriptor PDR, `1601` is the logical containment Entity Association PDR, and `1604` is the metadata file's Device File State Sensor. A `FileIdentifier` and a `RecordHandle` are unrelated quantities, and three identifiers drawn from the handle range invited the reader to think otherwise.

- **The `examples/README.md` paragraph on identifier spacing is rewritten.** It previously taught that the identifiers were "not consecutive and not ordered, which is deliberate." After this change they are both. The paragraph now says why — the Reference numbers them that way and nothing else turns on it — and keeps the warning it existed to carry: a controller that assumes `cid + 1` is the Definition will work against this example and fail against a card. It also notes that the metadata file's own identifier, `6` in the Reference, does not appear in this document at all, which is the rule of Section 7.4 restated at the one place a reader is counting identifiers.

- **The authoring template is unchanged.** `templates/OAC-METADATA-TEMPLATE.json` keeps its `1`, `2`, `3` placeholders and the `$comment` telling the author they are almost certainly not theirs. The template's job is to be obviously unfilled; the example's job is to be a worked case, and only the example has a counterpart to agree with.

- **Nothing in this revision makes any identifier value normative.** Specification Section 7.4 continues to fix only that the three values be present, distinct, and within `uint16`. The OAC assigns them.

---

## [0.9] — 2026-12-02 — Workstream review revision 5

In-place revision of the v0.9 document. **Not breaking in any respect.** One sentence changes, and it describes a neighbouring specification rather than this one. The metadata file's content, schema, template, examples, and validator are untouched.

### Changed — a comparison to the SCD drops a withdrawn code name

- **Section 5.2's explanation of why `schema_version` is tolerant here and strict in the SCD** said that an unsupported SCD version "is answered `UNSUPPORTED_SCHEMA_VERSION`." OAC-SCD-SPEC withdrew rejection reporting at its workstream review revision 7 and no longer defines that code or any other; naming one here would have left this specification citing a vocabulary that no longer exists. The sentence now says that a document declaring a `schema_version` the OAC does not support is rejected outright, with no tolerance for a differing minor component. That is the behaviour the contrast turns on, it is unchanged, and it is what OAC-SCD-SPEC Section 11.3.1 check 2 actually requires — the former wording named a set, `{"0.9"}`, that is a constant in that specification's validator rather than anything the specification itself declares.

- **`README.md`'s version-compatibility note carried the same defect** and is corrected on the same terms. It named the validator constant `SCHEMA_VERSIONS` directly; it now describes the behaviour.

- **Nothing about this file's own version rule changes.** A controller still accepts a metadata document whose `major` component it implements, ignores roles it does not recognize, and rejects a document whose `major` component it does not implement.

---

## [0.9] — 2026-12-01 — Workstream review revision 4

In-place revision of the v0.9 document. **Not breaking for the document; breaking for an implementation.** The metadata file's content, schema, template, examples, and validator are untouched, and a document conformant to revision 3 is conformant to this one. What changes is how the file is published and retrieved, which is a firmware change rather than a document change.

### Changed

- **`FileClassification` becomes `MetaDataFile`** (Specification Sections 6.1 and 6.3). It was `FRUDataFile`. `MetaDataFile` is the classification for a file that describes the characteristics of other files, which is exactly and only what the metadata file does.

- **Retrieval moves from PLDM for FRU Data (DSP0257) to PLDM for File Transfer (DSP0242).** The metadata file is a **Device File**. The CID is now the one OAC management file that is FRU data; the metadata file joins the SCD Definition and SCD Assignment on file transfer.

  This corrects an inconsistency the specification has carried since the file was introduced, rather than introducing one. Section 6.3 has always required a controller to locate the metadata file by `FileName` and then open it with the `FileIdentifier` from the same File Descriptor PDR — the `DfOpen` path, which is file transfer. Calling the file FRU data while describing a file-transfer access path left the two halves of the clause describing different mechanisms. They now describe one. An implementation that followed Section 6.3 literally is already serving the file the way this revision requires; only the classification byte in its File Descriptor PDR moves.

  Revision 3's entry below argues that the metadata file keeps `FRUDataFile` "for the same reason the CID does." That reasoning is superseded. It reads classification as a statement about *provenance* — data fixed at manufacture rather than negotiated with the platform — when the field is a statement about *content*. The metadata file describes other files; the CID describes what is on the card's connectors. Only the second is an inventory of a field-replaceable unit.

- **PDR citations move to DSP0251.** Every reference in this directory to a File Descriptor PDR record format or field now cites DSP0251 v1.0.0 rather than DSP0248. PDR definitions were carried in DSP0248 through version 1.3.1 and DMTF relocated them into DSP0251 at DSP0248 version 1.4.0. DSP0248, now at v1.4.0, is still cited for PLDM monitoring and control behavior. Both documents are added to or updated in the normative reference tables of the specification and `README.md`.

- **Annex B becomes a pointer.** Its PLDM field value tables moved to the new [OAC PDR Reference](../pdr/) at `management/pdr/`, where the same records are given once for all four OAC management files instead of three times across three specifications. The annex keeps its letter and heading so cross-references survive. Where the PDR Reference and this specification differ, this specification governs.

- **`README.md`, `specification/README.md`, `templates/README.md`, `tools/README.md`, the JSON Schema, and the authoring template** pick up the new classification, the DSP0242 access path, and the DSP0251 citations. No schema keyword, constraint, or `$id` changes.

- **The document now ends with an `**End of Specification**` marker,** matching OAC-CID-SPEC and OAC-SCD-SPEC. It had none, which made it impossible to tell a truncated copy from a complete one.

### Implementation note

An OAC built to revision 3 publishes its metadata file with `FileClassification` set to `FRUDataFile`. A controller built to this revision locates the file by its `FileName`, `OAC_METADATA.json`, which is unchanged, so discovery still succeeds. Nothing in this specification requires a controller to match on classification, and none should: the file characteristic, not the classification, governs access.

---

## [0.9] — 2026-12-01 — Workstream review revision 3

In-place revision of the v0.9 document. **Not breaking.** Nothing about the metadata file changes: it remains a FRU Data File classified `FRUDataFile`, retrieved per DSP0257, named `OAC_METADATA.json`, carrying the same three required roles. The schema, validator, template, and examples are untouched, and a document conformant to revision 2 is conformant to this one.

What changes is two sentences that described the *other* files, and they were made wrong by a change in [OAC-SCD-SPEC](../scd/specification/) — see its [CHANGELOG](../scd/CHANGELOG.md), revision 5.

### Changed

- **Section 6.1** said the metadata file's access method is "the same access method the CID and the SCD Definition use." The SCD Definition is no longer retrieved that way. It now reads that the method is the same one the CID uses, and notes that the SCD Definition and SCD Assignment are classified `OtherFile` and transferred per PLDM for File Transfer (DSP0242).

- **Annex table note on `FileClassification`** read "Retrieved per DSP0257, as the CID and Definition are." It now names only the CID and records that the two SCD files are classified `OtherFile`.

- **`README.md`** picks up the same correction in its Transport and timing section.

The reason the metadata file keeps `FRUDataFile` is the same reason the CID does: it describes the card as shipped rather than negotiating anything with the platform. Nothing in it is responsive to where the card was installed. The distinction is argued in OAC-SCD-SPEC Section 6.1.

---

## [0.9] — 2026-11-30 — Workstream review revision 2

In-place revision of the v0.9 document. The version identifier is unchanged, deliberately: the CID and SCD specifications it accompanies still read 0.9, and the three are meant to be read as a consistent set. Nothing about discovery, transport, encoding, or the retrieval sequence moves. Two rules about the contents of the `files` object change, both at the direction of the OCP OAC workstream, and both narrow what a conformant document may contain.

**Breaking against the material as published** at commit `2bc9b78` — the commit that introduced the role rules, unchanged by `f66233e`, which only made `oac_spec_revision` required. Two documents that were conformant then are rejected now, and both of them shipped in this directory as reference examples:

- a document declaring `cid` alone, which was Example C and was described there as *the conformance case*; and
- a document declaring a `pen.<IANA PEN>.<name>` vendor role, which was Example B.

An OAC built to the published revision and publishing no SCD files is therefore no longer conformant. An OAC publishing all three roles and nothing else is unaffected, as is every controller: the controller-side rules are unchanged, including the requirement to ignore an unrecognized role.

### Changed

- **`scdd` and `scda` become required** (Specification Section 7.3). All three roles — `cid`, `scdd`, and `scda` — are now mandatory in every conformant document. The workstream's position is that there is no near-term scenario in which an OAC has no Slot Configuration Data, and that making the roles conditional buys an allowance nobody needs at the cost of a branch every controller has to implement.

  The reasoning is recorded in Section 7.3 because the mandate is easy to misread as a demand that every OAC be extensively configurable, and it is not. An OAC with little to configure publishes a small Definition — OAC-SCD-SPEC Section 7.3 requires the field descriptor array to carry at least one element — and the controller answers with an Assignment accepting the declared defaults, which OAC-SCD-SPEC Section 9.3 permits to carry no members at all and treats as complete rather than absent. The exchange is mandatory; its contents need not be elaborate.

  This supersedes the "declared together or not at all" rule of the initial-publication entry, and with it the consequence that entry drew. A card with no SCD no longer says so explicitly; it is simply not a conformant card. The inference the rule was written to close — an OAC with no Definition looking identical to an OAC that failed to publish one — stays closed, because neither card now produces a metadata document a controller will accept.

- **The role set is closed** (Specification Section 7.3, with the rationale in Section 5.1). `files` admits `cid`, `scdd`, and `scda`, and no other key. The `pen.<IANA PEN>.<name>` vendor namespace is withdrawn; see *Removed*.

- **Section 5.1 states the relationship between the closed set and the controller's tolerance**, because the two rules read as a contradiction and are not. An OAC may publish only the three defined roles. A controller shall nonetheless ignore a role it does not recognize rather than reject the document carrying it. The rules bind different parties at different times: the second exists so that a later revision of this specification can define a fourth role without stranding every controller already deployed. The validator in this directory enforces today's closed set; Section 5.2 requires controllers to be ready for tomorrow's larger one. The same reconciliation appears in this directory's `README.md` and in `specification/README.md`, so no reader has to derive it.

- **Section 5.2's justification for minor-version tolerance is rewritten**, because the argument it rested on no longer holds. The initial-publication entry below calls an unrecognized role "the same outcome as the role being absent," which was true when a role could legitimately be absent. It is not true now: an absent role is a malformed document and stops the sequence, while an unrecognized role is a well-formed document from a later revision. The conclusion is unchanged — minor-version tolerance is still safe and still costs nothing — but it now follows from the three defined roles being present in every conformant document, so a controller passing over an unfamiliar role still holds everything the sequence requires. Section 5.2 now states the distinction rather than relying on the equivalence.

- **The schema.** `required` becomes `["cid", "scdd", "scda"]`; the `dependentRequired` block pairing `scdd` with `scda` is deleted, having become a consequence of `required` rather than a rule of its own; `minProperties` is deleted for the same reason; and the `propertyNames` pattern drops the `pen.` alternative, leaving `^(\$comment|cid|scdd|scda)$`.

- **The self-test** is 32 cases, down from 34. The positive case exercising two vendor roles under one PEN is removed along with the rule it tested. Two negative cases are added or rewritten to pin the rule changes: `CID_ONLY_REJECTED` and `PEN_ROLE_REJECTED`. These two carry more weight than their size suggests — a validator left at the published rules passes every other case in the suite and quietly accepts both withdrawn documents.

- **`validate-metadata.py`** gains no new logic. Both rules are structural and the schema carries them; only comments change. The Table 7.4-2 fixed-name check is now stated to cover the whole document rather than "the OCP-defined roles," since there are no others.

- **The template and its README.** Authoring guidance collapses to two rules where there were several — *delete nothing* and *add nothing* — and both name the published revision explicitly, since anyone working from it is the reader most likely to be caught out.

### Removed

- **Specification Section 7.5, "Vendor-Defined Roles,"** in full, and every reference to the `pen.<IANA PEN>.<name>` namespace in the specification, schema, template, examples, and READMEs. An OAC with files of its own to expose publishes them by some means outside the OAC management model. The IANA PEN reference in Section 4 goes with it, as does the Section 8.2 check that policed the form of a vendor role key.

  Section 8.2 loses a second check at the same time, for the other reason: the check asserting that `scdd` and `scda` were either both present or both absent is now a consequence of all three roles being required, and is absorbed into the role-presence check. Eleven checks remain, renumbered 5 through 11 below check 4.

- **`examples/OAC-METADATA-0.9-ExampleB-VendorFile.json`** and **`examples/OAC-METADATA-0.9-ExampleC-CID-Only.json`**. Both documents are now malformed. Example A remains and is the only example, because there is now one legal shape: three roles, three fixed names, and three identifiers a card chooses for itself. Both withdrawn documents survive as negative self-test cases.

### Companion changes

Changes made outside this directory in the same pass:

- **SCD specification Sections 6.3, 8.1, and 11.1, and both compliance tables** — "together or neither" becomes "both, always"; step 0 of the energization sequence loses its no-SCD branch; and the controller row directing energization on the CID alone is replaced by one treating a metadata file that omits either SCD role as malformed. Recorded in [`scd/CHANGELOG.md`](../scd/CHANGELOG.md) as workstream review revision 4.
- **`management/README.md`** — the four-document table now reads *Always* for all four; the sequence diagram's skip-to-step-6 branch is removed; the vendor-role interoperability bullet is replaced by one stating that an OAC's own files stay outside the management model; and the closed-set-with-tolerant-controller rule is stated alongside the major-version rule rather than folded into it.
- **The CID specification is untouched.** Neither rule reaches it.

---

## [0.9] — 2026-11-09 — Initial publication

First publication of the OAC Metadata file. The version identifier matches the CID and SCD specifications it accompanies, because the three are read together and a reader should not have to reconcile three revision numbers to know they hold a consistent set.

**Breaking against the previous discovery model**, which is to say against the CID and SCD specifications as published at v0.9 revision 2. An upstream management controller that locates the CID by matching the `FileName` `OAC_CID.json` against the OAC's File Descriptor PDRs will continue to work against an OAC built to that model and will not work against one built to this specification, which is not obliged to publish the files in any order a controller can predict. The change is to discovery only. No wire value moves: `FileIdentifier`, `FileName`, `FileClassification`, and the Device File State Sensor associations are all unchanged, and the three OCP-defined file names are the same three strings they were.

### Added

- **The OAC Metadata file.** A JSON document with the root key `oac_metadata`, published as a FRU Data File and retrieved over DSP0257, carrying a `schema_version`, an `oac_spec_revision`, and a `files` object. Each member of `files` maps a role to the `file_identifier` and `file_name` of that file's DSP0248 File Descriptor PDR. The document carries nothing else, and Specification Section 5.1 states that an implementation shall not place connector, power, or configuration data in it.

- **`oac_spec_revision`** (Specification Section 5.3), the OAC Base Specification revision the OAC was designed against, carried as a required `major.minor` string alongside `schema_version`. It is the same field, with the same value, that the OAC already declares in its CID and SCD Definition, so the three management documents now agree on how they name the revision of the card they describe.

  Two points are recorded here because they are the ones an implementer will get wrong. **`schema_version` and `oac_spec_revision` are not the same value under two names.** One is a property of the document and one is a property of the card, and they read alike in this revision only because both specifications currently sit at 0.9; the self-test carries a `SPEC_REVISION_INDEPENDENT` case asserting that a document in which they differ is accepted, so that the first revision to move one without the other does not meet a tool that has quietly tied them together.

  **The field restates a value the CID also carries, and Section 5.3 arbitrates the disagreement rather than leaving it open: the CID governs.** Specification Section 7.1 prohibits a redundant file-type member on precisely the grounds that two declarations can disagree, so the exception is stated explicitly and justified — the metadata file is read first, and a controller that must open the CID before it can learn the card's design generation cannot use that generation to decide how to read anything. A file-type member buys no equivalent ordering advantage.

  The field gates nothing. Section 8.2 check 4 is presence and syntax only, a controller shall not withhold `OAC_PWR_EN` on the strength of this value, and it shall not reject a metadata document because the revision named is one it does not implement. Compatibility is decided on the CID, per OAC-CID-SPEC Section 9, and this specification still adds no energization criterion.

  **Breaking against the schema as first pushed.** `oac_spec_revision` is required, so a metadata document written against the schema at commit `2bc9b78` and carrying only `schema_version` and `files` is rejected by the schema in this tree. No implementation is known to have been built against that schema, which is why this is folded into the initial-publication entry rather than recorded as a revision of published material; an implementer who did start from it needs to add one line.

- **The reserved `FileName` `OAC_METADATA.json`** (Specification Section 6.3). This is the bootstrap, and it is worth being plain that the metadata file does not eliminate the hard-coded name — it reduces the count from three reserved strings to one. That one is now the only reserved file name in the OAC management model, and an OAC shall not assign it to any other file.

- **The OCP-defined roles `cid`, `scdd`, and `scda`** (Specification Section 7.3). `cid` is mandatory; `scdd` and `scda` are declared together or not at all. The second rule has a consequence worth naming: an OAC that implements no Slot Configuration Data now says so explicitly, where previously a controller learned it by finding no matching PDR, which is indistinguishable from a card that failed to publish one.

- **Vendor-defined roles under `pen.<IANA PEN>.<name>`** (Specification Section 7.5). This follows the SCD's namespacing convention rather than the CID's `vendor_<name>_` prefix. The divergence is deliberate and is recorded here so it is not read as an oversight: a role key identifies a file in the same sense an SCD field identifier identifies a field, and an IANA PEN is globally unique where a vendor name string is not.

- **Major-version compatibility** (Specification Section 5.2). A controller accepts a document whose major component it implements and ignores roles it does not recognize. This is looser than the SCD's exact-match `SCHEMA_VERSIONS = {"0.9"}`, and the divergence is likewise deliberate: a partially understood SCD Definition can yield a configuration both sides believe is valid and that is not, whereas an unrecognized file role is simply a file the controller will not open — the same outcome as the role being absent.

- **An explicit prohibition on fallback** (Specification Section 8.3). A controller whose metadata retrieval fails shall not fall back to matching `OAC_CID.json` directly. The fallback is the obvious compatibility shim and it is exactly wrong: it would energize a slot on data obtained by a path the OAC never advertised, which is the failure the management model exists to prevent.

- **`OAC-Metadata-v0.9.schema.json`**, a JSON Schema Draft 2020-12 document, with `$id` pointing at its own raw location in this repository. It expresses the structure of Specification Section 7, including `required: ["cid"]` and the `dependentRequired` pairing of `scdd` and `scda`, and a `propertyNames` pattern admitting the three defined roles plus the `pen.` namespace.

- **`templates/OAC-METADATA-TEMPLATE.json`**, annotated with `$comment` keys in the manner of the CID and SCD templates.

- **Three reference examples.** A, the ordinary three-role case; B, adding a vendor role under PEN 32473, the value IANA reserves for documentation; and C, the conformance case — `cid` alone, which a validator treating SCD as mandatory will wrongly reject.

- **`tools/validate-metadata.py`**, schema validation plus the semantic layer. Four of its rules cannot be expressed in JSON Schema and are the reason the layer exists: `file_identifier` uniqueness, `file_name` uniqueness, the prohibition on `OAC_METADATA.json` appearing as an entry, and the fixed names of Table 7.4-2. The first of these is the one that matters. DSP0248 defines `FileIdentifier` as unique relative to the PLDM Terminus ID, so two roles sharing a value describe the same file; a controller handed such a document opens a file successfully, parses it successfully, and acts on the wrong content, with no error raised anywhere in the transport.

- **`tools/test-validate-metadata.py`**, 34 cases across a positive and a negative half, modelled on the SCD self-test. The positive half asserts the published examples and the template are accepted, on the principle that a validator rejecting its own reference material is wrong about the specification rather than about the material.

### Notes for implementers

- **The schema sits at the top of this directory**, not in a `schema/` subfolder, so that the raw GitHub URL in its `$id` stays short and stable.

- **`$comment` is permitted at every level** of the document and shall be ignored. It is a JSON string member and not a comment in the ECMA-404 sense, which defines no comment syntax. Delete them before shipping and minify the result.

- **Unrecognized keys are ignored at any level of nesting**, not only at the root (Specification Section 7.1). The corresponding CID rule has been extended to match; see the CID changelog. A rule scoped to the root object alone would leave undefined precisely the case this document's extensibility depends on.

- **`file_name` remains fixed for the three OCP-defined roles** (Table 7.4-2), which reads at first as a contradiction of the whole exercise. The distinction is that those names are no longer the discovery mechanism. They are descriptive now, retained so the three files stay identifiable in a PDR dump, a firmware image, and diagnostic tooling. Fixing them costs nothing because the CID and SCD specifications fix them anyway, and a vendor-defined role carries no such constraint.

### Companion changes

Changes made outside this directory in the same pass, recorded here so the set is traceable from one place:

- **CID specification Section 6.3** — the WORK IN PROGRESS annotation is lifted and the metadata file becomes the normative discovery mechanism. For the CID this resolves a declared open item.
- **SCD specification Section 6.3 and Section 8.1** — the same mechanism, which for SCD is a change to text that was already settled rather than the resolution of a hedge. The SCD changelog entry supersedes the earlier `OemFileClassificationName` → `FileName` entry.
- **`management/README.md`** — the three-document model becomes four, and the stale PLDM data model row carrying `OemFileClassificationName` values is corrected.
