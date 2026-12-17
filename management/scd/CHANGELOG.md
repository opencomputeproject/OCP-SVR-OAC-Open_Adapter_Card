# Changelog

All notable changes to the OAC Slot Configuration Data specification, templates, examples, and validator are recorded here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Version numbers are OCP OAC workstream draft revisions, not semantic versions; a minor increment may still be a breaking change, and each entry says so explicitly.

Only the current revision is carried in the working tree. Superseded revisions remain retrievable from git history at the commit noted in their entry.

---

## [0.9] — 2026-12-17 — Tooling only: an opt-in JSON Schema layer, and the self-test withdrawn

No change to the specification, to either schema, or to any published document. The revision 10
entry below added `OAC-SCDD-v0.9.schema.json` and `OAC-SCDA-v0.9.schema.json`; this entry is about
teaching the validator to use them, and about what the `tools/` directory now publishes.

### Added — `validate-scd.py --schema`

Since the two schemas were published, `tools/validate-scd.py` read the root `$schema` key as a
string and went no further. That was deliberate and is documented in the function that does it: a
tool which silently reached the network would behave differently on a build machine than on a bench.
It also left a visible gap. An unrecognized key at the root of `oac_scdd` — a misspelled field name,
the commonest authoring defect there is — was accepted, because the semantic checks walk the keys
they know and never look for the ones they do not.

`--schema` adds the second layer without taking the first argument back. The schemas are loaded from
disk, beside the specification, and the URI in the document is still never dereferenced, so the
behaviour on a build machine and on a bench remains identical. `--scdd-schema` and `--scda-schema`
override the paths.

The flag is **off by default**, and every existing invocation produces byte-identical output and the
same exit status as before. The two layers answer different questions and a machine without
`jsonschema` installed should still be able to run the semantic half; where the package is missing
and the flag is given, the tool exits `2` with an install hint rather than degrading silently.

Schema violations reject the document and print with `----` where a finding code would go. That
blank column is deliberate: the `0xNN` codes are the remains of the rejection code table withdrawn
at revision 7, that table never had an entry for a schema violation, and printing one would invent a
code the workstream retired the authority to assign.

All three shipped triples validate against both schemas, and each Definition validates alone. The
two layers are complementary in both directions, which is why neither replaces the other: an
unrecognized root key is rejected by the schema and accepted by the semantic checks, while a
controller assigning a sentinel value is a well-formed integer in a well-formed object that only
Section 7.9 rule 4 makes a defect. A missing `$schema` is reported by both.

### Removed — `tools/test-validate-scd.py`

The validator's self-test is withdrawn, together with the equivalent harnesses beside the CID and
metadata validators. The workstream does not publish tools whose only purpose is to test the
repository's own tools. A self-test is an authoring instrument: it has no reader outside the people
who maintain the validator, it doubles the surface a consumer has to read before trusting the
directory, and it invites the mistake of treating an assertion as a statement of the specification —
a live risk here, where the `0xNN` codes are a tool-internal vocabulary and not the specification's.

Nothing the harness recorded is lost. The behaviours it asserted that a reader would not otherwise
infer — cross-connector group name reuse drawing no finding, a differing or omitted
`definition_revision` echo drawing none, an `optional` field carrying `"sentinel_default": false`
drawing none, and the absence of a separate Section 11.4 sentinel check — are now written in prose
under *What It Deliberately Does Not Report* in [`tools/README.md`](tools/README.md), which is where
a reader would look for them in the first place. The withdrawn file remains retrievable from git
history.

---

## [0.9] — 2026-12-16 — Workstream review revision 10: document identity — a root `$schema`, two published JSON Schemas, and the revision fields renamed

In-place revision of the v0.9 document; the version identifier is unchanged. **Breaking for an
implementation.** Both SCD documents change shape at the root and both revision fields change name,
so a document conformant to revision 9 is not conformant to this one, and an OAC reading
`metadata.schema_version` off an Assignment finds nothing. `oac_scd_spec_revision` still reads
`0.9` — this revision renames the field, it does not move the specification version.

No negotiation behaviour changes. The composition rules of Annex B, the eleven validation checks of
Section 11.3, the acceptance-state model, the `applies_when` gating rule, the sentinel-default
mechanism, and the 64 KB size limit on each document are all exactly as they were. The CID and the
OAC Metadata file take the matching renames in the same revision, so all three documents now spell
the Base Specification field identically.

### Added — `OAC-SCDD-v0.9.schema.json` and `OAC-SCDA-v0.9.schema.json`

Two JSON Schema Draft 2020-12 documents now sit at the root of this tree, one per document type.
Neither SCD document had a machine-readable schema before; structure was stated only in the
specification and enforced only by `tools/validate-scd.py`, which a vendor has to run deliberately.
An editor could not tell an author that a field descriptor was missing its `default`.

The schemas express what JSON Schema can express: the closed `metadata` key sets of Tables 7.2-1 and
9.2-1, the three-type closed set on `type`, the `response` enumeration, the `ocp.` and
`pen.<IANA PEN>.` identifier grammars through `propertyNames`, and `dependentRequired` so that a
descriptor declaring `values` is an enumeration and one declaring `min` or `max` is an integer. They
do **not** express the cross-document rules — that an Assignment key names a field the Definition
declares, that a value falls inside that field's declared bounds, that the power triple is
self-consistent, or that a gated field's governing field is itself ungated. Those remain the
validator's work, and the schemas are a first filter in front of it rather than a replacement for it.

### Added — a `$schema` member at the document root, required

Each document is now an object with exactly two members:

```json
{ "$schema": "...refs/tags/scd-v0.9/management/scd/OAC-SCDD-v0.9.schema.json", "oac_scdd": { "...": "..." } }
{ "$schema": "...refs/tags/scd-v0.9/management/scd/OAC-SCDA-v0.9.schema.json", "oac_scda": { "...": "..." } }
```

The URI is **pinned to a release tag, never to `main`**, so a document keeps validating against the
schema it was authored against. Nothing fetches it at runtime; it is a pointer for editors, for CI,
and for a reader opening the file cold.

Section 9.1 states explicitly that **an OAC evaluating an Assignment shall ignore `$schema`**. The
member tells the OAC nothing it is entitled to act on — an Assignment is accepted or rejected on the
Section 11.3 checks, and a controller could name any schema it liked. `oac_scd_spec_revision`
remains the field the Section 11.3.1 revision check reads, and that check is unchanged: an exact
major-and-minor match, with no tolerance for a differing minor component.

### Changed — the two metadata revision fields are renamed

| Was | Is | Where |
|---|---|---|
| `metadata.schema_version` | `metadata.oac_scd_spec_revision` | Definition and Assignment |
| `metadata.oac_spec_revision` | `metadata.oac_base_spec_revision` | Definition only |

`schema_version` did not name a schema version — there was no schema — and now that a real `$schema`
member exists the word would name the wrong thing. The field has always carried the revision of
*this* specification the document conforms to, and now says so. `oac_spec_revision` becomes
`oac_base_spec_revision` because it is the OAC **Base** Specification revision, and in a document
declaring two revisions the unqualified name was the ambiguous one.

The Assignment continues to declare **no** Base Specification revision. It records a platform's
configuration choices, not an OAC's design target, and has no such target of its own.

### Changed — specification, examples, templates, and validator

Sections 7.1 and 9.1 gain the two-member root rule and the `$schema` paragraphs; Tables 7.2-1 and
9.2-1 carry the new names; Section 11.3.1 check 2 is retitled "Specification revision" and reads
`metadata.oac_scd_spec_revision`; both appendix examples follow. All nine example files — the three
matched CID + Definition + Assignment triples — and both authoring templates carry the new root
member and the new names. In `tools/validate-scd.py` the constant `SCHEMA_VERSIONS` is renamed
`SPEC_REVISIONS`, following the field it reads, and a new check reports a missing root `$schema` and
one pinned to mutable `main` rather than to a tag. `tools/test-validate-scd.py` grows from 62 cases
to 68: the six new cases cover the absent `$schema`, the `main`-pinned `$schema`, and both halves of
each rename biting — the old spelling must be reported *both* as a missing required member and as an
unrecognized one, because a validator that reported only the first would let the old name through as
a harmless extra.

### Changed — both authoring templates ship valid, and are now a matched pair

`templates/OAC-SCDD-TEMPLATE.json` and `templates/OAC-SCDA-TEMPLATE.json` previously carried
bracketed tokens such as `"<placeholder>"` in every value position, which meant neither could
validate — the tokens are not integers, not enumeration members, and not field identifiers. Every
value is now a working sample of the right type and within range.

The two templates are also now **composed against each other**: every key in the Assignment names a
field the Definition declares, and every value falls inside that field's declared bounds. The
vendor field is a worked `pen.32473.thermal_profile` enumeration rather than a stub, and the
gating illustration is a real `pen.32473.acoustic_fan_ceiling_enabled` boolean gated on it — which
also demonstrates the rule that makes gating worth having: the Assignment assigns the `balanced`
profile and therefore deliberately does **not** assign the gated field, because doing so would state
an intent the OAC will not act on.

Note that a template is still not a conformant document until its `$comment` keys are deleted.
`validate-scd.py` reports each one, correctly: Tables 7.2-1 and 9.2-1 close the metadata key sets,
and an `assignments` key must name a declared field. The schemas permit `$comment` so the templates
can annotate themselves; the specification does not. **This disagreement is recorded rather than
resolved here** — closing it is a workstream decision about whether `$comment` becomes a sanctioned
authoring convention in the CID and SCD as it already is in the OAC Metadata file.

### Migration

Add the `$schema` member at the root of each document. In a Definition, rename
`metadata.schema_version` to `metadata.oac_scd_spec_revision` and `metadata.oac_spec_revision` to
`metadata.oac_base_spec_revision`. In an Assignment, rename `metadata.schema_version` only. Nothing
else moves, and no value changes.

---

## [0.9] — 2026-12-16 — Examples renamed: the triples are now Triple A, B and C

**No specification change and no document content change.** The SCD specification, the Definition and Assignment schemas, the composition rules of Annex B and the validator are all untouched. Nine example files were renamed and the one-line `description` in each was updated to match. No assigned value, no field identifier, and no structural element of any example changed.

### Renamed — `Example` becomes `Triple`

| Old name | New name |
|---|---|
| `OAC-CID-0.9-ExampleA-PCIeGen6-x16-Profile.json` | [`OAC-CID-0.9-TripleA-PCIeGen6-x16-Profile.json`](examples/OAC-CID-0.9-TripleA-PCIeGen6-x16-Profile.json) |
| `OAC-CID-0.9-ExampleB-PCIeGen6-x16-Bifurcatable.json` | [`OAC-CID-0.9-TripleB-PCIeGen6-x16-Bifurcatable.json`](examples/OAC-CID-0.9-TripleB-PCIeGen6-x16-Bifurcatable.json) |
| `OAC-CID-0.9-ExampleC-MultiConnector-NameReuse.json` | [`OAC-CID-0.9-TripleC-MultiConnector-NameReuse.json`](examples/OAC-CID-0.9-TripleC-MultiConnector-NameReuse.json) |
| `OAC-SCDD-0.9-ExampleA-Minimal-NoSubdivision.json` | [`OAC-SCDD-0.9-TripleA-Minimal-NoSubdivision.json`](examples/OAC-SCDD-0.9-TripleA-Minimal-NoSubdivision.json) |
| `OAC-SCDD-0.9-ExampleB-Bifurcatable-VendorField.json` | [`OAC-SCDD-0.9-TripleB-Bifurcatable-VendorField.json`](examples/OAC-SCDD-0.9-TripleB-Bifurcatable-VendorField.json) |
| `OAC-SCDD-0.9-ExampleC-MultiConnector-NameReuse.json` | [`OAC-SCDD-0.9-TripleC-MultiConnector-NameReuse.json`](examples/OAC-SCDD-0.9-TripleC-MultiConnector-NameReuse.json) |
| `OAC-SCDA-0.9-ExampleA-Slot0-FullBudget.json` | [`OAC-SCDA-0.9-TripleA-Slot0-FullBudget.json`](examples/OAC-SCDA-0.9-TripleA-Slot0-FullBudget.json) |
| `OAC-SCDA-0.9-ExampleB-Slot5-x8x8-Sparse.json` | [`OAC-SCDA-0.9-TripleB-Slot5-x8x8-Sparse.json`](examples/OAC-SCDA-0.9-TripleB-Slot5-x8x8-Sparse.json) |
| `OAC-SCDA-0.9-ExampleC-Slot1-PartialSubdivision.json` | [`OAC-SCDA-0.9-TripleC-Slot1-PartialSubdivision.json`](examples/OAC-SCDA-0.9-TripleC-Slot1-PartialSubdivision.json) |

**Why.** A second, unrelated `Example A/B/C` series existed in [`../cid/examples/v0.9/`](../cid/examples/v0.9/), so the phrase "the Example B CID" named two different cards at two different voltages depending on which folder the reader had in mind. The emulator's baseboard README referenced both series within three lines of each other, and the ambiguity was reported from use: a reader looking for a `+12V` 600 W card did not recognise it under the name `ExampleB`, because `ExampleB` already meant the `+50V` bifurcatable card here.

**Triple** is not a new word. This folder's README has used `### Triple A — the smallest legal pair` as its section headings since the sets were written, and the CID examples README already pointed at *"Triple A in `../../../scd/examples/`"*. The filenames now say what the prose already said. The CID folder took the other half of the fix and dropped letters entirely; its changelog carries that mapping.

The Definition and Assignment files were renamed alongside the CIDs rather than keeping their old letters. A folder in which `OAC-CID-0.9-TripleA-*` is matched by `OAC-SCDD-0.9-ExampleA-*` would be worse than either convention applied consistently, and the whole point of these nine files is that they come in matched threes.

### Changed — descriptions

Each of the nine `description` strings opened with `"Example A "`, `"Example B "` or `"Example C "` and now opens with `"Triple A "`, `"Triple B "` or `"Triple C "`. That is one substitution per file and the only in-file edit made. Prose references in this changelog, in [`examples/README.md`](examples/README.md), in [`tools/README.md`](tools/README.md) and in the emulator's baseboard README were repointed the same way.

---

## [0.9] — 2026-12-03 — Workstream review revision 9

In-place revision of the v0.9 document. The version identifier is unchanged. Editorial in full: no requirement is added, withdrawn, or qualified, no field identifier is renumbered, and no document structure changes. An implementation conformant to revision 8 is conformant to this revision with no action.

### Removed

- **Section 9.4's Work in progress note is removed at the workstream's direction.** It flagged the vocabulary of the `response` key for OCP OAC workstream resolution, on the ground that describing a field as `required` when the document need not contain it had been found confusing in review. The note said in its own terms that the *behavior* was settled on both sides and that only the terminology was open. Removing it withdraws the flag, not an answer: the question of whether the key should be renamed or restated is no longer recorded in the specification, and is not thereby decided.

### Added

- **Section 9.4 gains a closing sentence stating what the note had been circling.** `required` describes the value and not the document — a field so classified shall carry an assigned value for the configuration to be valid, and an Assignment that omits it is still a well-formed Assignment — with Section 7.7 cited as the full definition. This repeats what Section 7.7 already says under the heading "**`response` classifies the value, not the document**" and adds no requirement. It is placed in Section 9.4 because that is where a reader meets the omission rule and where the confusion the note recorded actually arises.

### Notes remaining

- **One Work in progress note remains**, at Section 10.4, on the PLDM power minimum and maximum effecters that Sections 10.3 and 10.4 seed and Section 12 moves at runtime, and that this specification references without defining. The historical NOTE at Section 6.4 on the withdrawn `definition_revision` staleness check also stands. Neither was named in the direction that removed the Section 9.4 note.

---

## [0.9] — 2026-12-03 — Workstream review revision 8

In-place revision of the v0.9 document. The version identifier is unchanged. No field identifier is renumbered, no document structure changes, and no existing requirement is withdrawn. One requirement is added, on the upstream management controller, and one existing requirement is qualified. Both are described below.

This revision answers a workstream read-through of the specification. Most of it is editorial — passages that overstated what the CID alone decides, a scope sentence that named one example as if it were the whole class, and seven notes that recorded the document's own drafting history or flagged a question the document has since answered or inherited an answer to. Four items are substantive:

1. The upstream management controller shall **bound** the retries Table 11.1-1 directs it into. This is the one new obligation.
2. The state 3 default is **qualified**: a management controller that restores a valid shadow record on reset reports the state of that configuration and not state 3. The two rules were already both present and already in tension; revision 8 resolves the tension in favor of the restore.
3. The term `unassigned`, used throughout Section 11.5 and in Section 8.1, is **anchored** to State Set 15 state 3 rather than left as a name the document never defined.
4. **Section 11.5 changes normative standing.** Its Work in progress note said the section should be read "as a working model rather than as a settled requirement" and named an unadopted alternative. That note is removed at the workstream's direction and replaced with an introduction. The section's requirements are unchanged in content, but they are no longer flagged as provisional, and an implementer who had been treating them as subject to revision should stop doing so.

### Added

- **Section 11.1 requires a bounded retry, and Table 14.2-1 carries it as a mandatory controller requirement.** Two of Table 11.1-1's four dispositions send the upstream management controller round again rather than onward, by three distinct paths: state 3 directs it to re-read the sensor and, failing that, to compose afresh at step 3, and state 4 on its recoverable route directs it to supply the omitted field and return to step 3. Each is the correct action and each is also a loop — an OAC that goes on reporting the same state returns the controller to the same place indefinitely — and nothing in the specification previously said to stop. The controller shall now implement an attempt limit, a sequence timeout, or both, covering sensor re-reads as well as Assignment rewrites, and on exhausting the bound shall terminate without asserting `OAC_PWR_EN`. The specification fixes no value, because the right one depends on the platform's boot budget and on what the controller does with a slot it has given up on. A new paragraph states explicitly that the bound does **not** apply to the two dispositions that terminate outright — state 2, and the state 4 route in which the Definition violated rule 3 of Section 7.6 — and that a controller shall not convert either into a retry. **This is the one new obligation in revision 8.** A controller that already bounds its retries is conformant unchanged; one that retries indefinitely is not.

- **Section 11.5.1 gains two vocabulary entries, `unassigned` and `latched`.** Section 11.5 used both names throughout without ever saying what an OAC in either condition reports, which left a reader to guess whether `unassigned` was a fifth sensor value. It is not. `unassigned` is **State Set 15 state 3, Not Configured** — the specification's shorthand for it — and `latched` is a property of the Assignment rather than of the sensor, which for a latched OAC reads state 1 or, on either of the two routes Table 11.4-1 gives, state 4. Section 8.1, Section 11.5.2, and Section 11.5.4 now state the sensor value alongside the name, and both branches of the Section 11.5.5 boot algorithm state the sensor value in place of it — step 3 said "report `latched`," which named a condition the sensor cannot report, and now names the two states the restored configuration may read as. The state 1 runtime cell of Table 11.4-1 follows, citing Section 11.5.1 for the term rather than Section 11.5.5.

- **Section 11.5 gains an introduction.** It replaces the Work in progress note that stood at the head of the section and sets out the three questions the section addresses: when the configuration latches, what survives which power loss, and what follows when neither copy survives. It cites Section 11.5.3's storage topology as recommended rather than required, which is what Table 14.1-1 has always classified it, and it says that re-negotiation restarts the Section 11.1 sequence from step 0 — the events that destroy both copies also deassert `OAC_MC_RDY` and invalidate a cached Definition under Section 6.4, so the Definition is not the first thing re-read.

- **Section 11.1 gains a paragraph placing Table 11.1-1 against Table 11.4-1.** The two tables are keyed on the same four states and were easy to read as duplicates. Table 11.4-1 gives the *meaning* of each state and Table 11.1-1 gives its *disposition* at step 6 — what the controller is to do on reading it. The new paragraph says so before the table rather than leaving the reader to infer the division.

### Changed

- **The state 3 default is qualified, and the qualification resolves a contradiction the document already contained.** Table 11.4-1 and Section 11.4 both said an OAC shall report state 3 from management controller reset onward — neither sentence is new in revision 8 — while Section 11.5.5 required a management controller that restores a valid shadow record on reset to report the configuration it had restored. A reset that restores a shadow record is a reset, so the two rules collided in exactly the case Section 11.5.2 calls survivable. Revision 8 resolves it in favor of the restore: Table 11.4-1's state 3 cell, the Section 11.4 prose, and Section 11.5.5 step 3 now all carry the same carve-out, and Table 14.1-1 gains a row stating the rule with its exception. The resolution is the one implementations were already obliged to reach, since reporting state 3 after a successful restore would tell the upstream management controller the OAC needs configuring when it does not.

- **Section 11.4 drops the undefined term "configuration cycle."** The sentence barring states 1, 2, and 4 "before the first Assignment of the current configuration cycle has been written" used a term that appeared once in the document and was not defined in Section 3. It now says "before an Assignment has been received," with the restore case stated as an explicit exception in the paragraph that follows rather than buried in an undefined noun.

- **Section 1's out-of-scope bullet no longer says the CID alone decides whether the OAC may be powered.** It said the platform's determination of whether it can power the OAC at all "is made from the CID alone." The CID alone settles electrical and mechanical compatibility, which is a precondition of energizing the slot and not by itself a licence to do so: the SCDA Acceptance State Sensor shall also report a valid configuration before `OAC_PWR_EN` is asserted. The bullet now says both, and points at Section 5.1, which already states both gates and ends "Both shall succeed." Section 5.1 is unchanged; the workstream reviewed it alongside the Section 1 bullet and directed that it stand. A reader should take its opening clause — that whether the platform *can* power the OAC is settled from the CID — as the capability question that paragraph goes on to distinguish from consent, and not as a statement that the CID alone releases `OAC_PWR_EN`.

- **Section 11.1's closing paragraph on the admission decision is corrected the same way**, and with it the summary paragraph of `specification/README.md`, the CID overview in `management/README.md`, and the one-line framing in `cid/specification/README.md`. None was listed in the review, and all four carried the same looseness: the CID settles compatibility, which is a precondition and not a licence.

- **Section 11.5.7's "no limit on the number of replacements within O3" is attributed to a party.** The sentence now says what it was always about — the OAC shall not refuse a replacement on the ground that it has already accepted one, and counts nothing — and says that this is not a licence for the upstream management controller to write without end, the bound of Section 11.1 being on the controller. Without the attribution the two statements read as a contradiction introduced by the new requirement. Neither obligation changes.

- **Section 5.2.1 presents link subdivision as one case of a class, not as the class.** The paragraph on the operational configuration the platform selects led with subdivision and read as though it were the only such setting. The initial power set points of Sections 10.3 and 10.4 are of the same kind, and the class is open: any setting an OAC supports in more than one configuration, and that only the platform can choose between, belongs there, whether the field carrying it is OCP-defined or vendor-defined under the `pen.` namespace.

- **Section 5.2.3's opening is rewritten.** It began by asserting that a platform environment is not fully describable by an OCP-defined registry, which stated the conclusion before the reason and read as a claim about platforms rather than about registries. It now says what was meant: what an OAC needs to be told about its slot depends on what the OAC is, a registry common to all OACs can carry only what is common to all of them, and the `pen.` namespace exists to carry the remainder.

- **Section 8.4 no longer says Section 11.1 "defines the full sequence."** Section 11.1 defines the sequence within Operational State O3 and supplements the initialization and discovery sequence rather than restating it. The complete sequence is defined in the OCP Open Adapter Card Base Specification, which Section 8.4 now names.

- **Table 11.1-1's state 3 row says what state 3 means operationally.** It read "Do not proceed. Nothing has been accepted. The controller returns to step 3 and composes an Assignment" — a disposition, but no account of what the state covers, and the branch it named was unreachable at step 6, where step 4 has already written an Assignment. It now says that this is the OAC's default state and what it reports from management controller reset onward, that nothing has yet been accepted *or rejected*, and that the OAC is therefore either awaiting an initial Assignment or still validating one it has received — with the controller's disposition given separately for each case. Table 11.4-1's state 3 initialization cell is restated to match; it previously said "No Assignment has been received," which contradicted the same cell's "until an Assignment has been accepted or rejected."

- **Four sequence steps in Section 11.1 expand "the controller" to "the upstream management controller,"** as do the state 4 row of Table 11.1-1 and the new paragraphs. The review named steps 2, 3, 4, and 5; step 5 is the OAC's validation step and contains no reference to the controller, so step 6 was expanded in its place — it carried the one remaining bare use in the sequence.

- **Section 11.4 says how far a controller can close the identity gap, and where it cannot.** The paragraph noting that the sensor reports the condition of a configuration and not its identity previously ended on the gap and was followed by a Work in progress note flagging it. Removing the note without saying anything would have left the gap unmarked, so the paragraph now bounds it. Before the latch the gap is closable: a controller that needs to know the configuration in force is the one it composed writes that Assignment, and Section 11.5.7 requires the OAC to accept it as a replacement and report the outcome of the replacement alone. After the latch it is not, and the specification says so — Section 11.5.7 makes acceptance of a write to a latched OAC a recommendation rather than a requirement, and Section 11.3.4 already records that the sensor does not distinguish acceptance of a byte-identical write from refusal of a differing one. No requirement changes; what changes is that the limit is now stated where a reader meets the sensor.

- **Two notes are retained with their open question struck.** Section 11.5.7's note on the meaning of "primary power removed" against the O-state machine drops its cross-reference to the withdrawn Section 11.5 work in progress note; the ambiguity it records is unchanged. Section 12's note that a platform may legitimately budget an OAC below its own `opl_eff_w` keeps that statement and drops the question it appended about whether the OAC shall report operating in a degraded band. That question is now unrecorded in the specification. It was dropped at the workstream's direction and is not thereby answered.

### Removed

- **Seven notes are deleted outright, and they are not all of a kind.** Two in Section 7.7 were drafting history: `required` was once advisory, and a third response class named `informational` once existed. The remaining five recorded open questions rather than history, and each is disposed of differently. The Section 11.1 note and the Section 11.4 **Work in progress** note both flagged the configuration-identity gap; Section 11.4's prose now states how far the gap closes and where it does not, so the flag is replaced by an answer rather than dropped. The Section 11.3.4 note pointed at the rejection code table withdrawn in revision 7 and had nothing left to point at. The Section 12 note flagged the PLDM power effecters as undefined; **the identical question remains flagged at Section 10.4**, where it is in scope, so removing the Section 12 copy loses nothing. The Section 11.5 note is the one removal that changes the section's standing, and it is called out in the summary above.

- **Two Work in progress notes remain**, at Section 9.4 on the `response` key vocabulary and at Section 10.4 on the PLDM power effecters this specification cites but does not define, together with one historical note at Section 6.4 on the withdrawn `definition_revision` staleness check. All three were left in place deliberately; the review named four sections and these were not among them.

- **The specification, `templates/README.md`, and `management/README.md` drop "reporting itself as latched."** All three described a persisted Assignment as making an OAC in a new chassis report itself latched, which is not something the sensor can say — Section 11.5.1 now states that latching is a property of the Assignment and not a sensor value. What the stale OAC reports is a valid configuration, which is why the new controller leaves it alone: the same hazard, stated in terms a reader can check against the state set.

- **`management/pdr/OAC-PDR-Reference-v0.9.md` Section 9.5's state 3 row is restated** to match Table 11.4-1. It read "No Assignment has been written. The post-reset default," which misses the still-validating case and the shadow-record restore. The PDR Reference is informative and cites OAC-SCD-SPEC as governing, so this is an alignment rather than a change of rule; it is recorded in that directory's `CHANGELOG.md`.

### Porting Notes

| If you | Then |
|--------|------|
| Implement an upstream management controller | Confirm your step 6 handling bounds its retries. The bound covers the state 3 re-read and recompose and the recoverable state 4 rewrite; if either path loops with no attempt limit and no timeout on the sequence, add one. Terminating without asserting `OAC_PWR_EN` is now mandatory on exhausting the bound. The two terminal dispositions — state 2, and the state 4 route where the Definition violated rule 3 of Section 7.6 — are not retries and shall not be made into one |
| Implement an OAC | Confirm your SCDA Acceptance State Sensor reads state 3 from management controller reset onward, and not some other value, until an Assignment has been accepted or rejected. One reset is exempt: if you implement the recommended shadow record of Section 11.5.3 and restore a valid one under Section 11.5.5, report the state of the configuration you restored — state 1, or state 4 where a `required` field in effect was left to a sentinel default — and not state 3 |
| Read `unassigned` in Section 11.5 as a distinct state | It is state 3, Not Configured. Section 11.5.1 now says so. No behavior changes; the name was always shorthand |
| Branched on a rejection code | Unchanged from revision 7 — rejection reporting remains a vendor matter and Section 11.3.4 remains the account of it |
| Rely on anything else in the document | No action. Every other change in this revision is editorial |

---

## [0.9] — 2026-12-02 — Workstream review revision 7

In-place revision of the v0.9 document. The version identifier is unchanged. No field identifier is renumbered, and the Definition and Assignment document structures are untouched.

One change, of scope rather than of content: **rejection reporting is withdrawn from this specification in its entirety.** Section 11.5, Rejection Reporting, is deleted, together with the rejection code table it carried and every citation of a code elsewhere in the document. The specification now says nothing about how an OAC reports a rejection. That is left to the OAC vendor.

The workstream withdrew the section on two grounds. The first is that no mechanism had been agreed. Section 11.5 defined what an OAC reports and the vocabulary it reports in, but not how the report reaches the upstream management controller; it said so itself, in a Work in progress note naming a PLDM sensor as the expected direction and leaving the transport open for resolution. A vocabulary published ahead of its transport invites each implementation to choose its own and call itself conformant. The second is that rejection reporting bears on every OAC management file and not on SCD alone, which makes it a facility the OAC Base Specification is better placed to establish. The subject may return with a future release of that specification, at which point SCD would adopt what the Base Specification defines rather than carry a parallel vocabulary of its own.

**Breaking for an OAC vendor or a controller that implemented the rejection code table.** The three compliance obligations the table carried are removed from Section 14 and no longer bind. An OAC that continues to report the former codes is not thereby non-conformant — nothing in revision 7 forbids a vendor mechanism, and the former codes are an available shape for one — but it is reporting a vendor facility, not a specified one, and a controller shall not expect the same codes from a second OAC. Any controller logic that branched on a rejection code shall be rewritten against the SCDA Acceptance State Sensor of Section 11.4 and, where it needs more than that sensor gives, against whatever the OAC vendor provides.

**Not breaking for the validation model, the acceptance model, or the energization decision.** Every obligation to *reject* is unchanged, as are the order of the checks in Section 11.3.1, the atomicity of Section 11.3.2, and the SCDA Acceptance State Sensor. The sequence of Section 11.1 never turned on a rejection code: it turns on the sensor, and it still does.

### Removed — Section 11.5, Rejection Reporting

- **The section and Table 11.5-1 are deleted.** The table defined twenty-one rows: seventeen named codes, two values (`0x08`, `0x0D`) retired to Reserved at revision 2, a Reserved range `0x13`–`0x7F`, and a vendor range `0x80`–`0xFF`. Nothing in it was found to be incorrect; the withdrawal is a judgment about what is ready to specify.
- **The withdrawn material remains retrievable from git history at commit `e121097`,** the last commit carrying it, and is preserved outside the published repository together with an inventory of every citation removed and notes for a future reviver.
- **Twenty-one passages elsewhere in the specification cited the section, the table, or a specific code, and all twenty-one are edited.** Three of them were Section 14 compliance rows and are deleted outright, as below. The remaining eighteen fall into two groups of nine. In nine, the passage described a rejection that occurs, and the code is struck from it while the rejection itself survives: Section 8.1's `FileMaximumSize` rule and the Table 8.1-1 state 4 row, Sections 10.3 and 10.4, Table 11.1-1's state 2 row, Table 11.4-1's state 2 row in two places, Section 11.5.7's while-latched bullet, and Annex A's worked example. In the other nine, the passage reasoned *about* the vocabulary rather than invoking it, and is restated without one: Section 1's in-scope and out-of-scope lists, Section 6.4's note on the withdrawn revision check, Section 7.6 rule 3's account of why a Definition defect is not an Assignment rejection, Section 7.7 on a defaulted `required` field, Section 8.1's statement of how acceptance is reported, Section 9.3's cross-reference to the key validity check, Section 11.4's prose on state 4, and Section 11.5.7's note that a second Assignment written before the latch is not an error.
- **Section 1 gains an out-of-scope bullet** naming the reporting of a rejection, and any vocabulary in which a cause might be named, as outside this specification. Its in-scope list drops "rejection reporting" and its existing out-of-scope telemetry bullet is narrowed to except the SCDA Acceptance State Sensor of Section 11.4 and the file sensors of Sections 6.3 and 8.1.
- **Section 14.1 loses two OAC rows** — "Report a rejection code per Table 11.5-1" (Mandatory) and "Report the field identifier at which validation failed" (Recommended). **Section 14.2 loses one controller row** — "Treat an unrecognized vendor rejection code as a generic rejection" (Mandatory).
- **One cross-reference had to move rather than simply drop a code.** Table 8.1-1's state 4 row cited the code table for the obligation to reject an oversize Assignment. The nine checks of Section 11.3.1 are a closed list and none of them is a size check, so the row now points back at Section 8.1's own `FileMaximumSize` rule, stated earlier in the same section, rather than at Section 11.3.

### Changed — the templates and one example

- **The authoring `$comment` strings carried the codes too, and are swept on the same terms.** `templates/OAC-SCDA-TEMPLATE.json` dropped four citations — an unknown key, an assigned sentinel, a JSON `null`, and a contradictory power pair — and the sentence saying the withdrawn revision-check code was "retired to Reserved," which means nothing with no table behind it. `templates/OAC-SCDD-TEMPLATE.json` dropped the power-pair citation from the `ocp.initial_power_max_w` descriptor. Every obligation those comments stated survives; only the code is gone. The documents themselves are unchanged and still validate.
- **`examples/OAC-SCDA-0.9-TripleB-Slot5-x8x8-Sparse.json`'s `description`** said a set point above the budget "would be refused with code `0x10`." It now says it would be refused. No assigned value changes.
- **Five READMEs drop the same citations from their prose** — `management/README.md`, `management/scd/README.md`, and the `specification/`, `templates/`, and `examples/` READMEs. All five cited the cross-field power code, and each now says instead that the violation is a cross-field failure under Section 11.3.1 and that the whole Assignment is rejected. Three carried a second citation: `management/scd/README.md` said there is "no rejection code for an absent key" and now says an absent key is not a validation failure, `templates/README.md` drops the `null` code, and `specification/README.md`'s Section 11 summary replaces "the rejection code table" with "rejection reporting as a vendor matter."

### Added — Section 11.3.4, Reporting of a Rejection

- **A short statement replaces the withdrawn section,** placed inside Section 11.3 where validation and rejection are defined rather than at the position the withdrawn section held. It states that this specification defines no mechanism by which an OAC reports why it rejected an Assignment and no vocabulary in which a cause could be named; that rejection reporting is defined by the OAC vendor; and that an OAC providing none is conformant.
- **It names the SCDA Acceptance State Sensor of Section 11.4 as the only reporting mechanism this specification defines.** State 2 establishes that a rejection occurred. It does not establish which check of Section 11.3.1 failed, or at which field. A controller needing that detail obtains it from the OAC vendor's facility, and shall not assume a second vendor provides the same one.
- **It records the one rejection the sensor does not cover.** Table 11.4-1 requires an OAC already holding an accepted configuration not to move to state 2 on a rejection, so the refusal of a differing Assignment written while latched — which Section 11.5.7 requires — leaves the sensor reading unchanged. Under the withdrawn section that case had a code to report it and now has nothing, which is a real narrowing and is said plainly rather than left for a reader to derive: a controller writing to a latched OAC confirms the outcome by reading back the state it expected, and anything more is a vendor matter. No normative requirement changes; the gap was created by the withdrawal, not by this paragraph.
- **It states explicitly that nothing in it weakens Section 11.3.** The obligations to validate in the stated order, to reject on the first failure, and to reject in whole are unchanged, as is every specific obligation to reject stated elsewhere in the document. Only the reporting is left open.
- **It carries a Work in progress note** recording that an earlier revision defined a code vocabulary, that the workstream withdrew it rather than publish a vocabulary with no agreed mechanism behind it, and that Section 11.3.4 is where the subject would attach if a future OAC Base Specification release establishes it.

### Changed — Section 11.6 becomes Section 11.5

- **Latching, Re-application, and Re-negotiation moves up from 11.6 to 11.5,** and its subsections from 11.6.1–11.6.7 to 11.5.1–11.5.7. **Table 11.6-1 becomes Table 11.5-1** (Assignment Survival) and **Table 11.6-2 becomes Table 11.5-2** (Cache Copies and Required Survival Behavior). There is no collision with the withdrawn Table 11.5-1, which no longer exists.
- **Every cross-reference is updated** in the specification and in the two READMEs that cited a Section 11.6 subsection, `management/README.md` (11.6.7) and `management/scd/templates/README.md` (11.6.4). Entries in this changelog recording earlier revisions are left as written: they are a record of what those revisions said, and revision 7 supersedes them rather than rewriting them. The same treatment the revision 2 entry gave the 11.4/11.5 swap, which it recorded rather than rewrote.

### Changed — the validator's codes are its own vocabulary

- **`validate-scd.py` and `test-validate-scd.py` change in documentation only. No check is added, removed, or altered, no exit status changes, and no test case changes.** The self-test still runs 62 cases and every shipped example still validates clean.
- **The codes the tool prints are relabelled as a tool-internal diagnostic vocabulary.** They were the withdrawn rejection code table until this revision; they were kept because a diagnostic tool needs a stable way to name a finding and because the self-test asserts on them. `validate-scd.py`'s module docstring and the caveat in `tools/README.md` now say that a code is this tool's name for a defect and never what a conformant OAC reports, and point at Section 11.3.4; `test-validate-scd.py`'s docstring points at `validate-scd.py` for the same account.
- **`tools/README.md` gains a second caveat** distinguishing Definition-side findings, which no OAC ever rejects, from Assignment rejections. The table never covered the former; the tool reuses the nearest code for them, and what such a finding tells a controller is that the OAC is non-conformant under Sections 7.6 and 11.2.1.

### Changed — the two companion documents that cited the vocabulary

- **`management/pdr/OAC-PDR-Reference-v0.9.md` Section 9.4's note on an oversize Assignment** drops its citation of the size-limit code and states the outcome directly: an oversize Assignment is rejected outright, and is neither wrapped nor truncated. **Section 9.5's prose on how state 4 is misread** drops "with a code" from its description of a rejected malformed Assignment. Those were the only two citations in that reference; see its own changelog.
- **`management/metadata/specification/OAC-Metadata-Specification-v0.9.md` Section 5.2** explained why `schema_version` is tolerant there and strict here by saying that an unsupported SCD version "is answered `UNSUPPORTED_SCHEMA_VERSION`." That code no longer exists, so the sentence now names the behaviour instead of the code, as does the matching note in that directory's `README.md`. Nothing in the metadata model changes; see that directory's changelog.

---

## [0.9] — 2026-12-02 — Workstream review revision 6

In-place revision of the v0.9 document. The version identifier is unchanged. No field identifier is renumbered, no rejection code is added or changed, and the Definition and Assignment document structures are untouched.

One substantive change, closing a gap left open by revision 5 — and then, in the course of writing it down precisely, three more rules that the first one forced into the open. Revision 5 made a defaulted `required` field a stop at step 6 of Section 11.1, which is correct for every field classified `required` — but nothing in the specification required a field carrying a *sentinel* default to be classified that way. A Definition could legally flag `sentinel_default` on a field classified `optional`; a controller omitting that field would leave the OAC holding a value meaning *not assigned*, no `required` field would have been defaulted, the SCDA Acceptance State Sensor would report state 1, and the slot would energize. That is the failure revision 5 set out to prevent, reached by a different route.

Writing the fix exposed a second gap, this one documentary. The validator has always excluded a `required` field whose `applies_when` predicate is unsatisfied from the state 4 determination, and the self-test has always asserted it, but no revision of the specification said so. Revision 6 says it, in Section 7.9, under the term *in effect*, and the new requirement is scoped by it. The scoping is load-bearing rather than cosmetic: an unscoped prohibition on holding a sentinel deadlocks the slot, because rule 4 forbids the controller to assign a sentinel and a gated field whose predicate is unsatisfied is not part of the configuration, leaving no Assignment that could ever reach state 1.

Stating that term in full then exposed two more defects in the gating construct itself, both of which revision 6 closes: nothing forbade a `applies_when` *chain*, where the governing field is itself gated — which made the specification and the validator disagree about the resulting state, and admitted cycles — and nothing said whether a value assigned to a field that is not in effect is still validated. Section 7.5's bounds rule had a parallel hole, in that it required `min` and `max` to be declared as a pair without requiring the pair to describe a non-empty range.

**Breaking for an OAC vendor whose Definition flags `sentinel_default` on a field not classified `required`,** chains `applies_when` through a field that is itself gated, or declares `min` above `max`. No shipped example does any of these; every sentinel-defaulted field in the repository was already `required`, no Definition chains a gate, and no range is inverted. All three are tightenings of what the specification permits rather than changes to what it describes, and `validate-scd.py` reports each one. A Definition that violates any of them is non-conformant: the upstream management controller treats the OAC as non-conformant and does not compose an Assignment.

**Not breaking for a conformant controller or a conformant OAC,** with one qualification. Under a Definition that satisfies the three rules above, every requirement added here was already implied and observable behaviour is identical to revision 5. The qualification is Section 7.9's statement that a value assigned to a field not in effect is validated and may be rejected even though it will be ignored. That was previously unstated rather than stated otherwise, and the validator has always behaved this way, so no conformant implementation should change — but an OAC that had read the silence the other way and skipped validation of such values does change.

### Added — a sentinel default requires the `required` response class

- **Section 7.6 gains a third numbered rule:** a descriptor with `"sentinel_default": true` shall declare `"response": "required"`. The rules that followed are renumbered 4 and 5; no cross-reference addressed them by number, so none broke.
- **The rationale is stated rather than assumed.** A sentinel exists because there is no value the OAC could correctly choose, and Section 7.7 defines `required` as the class whose declared default is a fallback rather than a good answer. A sentinel is the limiting case of such a fallback, so classifying the field `optional` asserts that omitting it is costless about a value that means *not assigned*. Both assertions cannot hold.
- **The rule collapses two conditions into one.** An Assignment may not assign a sentinel, so a sentinel can only be held by omission; once every sentinel-defaulted field is `required`, a sentinel held on a field *in effect* always means a defaulted `required` field in effect, which is always state 4. No path remains by which an OAC holds an unassigned value that the configuration depends on while reporting a valid configuration.
- **No rejection code is defined for a violation,** because the rejection codes of Section 11.5 apply to Assignments rather than Definitions. The consequence follows the pattern Section 11.2.1 already sets for an unresolvable `cid_binding`: the upstream management controller treats the OAC as non-conformant and does not proceed to step 3 of Section 11.1. The two defects are different — one is a disagreement between the Definition and the CID, the other is a defect inside the Definition alone — but the controller's response to them is the same, and reusing it avoids inventing a second failure mode for the same outcome.

### Added — an OAC-side floor independent of the Definition

- **Section 11.4 gains a prohibition:** an OAC shall not report State Set 15 state 1 while holding a sentinel value in any field *in effect*, and where that requirement and a field's response class disagree, the requirement governs and the state is 4. It is stated as a prohibition rather than as a second trigger condition so that the sensor's definition stays single-stranded.
- **It is deliberately redundant** under a Definition conformant to Section 7.6 rule 3. It exists so that a controller reading the sensor is protected even where the Definition it was given was wrong, which the controller cannot always detect in time to matter.
- **Both phase cells of Table 11.4-1's state 1 row** now name the absence of a held sentinel on a field in effect alongside the assignment of every `required` field in effect, so the table and the prose state the same condition in both the initialization and the runtime column.
- **Table 11.4-1's state 4 row and Table 11.1-1's state 4 row** are widened to match. State 4 now names both routes to it — a defaulted `required` field in effect, and a sentinel held on a field in effect that a non-conformant Definition classified `optional` — and Table 11.1-1 records that the second route has no recovery by replacement Assignment, since the controller has no field to supply and terminates instead of retrying.

### Added — Section 7.9 states what "in effect" means

- **Section 7.9 gains a normative definition.** A field is *in effect* when it carries no `applies_when`, or when it carries one whose predicate the configuration the OAC holds satisfies. A field not in effect is not part of that configuration: its `response` class is not evaluated, and a sentinel held on it does not prevent state 1.
- **The exclusion itself is a documentation change rather than a behaviour change.** `defaulted_required_fields()` has implemented it since the function was written and the self-test has asserted it; no revision of the specification had stated it. The two rules below, however, are new normative constraints, and the first changes what a conformant Definition may contain.
- **A governing field shall not itself carry `applies_when`.** A predicate is evaluated against the value the OAC holds for the governing field, so gating that field in turn makes the value depend on a second predicate and the second on a third — the expression language Section 7.9 was written to avoid, and one that admits cycles no evaluation order resolves. Chaining was not merely undesirable: the specification and `validate-scd.py` disagreed about the state a chained Definition produces, because the specification evaluates the predicate against the configuration the OAC *holds* while the tool evaluates it against the value the Assignment *carries*, and for a gated governing field those differ. Forbidding the chain makes them agree by construction. A Definition declaring one is non-conformant, with the consequence of Section 11.2.1.
- **An assigned value is validated whether or not its field is in effect.** Section 7.9 says a value assigned to a field whose predicate is unsatisfied is ignored without error; Section 11.3.1 says an assigned sentinel is rejected `0x0A`. Read together those contradicted each other. Revision 6 resolves it in favour of validation: the checks of Section 11.3.1 apply to every assigned value the Assignment carries, and being in effect governs only what the OAC does with the value once the document is accepted. Validation asks whether the document is well formed against the Definition, which does not depend on the configuration.
- **State 1 and state 4 are scoped by the term wherever they are stated normatively:** Sections 7.6, 7.7, 9.4, 11.1, 11.4, 11.6.6, 11.6.7, 14.1 and 14.2 of this specification, Section 9.5 of the PDR reference, and Annex B's controller procedure. Section 11.1's step 6 prose is included: it read "only state 1 establishes that the Definition's `required` fields were all supplied," which both missed the scoping and omitted state 1's second condition, and now names both. Without the scoping the new prohibition is unsatisfiable on a Definition that gates a sentinel-defaulted `required` field: rule 4 forbids assigning the sentinel, a gated field whose predicate is unsatisfied is not part of the configuration, and state 1 becomes unreachable for as long as the gate is shut. Explanatory passages that narrate a worked example, where every field is in effect, are left unqualified on purpose.

- **`applies_when.equals` is typed.** Table 7.9-1 typed it "any", which left the predicate outside Section 7.5's prohibition on type coercion while every assigned value was inside it. It is now typed as the governing field's declared type, and the prohibition is stated to apply to the predicate exactly as it applies to a value. This was not hypothetical: the comparison in `defaulted_required_fields()` was a bare equality, under which a `true` predicate is satisfied by the integer `1` and a `false` predicate by `0`, so a mistyped predicate silently opened or shut a gate and flipped the reported acceptance state between 1 and 4. The validator now reports the mismatch `0x06` and compares strictly.

### Added — Section 7.5 requires a declared range to be non-empty

- **`min` shall not exceed `max`.** The existing rule required the two bounds to be declared as a pair but said nothing about their relation. An inverted pair is unsatisfiable in both directions at once: every assignment is rejected, and omission holds the field at its default forever, so no controller could compose a valid Assignment against it. It is now named as malformed alongside a bound declared without its partner, and both defects are given the same stated consequence as the other two new rules — non-conformance under Section 11.2.1 — which the existing text left implicit. Annex B step 3a checks for it alongside them.

### Changed — Section 7.7 reconciles the vendor-field rule with rule 3

- **A vendor field carrying a sentinel default is exempt from the "classify `required` sparingly" judgment,** because rule 3 has already made it. As written the two rules could not both be satisfied: rule 3 mandates `required` on any sentinel-defaulted field, while Section 7.7 tells vendors to classify a `pen.` field `required` only where a controller can be expected to know the value — and a field carrying a sentinel is by construction one no generic controller can supply. The escape of dropping the sentinel is closed by rules 1 and 2, which would force a plausible-looking default inside the range, which Section 7.6 calls worse than an obvious failure. Section 7.7 now states the carve-out and replaces it with the stronger obligation it implies: do not place a sentinel on a `pen.` field a generic controller cannot resolve, since the result holds every generic platform at step 6 by construction.

### Changed — what an OAC retains after `DfClose`

- **Section 11.6.6's retained-state row widens** from "whether any `required` field was defaulted" to "whether any field in effect is unassigned — either a defaulted `required` field or a held sentinel", and the prose explains why one bit is not always enough. Under a Definition conformant to rule 3 of Section 7.6 the two conditions coincide and one bit suffices; under one that is not, the Section 11.4 floor binds the OAC even though no `required` field was defaulted, so an OAC shall retain enough to evaluate it — which field holds a sentinel, or a second bit recording that one does.
- **Section 11.6.7** now says that replacement recovers state 4 only where there is a field to supply, and that a state 4 produced by a Definition violating rule 3 is not recoverable that way.

### Added — compliance rows and three validator checks

- **Table 14.1-1 gains three OAC rows and restates two.** Added: declare `response` as `required` on every descriptor flagged `sentinel_default` (7.6); report state 4 rather than state 1 while holding a sentinel on a field in effect (7.6, 7.9, 11.4); do not count a `required` field that is not in effect toward state 4 (7.9). A fourth row stating the same requirement negatively — do not report state 1 while holding a sentinel — was drafted and dropped: with four states, *report 4 rather than 1* already entails it, and two rows for one obligation invite a reader to count two. Restated: the `DfClose` caching row, to match Section 11.6.6's widened retained state; and the state 4 reporting row, scoped to a field in effect and re-cited to 7.9 and 11.4.
- **Table 14.2-1 gains two upstream management controller rows and restates one.** Added: treat a Definition flagging `sentinel_default` on a field not classified `required` as non-conformant and do not proceed to compose an Assignment (7.6); terminate rather than retry where state 4 has no field to supply (7.6, 11.1). Restated: the state 4 stop row, scoped to fields in effect and re-cited to 7.9.
- **`validate-scd.py` reports a rule 3 violation as `0x07 OUT_OF_RANGE`,** which keeps all five Definition-side sentinel findings on one code — a sentinel whose default lies inside its range, a sentinel declaring no min/max, a sentinel on a non-integer field, an out-of-range default not flagged as a sentinel, and now a sentinel not classified `required`. The Assignment-side violation of rule 4 keeps its own code, `0x0A SENTINEL_ASSIGNED`. The detail string carries the meaning, since `OUT_OF_RANGE` reads oddly for a response-class defect. As with the other Definition-level findings, the code is a tool convenience — the specification's consequence for a non-conformant Definition is non-conformance, not rejection.
- **Four further checks.** Two are `0x07`: a field whose `applies_when` names a governing field that is itself gated, and a descriptor declaring `min` above `max`. Two are `0x06 TYPE_MISMATCH`: an `applies_when.equals` that is not of its governing field's declared type, and a `min` or `max` that is not an integer. The gating check is what makes the tool and the specification agree about chained gates rather than diverge; it also catches a field gated on itself, which is the degenerate cycle. The bounds check closes a latent crash — the range comparison that follows it would raise rather than report on a string bound.
- **The validator implements no Section 11.4 floor, deliberately.** Any Definition that could trigger the floor is already reported `0x07` as non-conformant, and a conformant gated sentinel correctly yields state 1 under Section 7.9, so a floor in the tool would be unreachable code standing in for a requirement that binds an OAC at runtime rather than a document at authoring time.
- **`test-validate-scd.py` gains ten cases, taking the suite from 52 to 62.** Seven are negative: `sentinel_default` on a field classified `optional` and on one declaring no `response` at all; `applies_when` naming a field that is itself gated; `applies_when.equals` declared as the wrong type for its governing field; a non-integer bound; `min` above `max`, applied to the sentinel-defaulted field on purpose, because on any other field an inverted range also puts the default outside it and the case would prove nothing about the bounds check; and one non-regression case asserting that an `optional` field explicitly flagged `"sentinel_default": false` is clean, which fails if the rule 3 check is ever widened to the response class alone. Three cover the gated sentinel end to end: that it is a conformant Definition, that a conformant Assignment still reaches state 1 under it, and that the same sentinel is counted toward state 4 once the field is in effect. Every case that asserts a rejection was mutation-tested and fails when the check it covers is disabled. The two that assert a *non*-finding cannot fail that way, by construction — disabling a check can only remove findings — and are guards against a check being added or widened; they fail under that mutation instead. No existing assertion changed.
- **The three gated-sentinel cases are labelled as non-regression guards rather than tests of sentinel logic,** because there is no sentinel logic to test: under a conformant Definition "holds a sentinel" and "is a defaulted `required` field in effect" are the same condition, and under a non-conformant one the Definition is rejected before any state is computed. They fail if anyone later special-cases a sentinel in either direction.
- **Annex B's controller procedure** gains the two new Definition checks at step 3a, states at step 3b that the governing field is never gated and the predicate therefore always determinate, and records at step 9 that a persistent state 4 with nothing left to supply is a defect in the Definition on which the controller terminates rather than retrying.
- **No shipped example changed,** because none violated any of the three new rules. The SCDD template's `$comment` on `ocp.slot_id` gains a sentence stating the sentinel/`required` pairing and its `applies_when` stub gains one stating the no-chaining rule; both descriptors are otherwise unchanged.

---

## [0.9] — 2026-12-01 — Workstream review revision 5

In-place revision of the v0.9 document. The version identifier is unchanged. No field identifier is renumbered, no rejection code changes meaning, and the Definition and Assignment document structures are untouched — a document that validated against revision 4 still validates, byte for byte.

Three changes, all of them about what happens *around* the documents rather than inside them: a sensor is renamed, a response class acquires teeth, and the Definition stops being FRU data. Two editorial changes accompany them: the PDR citations are rebased onto the DMTF specification that now carries the PDR definitions, and Annex C becomes a pointer to a consolidated reference.

**Breaking for an upstream management controller.** A controller built to revision 4 energized the slot on acceptance. Acceptance is no longer sufficient. A controller that does not read the SCDA Acceptance State Sensor before asserting `OAC_PWR_EN`, or that proceeds on any state other than 1, is non-conformant. It will also fail to find the Definition, which has moved from PLDM for FRU Data to PLDM for File Transfer.

**Breaking for an OAC** only in its File Descriptor PDR and its retrieval path. The Definition's `FileClassification` changes value and the file is served by file transfer rather than as FRU data. Nothing about what the Definition *contains*, how it is encoded, or how it is sized changes, and the OAC's own validation and acceptance behaviour is identical to revision 4 — including the fact that it still does not reject an Assignment omitting a `required` field.

### Changed — the Configuration State Sensor is renamed

- **"Configuration State Sensor" becomes "SCDA Acceptance State Sensor"** throughout, in Sections 8.1, 11.1, 11.4, 11.6, 14.1, 14.2, and Annex C. DSP0249 State Set 15 and all four of its state values are unchanged; this is a naming change only, and an implementation needs no code change to follow it.

  The old name said which *subject* the sensor concerned and left the reader to work out which document it reported on. There are two SCD documents and only one of them is ever written, so a sensor named for "configuration" invited the reading that it described the OAC's configured state in general. It does not. It reports the disposition of the Assignment that was last written, and the new name says so. Section 11.4's heading moves from "Configuration State Reporting" to "SCDA Acceptance State Reporting" for the same reason.

  Historical entries in this changelog retain the old name. Renaming them would misrepresent what those revisions said.

### Changed — a defaulted `required` field now blocks energization

Revision 4 made `required` advisory: the under-configured case was reported and the controller was told to decide for itself whether the defaulted values were acceptable. That left the energization decision undefined in the one case where it mattered most. It is now defined.

- **Section 7.7 is rewritten.** An Assignment that omits a field the Definition marks `required` is still not *rejected* — Section 11.3 validation remains atomic, no rejection code is added, and the OAC's behaviour is unchanged. What changes is the obligation on the other party: the OAC reports State Set 15 state 4, *Missing Configuration*, and **the upstream management controller shall not energize the slot on that reading**. The section also gains explicit guidance that marking a field `required` has a cost, and that a `pen.<IANA PEN>.` field a generic controller cannot be expected to know should be classified `optional` — a required vendor field is a bricking mechanism for any controller that has never heard of it.

- **Section 11.1 gains a step.** The sequence is now steps 0 through 8, of which 0 through 7 occur entirely within O3 and step 8 is the latch on the O3 to O4 transition. New step 6 reads the SCDA Acceptance State Sensor; `OAC_PWR_EN` is asserted at step 7 and only on state 1. **Table 11.1-1** gives the disposition of each of the four states: 1 proceeds, 2 terminates, 3 and 4 return to step 3 with something supplied or negotiated. State 2 is unrecoverable because the Assignment was wrong; 3 and 4 are recoverable because the Assignment was merely incomplete.

- **Section 11.6.7 is retitled** from "Writing While Latched" to "Replacing an Assignment" and gains a *Before the latch* half. An OAC shall accept a further Assignment at any point before the latch and apply it in place of its predecessor. A replacement is a new document validated on its own terms, not a patch: fields it omits take their declared defaults whether or not an earlier Assignment set them. This is the recovery path step 6 depends on, and revision 4 had no section stating it. The section number is unchanged so that existing cross-references remain valid.

- **Section 11.4** now explains why the two parties reach different conclusions from the same document, and Section 9.3's empty-Assignment paragraph notes that an empty Assignment energizes the slot only where the Definition declares no `required` field. Section 9.4 gains "Sparseness binds the OAC, not the upstream management controller."

- **Compliance tables.** Section 14.1 gains a row requiring an OAC *not* to condition its own behaviour on reporting state 4 — the gate is at the controller, not on the card — and a row requiring it to accept a pre-latch replacement. Section 14.2 replaces one row with two: assert `OAC_PWR_EN` only on state 1, and treat state 4 as a stop to be cleared by a replacement Assignment written while the OAC is still in O3.

### Changed — state 4 is no longer described as an acceptance

**No conformance requirement changes.** No disposition changes, no requirement is added or withdrawn, and the OAC's behaviour is untouched; two `shall` sentences are restated in different words to the same effect. What changes is how state 4 is characterized, in Table 7.7-1, Sections 9.3 and 9.4, Section 11.1 and Table 11.1-1, Section 11.4 and Table 11.4-1, Table 14.1-1, and Annex A.4.

- **The word "accepted" no longer describes a state 4 outcome.** The tables previously opened the state 4 row with "the Assignment was accepted, but…", which put the reassurance first and the deficiency second. An implementer skimming the table read approval. The rows now open with the verdict: **no valid configuration is in force**. The document was not rejected — that is still true, still load-bearing for the atomicity of Section 11.3, and still stated — but it is stated as the absence of a rejection rather than as an acceptance.

- **Section 11.4 states the distinction outright.** "The absence of a rejection is not a verdict that the configuration is valid. State 4 is that verdict, and it is a negative one." Nothing in the specification previously said this in one sentence; it had to be assembled from Section 7.7, Table 11.1-1, and the step 6 prose.

- **Two sentences are withdrawn.** Table 11.4-1's "The OAC would latch if asked to; it would not latch the configuration it asked for, and the upstream management controller shall not ask" and its runtime column's "The OAC is configured; it is not fully configured." Both read as though a state 4 OAC were in a serviceable condition that the controller was declining on a technicality. The requirement the first carried — that an OAC does not gate on its own account — is unchanged and remains stated explicitly later in Section 11.4 and in Section 14.1.

  The risk being removed is specific. A `required` field that fell back to its declared default means the OAC is holding a value the Definition said the platform was obliged to supply; `ocp.slot_id` left at its *not assigned* sentinel is the clearest case. That is not a configuration anyone should bring a slot up on, and a specification that calls it "accepted" invites exactly that.

- **Table 14.1-1's reporting row is restated.** It read "Report State Set 15 state 4 when an *accepted* Assignment defaulted a `required` field" — the compliance table is the most-skimmed page in the document, and it carried the discarded framing. It now reads "when an Assignment that was not rejected defaulted a `required` field". Section 14.2's two controller rows already carried the correct framing and are unchanged.

- **Annex A.4's walkthrough loses "and is ready to run."** The annex said the OAC "accepts that empty Assignment and is ready to run, unmistakably under-configured." An OAC holding a sentinel slot identity is not ready to run, and the annex now says it is left under-configured and reports a state that is not a valid configuration.

- **`management/scd/README.md` gains exit code 3.** Its exit-status line had listed only 0, 1, and 2 since the code was introduced, so a reader concluded a state 4 Assignment exits 0 — the precise inference this revision exists to prevent. Pre-existing defect, found during this pass.

- **Supporting material follows.** The same reframing is applied to the PDR Reference Sections 9.5 and 13, `management/README.md`, the root `README.md`, the SCD, specification, templates, examples, and tools READMEs, both JSON templates, Triple C's Assignment comment, and the validator's docstring. The validator's exit codes and its `ACCEPTED 0x00` verdict line are unchanged: that line reports the Section 11.5 rejection-code vocabulary, and the acceptance state is printed beneath it on its own line. All 52 self-test cases pass; two case labels were reworded with no change to what they assert.

### Changed — the SCD Definition is no longer FRU data

- **`FileClassification` for the Definition changes from `FRUDataFile` to `OtherFile`,** and the Definition is retrieved by PLDM for File Transfer (DSP0242) rather than PLDM for FRU Data (DSP0257). Section 6 is retitled "SCD Definition as a PLDM File"; Sections 6.1, 6.3, 14.1, and 14.2 follow. Annex C followed too, and is then replaced wholesale by a pointer in the same revision — see below.

  The reasoning is in Section 6.1 and is a content argument, not a transport one. DSP0257 describes what a part *is* — manufacturer, part number, revision — all of it settled before the card is installed and none of it responsive to the platform. The Definition is the opposite kind of document: an enumeration of choices the OAC is prepared to have made for it, which exists to be answered. An inventory record and a negotiation template are not the same class of content.

  The practical consequence is that the two SCD documents become a matched pair — both Device Files, both described by a File Descriptor PDR, both located through the OAC Metadata file, both opened by `FileIdentifier`, both moved by DSP0242 — differing in direction and write permission and nothing else. A controller implements one retrieval mechanism for one exchange instead of two.

- **The CID is unaffected and remains FRU data,** classified `FRUDataFile` and retrieved per DSP0257, because the CID genuinely is an inventory of what the card has on its connectors. It is now the only OAC management file that is: the OAC Metadata file is reclassified `MetaDataFile` and retrieved by DSP0242 in the same round — see [OAC-METADATA-SPEC](../metadata/specification/) and its [CHANGELOG](../metadata/CHANGELOG.md), revision 4. The asymmetry is deliberate and is now stated in all three specifications so that a reader encountering one does not generalize from it.

- **`FileClassification` describes content; the file characteristic governs access.** Section 6.3 now says this explicitly, because the reclassification invites the opposite inference. The Definition remains a **Fixed Length File**, so its `FileMaximumSize` is still exact, and both of its mandatory sensors — Device File State and File Size Monitoring — are required on exactly the same terms as before. Nothing about how the file is opened, read, or sized changed.

### Changed — examples and tooling

- **Triples B and C are re-cut.** Under the new rule both would have failed to energize, which made them the wrong thing to ship. In both, the vendor field `pen.32473.boot_source` is reclassified from `required` to `optional`, with the reason recorded in its `description` — it is the worked example of the new Section 7.7 vendor guidance. Triple C's Assignment additionally supplies `ocp.initial_power_max_w` and `ocp.link_subdivision.conn2.pcie_primary`, the latter restating the field's declared default, which is how a controller satisfies a `required` field it is content with.

- **The examples coverage matrix loses the row "Sparse Assignment omitting a `required` field"** and gains three in its place: a sparse Assignment omitting only `optional` fields, a `required` field satisfied by restating its declared default, and a vendor field classified `optional` so a generic controller can energize. The omitted-`required` case is no longer something a reference example should demonstrate approvingly.

- **`validate-scd.py` separates acceptance from energization.** It still reports `ACCEPTED 0x00` for an Assignment omitting a `required` field, because that line reports the Section 11.5 rejection-code vocabulary rather than the configuration verdict. It now also reports the SCDA acceptance state, names the defaulted `required` fields, and exits **3** rather than 0 — a new exit code meaning *not rejected, but not energizable*. Exit 0 now means accepted and, where an Assignment was supplied, energizable; 1 and 2 are unchanged.

- **`test-validate-scd.py` gains a third part,** ten cases covering the acceptance state. These could not live in the existing rejection-mutation harness, which structurally cannot reach the state-4 condition because nothing is rejected — a regression there would have been invisible. The suite is now 52 cases.

- **Templates.** The SCDD template's vendor-field guidance now tells an author to classify `pen.` fields `optional` unless every controller can be expected to supply a value, and says what a required vendor field costs. The SCDA template's sparseness guidance distinguishes an omitted `optional` field, which is always safe, from an omitted `required` field, which is not rejected but stops the sequence.

### Changed — PDR citations rebased onto DSP0251

- **Every citation naming DSP0248 as the source of a PDR record format or field now names DSP0251.** DMTF carried the PDR definitions in DSP0248 through version 1.3.1 and relocated them into DSP0251 v1.0.0, *PLDM Platform Descriptor Record (PDR) Specification*, concurrently with DSP0248 v1.4.0. Sections 6.3 and 8.1 are affected: the File Descriptor PDR format, the `FileIdentifier` uniqueness rule, the `EntityInstanceNumber` uniqueness rule, and the `FcWritesPermitted` definition now cite DSP0251. Section 6.3 carries a note recording the relocation so that an implementer working from DSP0248 1.3.1 knows the same records are there.

- **Citations to DSP0248 that concern PLDM monitoring and control behaviour are unchanged** — reading a sensor, and the effecters of Sections 12 and 14. That behaviour did not move.

- **Section 2** adds DSP0251 v1.0.0 to the normative references and advances DSP0248 to v1.4.0.

  No requirement changes. The records an OAC publishes, and every field value this specification fixes on them, are the same before and after.

### Changed — Annex C becomes a pointer

- **Annex C keeps its letter and its heading; its body is replaced by a pointer** to the OAC PDR Reference at [`management/pdr/`](../pdr/). Cross-references into Annex C still resolve, and Annex B — *Composing an Assignment from a Definition* — is untouched.

  Tables C-1 through C-9 duplicated material that OAC-CID-SPEC Annex B and OAC-METADATA-SPEC Annex B also carried in part. The fields most exposed to drift between the three — `ContainerID`, `PLDMTerminusHandle`, and the entity instance numbering that binds a sensor to its file — are shared across all four management files, so they are exactly the fields a reader has to see together. The consolidated reference is informative; this specification continues to carry every requirement, and the open question about the `FileCapabilities` bits no specification fixes is carried forward into Section 12 of the reference.

- **Section 6.3 no longer directs an implementer to Tables C-2 through C-4,** which no longer exist. It names the PDR Reference instead. The three rules that follow in that section — sensor-to-file binding by entity identification, one `ContainerID`, distinct `EntityInstanceNumber` — are requirements and stay where they are.

### Companion changes outside this directory

[OAC-CID-SPEC](../cid/specification/) and [OAC-METADATA-SPEC](../metadata/specification/) each carried a sentence describing the SCD Definition as a FRU Data File alongside their own document. Both are corrected, and both now state why their own document remains FRU data while the SCD documents do not. Neither specification's own classification changes. The repository root README and `management/README.md` pick up the renamed sensor, the new sequence step, and the reclassification.

[`management/pdr/`](../pdr/) is new. It is an informative reference carrying, in one place, all fifteen Platform Descriptor Records the three management specifications require an OAC to publish, plus the two Entity Association PDRs that relate the four files and that no specification carries. It is where Annex C now points.

---

## [0.9] — 2026-11-30 — Workstream review revision 4

In-place revision of the v0.9 document. The version identifier is unchanged. Nothing in the Definition or Assignment document structure moves, no field identifier is renumbered, no rejection code changes meaning, and neither the schemas nor the validator in this directory is touched. One rule changes, and it is a rule about the metadata file rather than about either SCD document.

**Breaking for an OAC that implements no Slot Configuration Data.** Revision 3 permitted such a card to declare neither the `scdd` nor the `scda` role and called the resulting energization-on-the-CID-alone a conformant outcome. That allowance is withdrawn by the OCP workstream. Both SCD roles are now mandatory in every conformant metadata document, so a card built to revision 3 as published at commit `2bc9b78` and shipping no SCD files is no longer conformant. A controller meeting one rejects its metadata document and does not energize the slot.

**Not breaking for any OAC that already implements SCD, or for any controller that already handles one.** Every sequence, transfer, validation, and rejection path is unchanged. What is removed is a branch that led away from them.

### Changed

- **Section 6.3 — "together or neither" becomes "both, always."** An OAC shall declare both the `scdd` and the `scda` role. A metadata document declaring fewer than all three roles is malformed rather than descriptive of a card with nothing to configure, and a controller finding either SCD role absent draws no inference about the card's capabilities — it rejects the document per OAC-METADATA-SPEC Section 8.3.

  The inference this closed in revision 3 stays closed, by a shorter route. Revision 3's concern was that an OAC with no Definition looked identical to an OAC that had failed to publish one; making the absence explicit resolved it. Making the absence non-conformant resolves it as well, and leaves the controller with one path instead of two.

- **Section 6.3 gains the reasoning for the mandate.** An OAC with little to configure is not exempt from the exchange on that account. It publishes a small Definition — Section 7.3 requires the field descriptor array to carry at least one element — and receives an Assignment accepting the declared defaults, which Section 9.3 permits to carry no members at all. The exchange is mandatory; the complexity of what is exchanged is not.

- **Section 8.1's cross-reference** to the two roles now reads that both are mandatory, in place of "declared together or not at all."

- **Section 11.1 step 0 loses its no-SCD branch.** A metadata file that does not declare all three roles is a failure at step 0, which already terminates the sequence. There is no longer a path from step 1 directly to step 6.

- **Compliance tables.** The OAC row reading "or declare neither role" now reads "both roles always." The controller row "Proceed to energization on the CID alone when the metadata file declares neither SCD role" is replaced by "Treat a metadata file that omits either SCD role as malformed, and not energize the slot."

### Companion changes outside this directory

The governing change is in [OAC-METADATA-SPEC](../metadata/specification/), whose own [CHANGELOG](../metadata/CHANGELOG.md) records it as revision 2: `scdd` and `scda` become required members of the `files` object, and the vendor role namespace is withdrawn. The metadata schema, validator, self-test, template, and examples all move with it. This entry records only the consequences for the SCD document.

---

## [0.9] — 2026-11-09 — Workstream review revision 3

In-place revision of the v0.9 document, changing how the two SCD files are discovered. The version identifier is unchanged. Nothing in the Definition or Assignment document structure moves, no field identifier is renumbered, and no rejection code changes meaning.

**Breaking for upstream management controllers.** A controller that locates the SCD files by matching the `FileName` values `OAC_SCDD.json` and `OAC_SCDA.json` against the OAC's File Descriptor PDRs will not work against an OAC built to this revision.

**This entry supersedes the `OemFileClassificationName` → `FileName` entry of the 2026-10-06 revision** on the question of *discovery*. That entry replaced an OEM classification name with a `FileName` string as "the discriminator a controller matched on." Discovery no longer proceeds from either. The half of that entry that stands is the withdrawal of the `OemFileClassification` requirements, which remain withdrawn.

### Changed

- **Sections 6.3 and 8.1 are rewritten around the OAC Metadata file.** An OAC that implements Slot Configuration Data declares the Definition under the `scdd` role and the Assignment under the `scda` role of its metadata file, defined in the new [OAC-METADATA-SPEC](../metadata/specification/). A controller resolves each role to obtain the `FileIdentifier` it reads or writes, and shall not match a `FileName` or rely on PDR ordering to locate either file.

- **The two roles are declared together or not at all**, and this closes an inference a controller previously had to make. Under the old model, an OAC that implemented no SCD presented the controller with no matching record — which is indistinguishable from an OAC that implements SCD and failed to publish the record. The metadata file makes the absence explicit, and a controller finding neither role now proceeds to energization on the CID alone, knowing it was told to rather than guessing.

- **Both `FileName` values remain fixed and are reclassified as descriptive.** `OAC_SCDD.json` and `OAC_SCDA.json` are unchanged, shall be assigned to no other file, and shall be carried as the `file_name` of the corresponding metadata role. They are retained so the files stay identifiable in a PDR repository dump, a firmware image, and diagnostic tooling — not as the mechanism by which a controller finds them.

- **Fallback is prohibited.** A controller whose metadata retrieval fails shall not drop back to a `FileName` match. It would reach the file by a path the OAC never advertised.

- **Section 11.1 gains a step 0** — retrieve and validate the metadata file, resolve the roles — and the sequence now runs 0 through 7. Step 0 carries the same terminate-on-failure force as step 1, and names the no-SCD path: metadata declaring neither role sends the controller from step 1 straight to step 6.

- **A dangling identifier is a malformed metadata document, not a missing file.** A `FileIdentifier` advertised under `scdd` or `scda` for which no File Descriptor PDR exists is handled per OAC-METADATA-SPEC Section 8.3; the slot is not energized. The distinction matters because the two cases warrant different diagnoses: the card said the file was there, and it was not.

- **Section 8.2's `DfOpen` row (step 1 of the write sequence)** no longer describes locating the file by matching `OAC_SCDA.json`. It opens with the identifier the `scda` role advertised.

- **Compliance tables.** The OAC table gains two rows — declare both roles or neither, and assign the two `FileName` values to no other file while carrying them as the metadata `file_name`. On the controller side, the locate-by-`FileName` and open-by-`FileIdentifier` rows are rewritten to resolve the metadata roles, and two rows are added: proceed on the CID alone when neither role is declared, and do not fall back to a name match.

- **Annex C Tables C-2 and C-6** are reworded on the same point. `FileName` is no longer "the discriminator a controller matches on" or "the name a controller matches on to locate the file it writes"; `FileIdentifier` is obtained from the metadata role. Table C-5's *Identified by* row names the `scda` role rather than the name string.

- **Section 2 adds OAC-METADATA-SPEC** to the normative references.

---

## [0.9] — 2026-10-09 — Workstream review revision 2

In-place revision of the v0.9 document, applying the twenty-four review items raised in the OCP OAC workstream review of 2026-10-08. The version identifier is unchanged. Nothing here changes a wire value: the two retired rejection codes are reserved rather than reused, and no identifier, `FileName`, or PDR field is renumbered.

**Breaking against workstream revision 1.** A Definition or Assignment composed against the previous revision may no longer validate — the `string` type and the `max_length` key are withdrawn, `metadata.iana_pen` is withdrawn, and `ocp.initial_power_level_set_w` is replaced by two fields.

### Removed

- **Section 5.2, "Why the Definition Is a Separate Document."** The section argued the two-document model against a strict-selection alternative that no reader of a published specification has in mind. It was a remnant of earlier drafting. Its one durable paragraph — that the OAC frames its own configurable surface — is now a sentence in Section 5.1.
- **The content-allocation test.** The former "does the platform need this value to decide whether to power the OAC at all?" rule placed content by elimination, which answers a drafting question rather than an implementer's. Section 5.2 is now titled *Relationship to the CID* and leads with the OAC Base Specification's own statement of the split — the CID describes the OAC to the platform, SCD describes the platform environment to the OAC — then expands the SCD half: 5.2.1 *What SCD Carries*, organized as platform identity the OAC cannot infer, the conditions the slot provides, and the operational configuration the platform selects; 5.2.2 *What Remains in the CID*; 5.2.3 *Vendor Extension*.
- **Section 10.5, "Reserved Identifiers."** The list of identifiers withdrawn during drafting described the specification's own history rather than any OAC's behavior. Section 7.4 already reserves the `ocp.` prefix for fields Section 10 defines, which makes every withdrawn identifier undefined without enumerating them. The former Section 10.6 renumbers to 10.5; `ocp.link_subdivision` cross-references move with it.
- **The `string` type and the `max_length` key.** A value an OAC cannot validate is a value it cannot act on, and text that labels rather than configures already has `display_name` and `description` to live in. Section 7.5 now reads "There are three types": `integer`, `boolean`, and `enumeration`. Rejection code `0x08 LENGTH_EXCEEDED` is retired to Reserved. The Section 7.4 limit of 128 characters on an *identifier* is unaffected and is now reported as `0x04`.
- **`metadata.iana_pen`.** Informational provenance that no OAC and no controller acted on. Vendor identity already appears where it matters, in the `pen.<IANA PEN>.` prefix of every vendor field. Tables 7.2-1 and 9.2-1 now close their key sets: an OAC shall declare no `metadata` key the table does not define, and vendor metadata belongs in a `pen.`-prefixed top-level key.
- **Annex D, "Items Open for Workstream Resolution."** Collecting open questions at the back of the document separated each from the text it bore on. The six open items are now **Work in progress** notes placed at the section they belong to: Section 9.4 (sparseness and the `required` vocabulary), Section 10.4 (the PLDM power effecters), Section 11.4 (the configuration-identity gap), Section 11.5 (how a rejection code reaches the controller), Section 11.6 (the whole latching model), and Annex C (the unfixed `FileCapabilities` bits).
- **The Foreword's revision-history note.** This is the first public posting of the document; a pointer to porting notes from an unpublished predecessor has no audience.

### Changed

- **Power clamping is replaced by a cross-field rule, and the set point becomes two fields.** The former Section 10.3 defined `applied_cap = min(ocp.initial_power_level_set_w, ocp.max_power_w, opl_max_w)` and forbade rejection on a contradictory pair. A controller that composes a set point above the budget it declared in the same document has made an error, and absorbing it silently leaves that controller believing something false. `ocp.initial_power_level_set_w` is retired in favour of **`ocp.initial_power_max_w`** (Section 10.3, response class `required`) and **`ocp.initial_power_min_w`** (Section 10.4, `optional`, defaulting to the CID `opl_set_min_w`). Both seed the OAC's PLDM power minimum and maximum effecters at entry to Operational State O5 and remain modifiable at runtime. Two relations are now enforced and rejected with `0x10 CONSTRAINT_CONFLICT`: the maximum shall not exceed `ocp.max_power_w`, and the minimum shall not exceed the maximum. Where a field was omitted from the Assignment, the comparison is against the value it defaulted to. Section 11.3.1 gains check 8, *Cross-field feasibility*.
- **A new Section 12, Runtime Power Control.** SCD is one-time configuration per negotiation; everything dynamic goes through the PLDM effecter path. The section states what the SCD values mean once the OAC is running: they are the effecters' starting points, not a ceiling on the effecters' existence, and an OAC shall not permit the power maximum effecter to be raised above `ocp.max_power_w` — it answers an attempt with an error rather than silently clamping, so a controller is never left believing it holds more budget than it does. Former Sections 12 and 13 renumber to 13 and 14.
- **`ocp.max_power_w` now defaults to the CID `opl_max_w`** rather than `opl_emg_w`. A default at the emergency level would throttle every OAC in every conforming slot unless the controller spoke up, which made the field mandatory in all but name and produced the Annex A anomaly of an initial set point above the budget. The obligation moves to the platform instead: a slot that cannot supply `opl_max_w` shall assign the field.
- **`definition_revision` becomes optional and informational in both documents.** Section 6.4 previously made it the sole staleness check, mandatory in the Definition, mandatory to echo in the Assignment, and backed by rejection code `0x0D`. Currency is now established by the re-negotiation model of Section 6.1: a firmware update that changes Definition content resets the OAC's management controller, `OAC_MC_RDY` deasserts, and the exchange begins again from retrieval. A signal edge carries the information that a counter in non-volatile storage was being asked to carry. An OAC shall not reject an Assignment over the value echoed in it, over its absence, or over its presence where the Definition declares none. Code `0x0D` is retired to Reserved. Section 6.2's two paragraphs on generated Definitions and stale stored copies are rewritten around the same model.
- **Sections 11.4 and 11.5 swap.** Configuration State Reporting is now Section 11.4 and Rejection Reporting Section 11.5, because a rejection code is only worth reading once the Configuration State Sensor has said there was a rejection. Table 11.4-1 is now State Set 15 applied to SCD; Table 11.5-1 is the rejection code table.
- **Invalid Configuration is stated more sharply.** State 2 of Table 11.4-1 previously led with malformed and out-of-range documents. It now leads with the case the workstream agreed the state is for: an Assignment that is well formed and structurally conformant but that the OAC cannot operate under — a power budget below what the OAC needs is the worked example — with malformed and invalid-value documents reported in the same state.
- **Section 7.7 is rewritten around what `response` classifies.** "`required` is advisory, not a hard gate" was found confusing in review, and fairly: a field can be genuinely required for the OAC to operate while still not needing to appear in the Assignment, because every field carries a default. The section now states that **`response` classifies the value, not the document**. A `required` field always holds a value, either assigned or defaulted; what the class records is that the default is a fallback rather than a good answer. An OAC still shall not reject an Assignment solely because a `required` field is absent, and the omission is reported as State Set 15 state 4, Missing Configuration.
- **Section 6.3 works from Annex C rather than from prose.** The field-by-field narration of entity identification is replaced by a pointer to Tables C-2 through C-4, with only the three rules that are genuinely requirements — association by entity identification, one `ContainerID` per OAC, distinct `EntityInstanceNumber` per file — retained in the body. Section 8.1 receives the same treatment.
- **Section 5.1 states where SCD sits on the power path.** The previous text said SCD "is not the admission decision" and stopped, which understated it: the OAC shall accept an Assignment before the baseboard energizes the primary busbar and asserts `OAC_PWR_EN`, and an OAC that rejects the configuration it is offered is not powered. The CID settles electrical and mechanical compatibility; SCD settles whether the OAC consents to the slot conditions. Both shall succeed.
- **Section 9.3 distinguishes the empty Assignment from the typical one.** An empty `assignments` object remains valid and still means the controller accepts the declared defaults, but the text no longer presents it as an ordinary outcome — it is a narrow case, reached when a single-OAC platform is content with a sentinel slot identity and the OAC's own power rating.
- **Size limits are 64 KB for both documents, in Sections 13.1 and 13.2.** The former 32 KiB and 8 KiB are replaced: KB rather than KiB, headroom for growth the examples do not yet exercise, and the same figure for both documents because an Assignment composed against a Definition cannot exceed it. The Section 13.1 calibration NOTE is recomputed against the six-field Annex A Definition.
- **Table 7.3-1 keeps `id`, `description`, `sentinel_default`, and `applies_when`,** all of which were questioned in review. `id` is retained because it is the Assignment's key and follows namespace rules that `display_name` does not; `display_name` is a label with no naming discipline and cannot carry that role. The ordering conventions of Section 7.10 are likewise retained, for the consistency they give tooling.

### Fixed

- **Annex A no longer shows an initial power set point above the platform budget.** The anomaly followed from the `ocp.max_power_w` default; with that default corrected and the cross-field rule in place, A.2 declares six fields and A.3 assigns `ocp.initial_power_max_w` at 1800 W against a 2000 W budget. A.4 explains the relation and what rejection would follow from breaking it.

### Artifacts

- **Templates.** `OAC-SCDD-TEMPLATE.json` carries the two new power descriptors, the corrected budget default, the closed metadata key set, and the three-type vendor stub; `OAC-SCDA-TEMPLATE.json` assigns both new fields and instructs the author to reconcile them before transfer rather than relying on a clamp.
- **Examples.** All six SCD examples are revised. Triple B's Assignment now exercises the cross-field power relation; Triple A's description explains why a Definition with no settable power band declares neither new field.
- **Validator.** `tools/validate-scd.py` drops the `string` branch and the retired-identifier list, checks `ocp.` identifiers against a positive Section 10 registry, sweeps both metadata objects against their closed key sets, enforces both cross-field power relations over effective rather than assigned values, and measures both documents minified against the 64 KB limit. The `definition_revision` comparison is removed, with a comment recording that its absence is deliberate.
- **Self-test.** `tools/test-validate-scd.py` grows from 33 cases to 42. Two of them assert that something is *not* reported — cross-connector group-name reuse, and a differing `definition_revision` echo — so that a removed check cannot be quietly reintroduced.
- **READMEs.** All five SCD READMEs are updated for the size limits, the power model, the response-class wording, the optional revision, and the retired keys and type.

---

## [0.9] — 2026-10-06

**Breaking.** Not wire-compatible with 0.7. An implementation conformant to 0.7 is not conformant to 0.9. The single controller-composed SCD document becomes two documents travelling in opposite directions, and the Format Identifier UUID that identified the 0.7 document is retired without replacement.

At a glance:

| Aspect | 0.7 | 0.9 |
|--------|-----|-----|
| Number of documents | One | Two: Definition and Assignment |
| Direction | Controller to OAC only | Definition OAC to controller; Assignment controller to OAC |
| Root key | `oac_scd` | `oac_scdd` and `oac_scda` |
| Relationship to CID | Strict selection over CID content | Independent configuration document with two named bindings |
| Transport | DSP0242 | DSP0257 for the Definition; DSP0242 for the Assignment |
| File identification | Format Identifier `7d1c4e93-6a2f-4b58-9e07-c4a83f52b16d` | File Descriptor PDR `FileName`: `OAC_SCDD.json` and `OAC_SCDA.json`. The 0.7 UUID is retired, not recycled |

The 0.7 model required every configurable attribute to appear in the CID first, because SCD was defined as a selection over CID content. That mis-stated what SCD is for. SCD replaces hardware straps, and a strap does not select from a menu the OAC published — it tells the OAC something the OAC could not otherwise know. Forcing every such value through the CID inflated a compatibility artifact with configuration content, and it meant that adding a vendor-specific field required a change to the CID schema. Specification Section 5.2 gives the full reasoning.

### Added

- **SCD Definition (SCDD)**, published by the OAC as a FRU Data File accessed per DSP0257 and named `OAC_SCDD.json`. It declares every field the OAC will accept, with type, bounds, response class, and a default.
- **SCD Assignment (SCDA)**, written back by the controller as a sparse DSP0242 PLDM file keyed by field identifier and named `OAC_SCDA.json`.
- **Mandatory defaults.** Every field descriptor carries a `default`, with no exemption. This is what makes a sparse Assignment safe.
- **Sparse assignment.** The Assignment carries only the fields the controller wishes to change. Omission selects the declared default and is a complete, valid outcome rather than a partial one. Together with mandatory defaults and advisory `required`, this is what lets a generic controller and an unfamiliar OAC interoperate: an unrecognized field is omitted and its default still fully determines behavior.
- **Sentinel defaults** (`sentinel_default: true`), a default placed deliberately outside `[min, max]` to mean "not assigned." Introduced so `ocp.slot_id` can carry a mandatory default without inventing a plausible-looking wrong answer. A controller shall never assign the sentinel value.
- **Vendor namespacing** via `pen.<IANA PEN>.<field_name>`, requiring no OCP registration. `ocp.` is reserved for the registry in Section 10.
- **`ocp.max_power_w`**, which runs opposite to every other field: the platform describing its own budget to the OAC rather than the OAC describing itself.
- **`definition_revision`**, an opaque monotonic counter the Assignment must echo. A mismatch means the controller composed against a stale Definition and must re-read.
- **`applies_when`**, a single-field equality predicate gating whether a descriptor is relevant. Deliberately not an expression language.
- **Power clamping.** Conflicting power values clamp rather than reject: `applied_cap = min(ocp.initial_power_level_set_w, ocp.max_power_w, opl_max_w)`. There is no cross-field constraint, because no assignable combination is unsafe.
- **Per-connector group-name scoping.** Protocol group names are unique within a connector, not across the document; the binding key is the pair `(cid_connector, cid_group_name)`. Cross-connector reuse is conformant, and Section 14.2 makes accepting it a mandatory controller requirement.
- **Rejection code table** covering eighteen distinct rejection causes plus `0x00 ACCEPTED`, including duplicate-key and null-value rejection. ECMA-404 leaves duplicate-key resolution undefined, so first-wins and last-wins are both wrong answers.
- **A PLDM data model for both SCD files.** Each artifact is now described in the OAC's PDR repository by a File Descriptor PDR per DSP0248, accompanied by sensor PDRs associated to it by matching `EntityType`, `EntityInstanceNumber`, and `ContainerID`: a File Size Monitoring Sensor reporting current size in bytes per DSP0242, and a Device File State Sensor implementing DSP0249 State Set 68 (Device File). DSP0242 makes both sensors mandatory for any file described by a File Descriptor PDR, which this revision now states rather than assumes, and the Assignment carries a third, the Configuration State Sensor of Section 11.5. The `ContainerID` is one value per OAC, shared by every record; `EntityInstanceNumber` is what distinguishes the Definition's records from the Assignment's. The State Set 68 enumerations are mapped onto each file in Tables 6.3-1 and 8.1-1, which also declare the states that shall not be reported: nothing reports wrapping or truncation for either file, because an oversize Assignment is rejected with `0x0E` rather than silently shortened. The Definition is `FileClassification` `FRUDataFile` with `FileCapabilities` permitting no write or modification; the Assignment is `OtherFile` with `FileCapabilities` permitting write and modification. Prior revisions said the Definition was FRU data and the Assignment was a PLDM file without saying how either was to be *found*, leaving a controller to discover them by PDR order. Each file is now identified by the `FileName` field of its File Descriptor PDR, stated normatively in Sections 6.3 and 8.1 and made a compliance requirement on both sides. Annex C gains seven field/value tables covering the new records and is reorganized into C.1 Definition and C.2 Assignment; the existing Table C-2 renumbers to C-5. A new Annex D.6 records that the bit-level encoding of `FileCapabilities` against DSP0248 Table 108 is open for workstream confirmation. Three disambiguations are stated explicitly, because each is a plausible implementation error: the Device File State Sensor reports file state and is not the Configuration State Sensor of Section 11.5; `metadata.definition_revision` and not the sensor remains the authoritative staleness check; and acceptance is never inferable from a size or state reading. `FileCapabilities` on the Assignment advertises what the transfer mechanism permits and does not relax Section 8.1 — an OAC still need not serve a previously accepted Assignment back. DSP0249 is added to the normative references at Version 1.4.0, which is the revision the quoted state sets are taken from.
- **A conformance example.** The third reference example is recast from a multi-group walkthrough into a cross-connector name-reuse case: two connectors each declaring a group named `pcie_primary`. A validator enforcing document-wide name uniqueness rejects it, which is the specific failure it exists to catch. A negative-case self-test accompanies it, asserting that the reuse is *not* flagged.

### Changed

- **The revision is numbered 0.9, tracking the OCP Open Adapter Card Base Specification.** SCD revisions follow the base specification they are written against, so that an implementer reading a base specification revision knows without checking which SCD revision accompanies it. The normative reference moves from base specification v0.7 to v0.9 and OAC-CID-SPEC is cited at v0.9. `schema_version` and `oac_spec_revision` are `"0.9"` in both documents, the specification file and the nine reference examples carry 0.9 in their names, and the validator recognizes 0.9 alone — a document declaring any other `schema_version` is answered `UNSUPPORTED_SCHEMA_VERSION` (`0x0C`). Statements about which CID revision first carried a feature continue to name that revision rather than the current one: the per-group `name` and the removal of `link_subdivision` were introduced in OAC-CID-SPEC v0.8, and a pre-v0.8 CID still cannot satisfy a `protocol_group` binding.
- **Link subdivision moved from the CID into the Definition**, as `ocp.link_subdivision.<connector lowercased>.<group name>`. Subdivision is invisible to the powering decision, so by the placement rule it does not belong in the CID. Both identifier segments are required: drop the connector segment and two reused group names collide, and identifiers are the Assignment's keys.
- **`binding` renamed `cid_binding`**, so a reader encountering it is told immediately which document it reaches into.
- **Response classes reduced from three to two.** `required` is now explicitly **advisory** — a controller that does not recognize a `required` field shall omit it and the OAC shall proceed on the default.
- **Compression became mandatory above a size threshold** rather than purely advisory. Size limits are 32 KiB for the Definition and 8 KiB for the Assignment, measured as transferred.
- **Subdivision mode cardinality is now unbounded.** The 8-modes-per-group limit applied to the CID's `link_subdivision` array and does not survive the move; the Definition's `values` array places no cardinality limit. The companion limit of 8 protocol groups per connector remains normative in the CID.
- **The abbreviation `UMC` is no longer used anywhere.** The upstream management controller is named in full, or called "the controller" where the referent is unambiguous, matching the OAC Base Specification and the CID specification, neither of which abbreviates it. The `UMC` row is gone from the Section 4 abbreviation table.
- **The card is called the OAC, not "the adapter."** Every occurrence across the specification, READMEs, templates, and examples now reads `OAC`, which is what the OAC Base Specification and the CID use for the thing in the slot. "Adapter" survives only inside the proper name *Open Adapter Card*. Compounds collapsed accordingly: "OAC adapter" and "OAC-compliant adapter" are now just "OAC", and Section 14.1 is titled "OAC Requirements". This is editorial — no requirement changed, and no identifier, key, or UUID was touched. Note that "the OAC's management controller" and "the upstream management controller" are different devices; the specification distinguishes them by name at every point where both are in play.
- **The strap-replacement rationale is argued rather than asserted.** Section 1, Section 5.1, and Section 5.2 previously stated that SCD replaces hardware strapping without saying what that buys. They now give the engineering argument: a strapped interface has its width committed at board layout and *n* inputs distinguish at most 2^*n* untyped positional states, so extending it is a pin, a pull network, a board revision, and re-qualification. SCD is bounded by the Section 13 transferred-size limit instead, so an added attribute costs a schema revision and a `definition_revision` increment, and the `pen.` namespace admits vendor attributes without registration or collision. README.md gains a "What this replaces" subsection making the same case. No requirement was added or changed.
- **Section 5.1 no longer implies every OAC carries sixteen PCIe lanes.** The motivating example read "its sixteen PCIe lanes may serve one host as a single x16 link or two hosts as a pair of independent x8 links," which states as a property of the OAC something this specification never requires — an OAC's connector population, protocol mix, and lane counts are declared in its CID and are not constrained to PCIe or to any particular width. The clause is now written generically over a subdividable protocol group, with the sixteen-lane PCIe case retained as an illustration.
- **Section 3.5 now says where the upstream management controller resides.** The definition read "the management processor on the host baseboard," which describes only one of the two topologies the OAC Base Specification permits. It now states that the term denotes a role rather than a location, and cites OCP OAC Base Specification Section 10.2.1: the OAC Management USB 2.0 interface may be routed to a management controller on the baseboard or carrier assembly, which aggregates one or more OACs, or directly to a system-level controller on the primary system board such as the platform BMC, which then provides the functions otherwise required of the upstream controller. Where a baseboard or carrier controller proxies to a system-level controller, the requirements attach to whichever device terminates the PLDM exchange with the OAC's management controller. Editorial — no requirement changed.
- **Section 11.5 now carries a standard Configuration State Sensor instead of a bespoke mechanism.** The section previously recommended that an OAC expose SCD state "as a PLDM state sensor or dedicated command" reporting a `unassigned`/`latched` flag, the definition revision in force, an Assignment digest, and optionally which `required` fields had defaulted. It now requires a state sensor implementing DSP0249 State Set 15 (Configuration State), associated with the Assignment file, and maps the four enumerations onto SCD in Table 11.5-1: Valid Configuration and Missing Configuration are the two states an OAC reporting `latched` per Section 11.6.5 may hold, Not Configured is `unassigned`, Invalid Configuration follows a rejection under Section 11.3 with nothing accepted since, and Missing Configuration reports the case an implementer is most likely to miss — an Assignment that was accepted, and is in force, but that omitted a field the Definition marked `required`, so the OAC is running on a default it did not ask for. That state is the reportable consequence of `required` being advisory, and nothing else surfaces it, since nothing was rejected. The mechanism is mandatory where it was recommended, which makes step 6 of Section 11.1 a defined poll rather than an open question and removes the last use of `ocp.config_apply_timeout_ms`. The Assignment digest is withdrawn: State Set 15 carries no reference to the document that produced the state, so a controller can learn that a valid configuration is in force but not that it is the one that controller composed. Annex D.2 is rewritten around that residual gap rather than around the timing question it previously posed, and Section 11.6.6 now caches the echoed `definition_revision` and a defaulted-`required` flag in place of the digest.

- **Definition retrieval is specified as DSP0257 FRU Data File access, and DSP0220 is dropped.** Section 6.1 previously described the Definition in terms of the DSP0220 FRU File Descriptor Table — a resident flag, a `0xFFFFFFFF` size field — which is not the method this specification uses to discover or retrieve it. It now states what DSP0257 provides: aggregated FRU data is identified and formatted in the context of a FRU Data File, and that context together with the format of DMTF-specified FRU data files is defined in FRU Data File. The Definition shall be accessed by that method and by no other, located through the File Descriptor PDR of Section 6.3. DSP0220 is removed from the normative references and from every section and README that cited it. One discovery mechanism now governs, and it is the same one the sensors and the PDR repository already assumed.
- **Sections 6.1 and 6.4 no longer borrow their mechanisms from OAC-CID-SPEC.** The Definition's file classification was stated "per OAC-CID-SPEC Section 6.5" and its compression flag encoding "using the same flag encoding defined in OAC-CID-SPEC Section 6.4." Neither rule belonged to the CID, and neither now appears: the classification is restated against DSP0257 above and the compression section is withdrawn entirely. The scope exclusion in Section 1 also drops its citation of a CID section number. An implementation of this specification is now complete without recourse to OAC-CID-SPEC, and no SCD requirement can be invalidated by a renumbering of that document — a live risk, since Section 2 cites OAC-CID-SPEC v0.9 while the borrowed section numbers were those of v0.7. References to the CID that remain are structural rather than borrowed: the CID's own content and the platform's powering decision are scope exclusions, `cid_binding` resolution in Section 11.2 genuinely requires the CID, and Section 3 adopts CID term definitions by reference rather than restating them.
- **The Definition is now a stored file rather than a generated one.** Section 6.1 previously classified the Definition as non-resident and dynamically generated, and leaned on that classification for an argument that a stale Definition was impossible. It now recommends that the Definition be held in persistent, non-volatile storage on the OAC, with on-demand generation permitted as the alternative. Storage makes staleness possible, so the argument moves to where it always belonged: Section 6.4 requires `definition_revision` to be incremented whenever Definition content changes, a firmware update included, and an OAC that updates firmware without updating a stored Definition and its revision is explicitly non-conformant. A Definition that *is* generated on demand shall be deterministic for a given firmware configuration, and an OAC shall not return differing content under one `definition_revision` — previously implied by Section 6.4 but never stated.
- **The Assignment's lifetime is stated as a bound, not only as a storage class.** Section 11.6.4 prohibited non-volatile retention of the SCD cache. Sections 8.1 and 11.6.4 now also give the positive rule: the Assignment and anything the OAC decodes from it are held in volatile storage only, and their lifetime is bounded by +12V Aux. The management controller's working copy is aux-powered and the shadow record sits in the primary power domain, which cannot be energized while aux is absent, so removing aux destroys both copies and the OAC comes up `unassigned`. An OAC shall not retain SCD state across removal of +12V Aux by any means. This is the property a controller may rely on, and it was previously only derivable from Table 11.6-2 rather than stated.
- **File identification moves from `OemFileClassificationName` to `FileName`.** Both File Descriptor PDRs previously carried a vendor-chosen non-zero `OemFileClassification` and an OEM classification name — `oac_scdd` and `oac_scda` — as the discriminator a controller matched on. That mechanism is replaced by the `FileName` field of the File Descriptor PDR, a `strASCII` string, set to `OAC_SCDD.json` for the Definition and `OAC_SCDA.json` for the Assignment. A controller matches on that name to locate the record; the entry below on `FileIdentifier` gives the mechanic by which the file is then opened. The `OemFileClassification` requirements are withdrawn from Sections 6.3 and 8.1, from Tables C-2 and C-6, and from the compliance tables on both sides. The JSON root keys `oac_scdd` and `oac_scda` are unaffected and unchanged.
- **The file sensor requirements are restated against DSP0242 Table 4, which keys them to file characteristic rather than to classification.** An intermediate draft of this revision asserted that DSP0242 makes both an associated file size sensor and a file state sensor mandatory for any file described by a File Descriptor PDR. Checked against DSP0242, that is true only of a Regular File or a SerialTxFIFO. For a Fixed Length File the Device File State Sensor is mandatory and the File Size Monitoring Sensor is only recommended, because a controller finding no size sensor may fall back to `FileMaximumSize`, which DSP0242 makes exact for a fixed-length file. Sections 6.3 and 8.1 now report the standard accurately and mark where this specification goes beyond it. The association rule, the one-`ContainerID`-per-OAC rule, and the distinct-`EntityInstanceNumber` rule are each given their own paragraph so that they can be read, implemented, and tested separately; DSP0248's independent requirement that every file within a `ContainerID` carry a unique `EntityInstanceNumber` is cited alongside.
- **The two SCD files are declared as DSP0242 file characteristics.** The Definition is a **Fixed Length File** — read and modify after creation, never appended to, modified only when a firmware update replaces it — so its Device File State Sensor is mandatory per DSP0242 and its File Size Monitoring Sensor is mandatory per this specification, which tightens DSP0242's *should* and gives the reason: the fallback costs a controller an extra PDR lookup and a correctness assumption at exactly the moment it is deciding whether its cached Definition is still good. Because DSP0242 equates a fixed-length file's size to `FileMaximumSize`, the OAC shall now set that field to the Definition's exact transferred size rather than to a padded upper bound, and update it whenever the Definition is replaced. The Assignment is a **Regular File**, since Section 9 permits a sparse document and two Assignments for the same OAC may differ in length; for a Regular File DSP0242 does make both sensors mandatory, so that claim stands where it is now made. `FileMaximumSize` remains a genuine upper bound on the Assignment. The Definition shall not report State Set 68 state 3 (File is at Maximum Size), which DSP0242 advises against for a fixed-length file and which distinguishes nothing on a file that is always at its maximum size.
- **`FileName` identifies; `FileIdentifier` opens.** The previous revision had `DfOpen` taking the `FileName`. DSP0242 requires the `FileIdentifier` — a `uint16` carried in the same File Descriptor PDR, unique relative to the PLDM Terminus ID — as the parameter to `DfOpen`, `DfGetFileAttribute`, and `DfSetFileAttribute`. Sections 6.3, 8.1, and 8.2 now state the two-step mechanic: a controller matches `FileName` to find the record, then opens with the `FileIdentifier` from that record. This specification fixes no `FileIdentifier` value and a controller shall not assume one.
- **The `FileCapabilities` write bits are now fixed rather than described.** Sections 6.3 and 8.1 previously stated the access each file's capabilities bitfield shall permit without naming bits. They now set them. The Definition carries `FcWritesPermitted` = 0, `ExWriteOpen` = 0, and `DataType` = 0. The Assignment carries `FcWritesPermitted` = 1, `ExWriteOpen` = 1, `ExReadOpen` = 0, `FileModify` = 1 for random rather than append-only updates, `DataType` = 0, and `Read Pushed` = 1 — the last three being the combination that obliges the OAC to support the write command, so they are what oblige it to accept the transfer at all. Bit names throughout are the DSP0248 ones. Annex D.6 narrows to the bits still unspecified and asks the workstream to check the names it adopts against the edition of DSP0242 current at the time, since the two specifications have not always named these bits identically.
- **Sensor PDR field values are specified where DSP0242 constrains them.** A File Size Monitoring Sensor for either file sets `BaseUnit` to Bytes and `UnitModifier` to zero; a Numeric instance sets `RateUnit` None, `Offset` zero, and `Resolution` 1.00, and a Compact Numeric instance sets `OccurrenceRate` to No Occurrence Rate. The Definition's sensor should carry no thresholds, which DSP0242 advises against on a fixed-length file. The Assignment's sensor should set `FatalHigh` equal to `FileMaximumSize` for overflow detection, and an attempt by a controller to raise that threshold above `FileMaximumSize` shall be answered `ERROR_INVALID_DATA`.
- **The SCD files are declared a flat set.** Both File Descriptor PDRs shall set `SuperiorDirectoryFileIdentifier` to `0xFFFF`, which DSP0248 defines as "not part of any hierarchy." An OAC that does group its files in a directory shall use the Device File Directory PDR and Entity Association Record that DSP0242 requires, and the one-`ContainerID` rule then names the directory rather than the OAC. Either arrangement conforms; what the specification requires is that the value be common to all SCD records, so a controller that has found one can find the rest.
- **Table 11.5-1 separates initialization from runtime.** Each State Set 15 state now carries two meanings: what it signifies during Operational State O3, before the Assignment latches, and what it signifies at runtime from O4 onward. The distinction matters most at state 2, where an OAC that already holds an accepted configuration shall *not* move to Invalid Configuration on a rejection, and at state 3, where a controller finding Not Configured at runtime shall re-negotiate. Invalid Configuration is also pinned down: its characteristic case is a document that was well formed — it parsed, and its structure conformed to Section 9 — but that carried values which are not valid against the Definition. The formatting was acceptable; the content was not. Not Configured is stated as the default state an OAC shall report from management controller reset until an Assignment has been accepted or rejected, and an OAC shall not report states 1, 2, or 4 before the first Assignment of the current configuration cycle.
- **The CID dependency is no longer provisional.** The two changes this revision requires of the CID — a `name` on every protocol group, and the removal of `link_subdivision` — are ratified in OAC-CID-SPEC v0.8 and carried in the CID repository. The "not yet ratified" caveats that stood in the specification preamble, the Section 2 note, Annex A, and the four READMEs are removed, and Section 2 now cites the CID reference plainly. Nothing normative changed: the binding rules of Section 11.2 always assumed these two features.
- **The upstream management controller is named in full in normative text.** Every `shall` sentence that places an obligation on the controller now uses the full term, as do the Direction cells of Table 5.1-1 and the Overview diagram in README.md. Explanatory prose still says "the controller" where the referent is unambiguous; expanding it everywhere made the normative sentences harder to read, not easier, which defeats the purpose.
- **The Assignment write path is bound to `DfWrite`, and DSP0242 is now cited undated.** An intermediate draft of this revision left Section 8.2 step 2 unbound, on the view that no DSP0242 command carried payload from a File Client to a File Host. That was wrong: a File Client is permitted to write, and the DSP0248 `FcWritesPermitted` capability — "writing / modifying this file is permitted by File Client" — names the File Client as the writer. Section 8.2 now names `DfWrite` and states the requirements that go with it: `DfOpen` sets the write-access and `DfOpenExclusive` bits of `DfOpenAttribute`, with a non-exclusive write open answered `INVALID_DF_ATTRIBUTE`, because a second writer interleaving with the first would produce a document neither composed; `DfOpenRegFIFO` is zero; the Assignment is always pushed, so the controller does not use `DfOpenPolledPushed` to select a direction. Writes run sequentially from offset zero with no seeking, one section per transfer part, each file offset computed from the byte count the previous command returned, and a write inside the negotiated heartbeat interval keeps the session alive without an interleaved `DfHeartbeat`. Section 11.1 step 4, Table C-5, the compliance tables, and four READMEs are updated to match. Section 2 now cites DSP0242 without a version, so the undated-reference convention already stated there selects the latest published edition.
- **A write session, not the file length, delimits the Assignment document.** Over-writing a file in place need not shorten it — the resulting length may be the greater of the previous and the new one — and Section 9 permits a sparse Assignment, so a re-negotiated Assignment may be shorter than the one it replaces. An OAC that parsed the file by its length would therefore read the tail of the previous Assignment appended to the new one — a well-formed-looking document carrying stale values. Section 8.2 now requires the OAC to take the document to be exactly the bytes written between `DfOpen` and `DfClose`, disregarding any residual content. This closes the hole without obliging the controller to zero the file first, which would have required `FcZeroLengthPermitted` and, through DSP0248's configuration rule, exclusive read access the Assignment does not otherwise need. A compliance row on the OAC side records the requirement.
- **The Operational Power Level menu stays in the CID, unchanged.** An earlier draft of 0.9 moved it into SCD, leaving the CID with a bare `power_min_w` / `power_max_w` envelope. That was reversed on 2026-09-25: the OPL wattages are what a platform weighs when deciding whether it can power the OAC, and that has to be answerable from the CID alone. `opl_max_w` is additionally a hardware safety bound, and a configuration document shall never be able to raise a hardware limit.

### Removed

- **The `informational` response class**, along with its `value` key and its never-assign prohibition.
- **Format Identifier UUIDs for both SCD files**, together with Sections 6.2 and 8.2 that defined them. Each file is located by the `FileName` of its File Descriptor PDR, so a format UUID identified nothing a controller needed and carried the standing cost of two placeholder values awaiting Release Candidate assignment. The 0.7 UUID `7d1c4e93-6a2f-4b58-9e07-c4a83f52b16d` is retired and shall not be used for either document; it is retired rather than recycled so that a 0.7 controller meeting a 0.9 OAC fails cleanly to recognize the format instead of parsing the payload as a 0.7 SCD and misinterpreting it.
- **Compression, in full.** Section 6.4 defined a flag encoding selecting uncompressed, MessagePack, or Gzip publication of the Definition, Section 13 required compression above a threshold and recommended against it below approximately 512 bytes, Annex Table C-10 restated the flag values, and two compliance rows required publication and decompression support. All of it is withdrawn. Section 13 is retitled "Size Limits", and the 32 KiB Definition and 8 KiB Assignment limits are now measured on the minified JSON as transferred, with no compression stage to account for. MessagePack and RFC 1952 are dropped from the normative references.
- **`ocp.config_apply_timeout_ms`.** It sized the controller's wait *after* writing the Assignment, which determines no assigned value. See Section 11.5 of the specification for what step 6 now polls, and Annex D.2 for the residual identity gap.
- **`ocp.power_level_set_granularity_w`**, removed with the `informational` class. An OAC may expose step size as a PLDM sensor.
- **`ocp.slot_label`.** Human-facing labelling is not configuration.
- **`ocp.initial_power_level`**, superseded by `ocp.initial_power_level_set_w`, which is a wattage rather than an OPL name.
- **`ocp.secure_boot_enforce`**, insufficiently specified for an OCP-defined field. A vendor requiring it shall define it in its own `pen.` namespace.

### CID dependencies

Revision 0.9 depends on two changes to the CID schema. Both are ratified in OAC-CID-SPEC v0.8 and carried in the CID repository; the binding rules of Section 11.2 cannot be satisfied by a pre-v0.8 CID.

1. **Add `name` to every protocol group.** Unique within its containing connector; not required to be unique across the document. This is what a `protocol_group` binding resolves against.
2. **Remove `link_subdivision` from the CID.** It becomes `ocp.link_subdivision.<connector>.<group_name>` in the Definition.

The CID power block requires no change.

Because group names are scoped per connector, a name declared inside a shared `connector_profile` is unique within each connector that references it. Profiles may therefore carry names directly, and *uniqueness* requires no connector-level override. Whether one is wanted for *distinguishability* — a vendor naming the same profiled group differently on two connectors — is a separate and still-open CID-side question; see Annex D.4 of the specification. The SCD binding format is unaffected either way. The cost of the change is republication of the profile files with names added. The example CIDs in `examples/` are v0.9 CIDs and carry both changes.

---

## [0.7] — 2026-09-11 (superseded)

Initial DMTF-style specification, superseded in full by 0.9. Retrievable at commit `d6028d9`.

### Added

- JSON encoding over PLDM for File Transfer (DSP0242), replacing the earlier PLDM Structured Attribute / PDR approach in which subdivision was packed as a nibble per protocol group in a `bitfield32` and power expressed in 10-watt increments.
- A single `oac_scd` document composed entirely by the upstream management controller from what it could deduce from the CID.
- Slot locator fields, literal-string link subdivision selection, and Operational Power Level selection with an OPL-SET wattage.
- Reason code table for rejection reporting.
