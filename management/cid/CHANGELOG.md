# OAC CID Specification — Changelog

All notable changes to the OAC Connector Interface Definition (CID) specification and associated tooling are documented here.

---

## [0.9] — 2026-12-17 — A command-line CID validator, and two additions to the schema

No change to the specification text and no change to any published CID, template, or profile. The
schema gains one permission it should always have carried and two explanatory comments; everything
else here is new tooling.

### Added — `tools/validate-cid.py`

The CID was the one management artifact with no command-line validator. Metadata had schema and
semantic checks, the SCD had semantic checks, and a CID could only be checked by loading it into the
[CID Editor](tools/interactive/oac-cid-editor/) — which validates well, and which nothing in a build
can invoke. [`tools/validate-cid.py`](tools/validate-cid.py) closes that gap. It validates a CID, a
standalone connector profile, or a profile embedded in a CID, and it is the tool to run before
[`../scd/tools/validate-scd.py`](../scd/tools/validate-scd.py), which takes a CID as given.

It runs two layers. The structural layer validates against
[`OAC-CID-v0.9.schema.json`](OAC-CID-v0.9.schema.json) or
[`OAC-ConnectorProfile-v0.9.schema.json`](OAC-ConnectorProfile-v0.9.schema.json) with a Draft
2020-12 validator, loading the schema from disk and never dereferencing the URI in the document, so
the tool behaves the same on a build machine and on a bench. The semantic layer carries the rules a
schema cannot express: the Section 7.6 key and ordering conventions, lane index bounds and
uniqueness against `total_lanes`, protocol group and connector identifier uniqueness, the
differential pin pairing rules, the OPL ordering constraint and its connector-capacity ceiling, the
Section 10.1.4 excursion envelope, the Table 8.3-1 identifier grammar, and the resolution of each
`connector_profile` reference against the profiles it was given.

Findings are named rather than numbered, which is the deliberate difference from `validate-scd.py`.
The `0xNN` codes in the SCD tool are the remains of a rejection code table the SCD specification
withdrew at revision 7; the CID specification never defined one, and inventing a numbering here
would assert an authority no document grants. Three severities are reported — `ERROR` for a `shall`,
`WARNING` for a `should` or for a document that is internally inconsistent without violating a
requirement, and `NOTE` for something a reader should know about the check rather than about the
document.

The excursion check evaluates the Section 10.1.4 piecewise envelope rather than reading the
tabulated values of Table 7.3.2-2, because those values are rounded down and a card declaring
exactly the tabulated figure at 1,000 µs would otherwise be read as exceeding an envelope it sits
under. All three branches are normative and all three are implemented.

What it cannot check is stated in [`tools/README.md`](tools/README.md) and is worth repeating here:
every rule requiring a slot, a baseboard capability declaration, or an SCD is out of scope. Those
belong to the [Insertion, Discovery and Initialization Emulator](../tools/interactive/oac-insertion-discovery-initialization-emulator/).

Two behaviours are worth recording because the expected implementation error in each is
over-enforcement. Every published CID, template, profile, minified twin, and embedded profile
fragment is accepted with no error and no warning — a validator that rejects its own reference
material is wrong about the specification rather than about the material. And a protocol group
omitting `minimum_lanes` draws no finding of any kind: Table 7.4.3-1 makes the field optional and
its absence conformant, and required lane counts are derived. Both are stated in
[`tools/README.md`](tools/README.md).

### Removed — `tools/test-validate-cid.py`

The validator's self-test was published earlier the same day in commit `2bd218b` and is withdrawn
here, together with the two older harnesses beside the SCD and metadata validators. The workstream
does not publish tools whose only purpose is to test the repository's own tools. A self-test is an
authoring instrument: it has no reader outside the people who maintain the validator, it doubles the
surface a consumer has to read before trusting the directory, and it invites the mistake of treating
an assertion as a statement of the specification. Where a case recorded a decision about how a
clause is read, that decision is now written in prose in the tool's `README.md`, which is where a
reader would look for it in the first place. The withdrawn file remains retrievable from git history
at the commit named above.

### Added — `^vendor_` extension keys in the CID schema

Section 7.1 permits additional keys within `oac_cid` carrying a `vendor_<name>_` prefix. The schema
closed `oac_cid` with `unevaluatedProperties: false` and admitted no such key, so a conformant
vendor extension was rejected. A `^vendor_[a-z0-9]+_` pattern property now admits it, with no
constraint on the value. The grammar of `<name>` is not stated in Section 7.1; the schema reads it
as one or more lowercase alphanumerics with the trailing underscore mandatory, which is the reading
consistent with the snake_case convention of Section 7.6 item 5, and the `$comment` says so.

The permission is scoped to `oac_cid` and to nothing else. Section 7.2 closes the `metadata` object,
so vendor-specific metadata belongs a level up; and Section 8.4 defines no vendor extension rule for
profiles, so the profile schema does not acquire one.

### Added — the schema records why it is stricter than Section 7.1

A root `$comment` now states the divergence plainly instead of leaving it to be rediscovered.
Section 7.1 requires an upstream management controller to ignore unrecognized keys at any nesting
level and not to treat them as an error; Table 10.1-1 restates that as Mandatory. This schema keeps
`unevaluatedProperties: false` throughout anyway, because closure is what catches a misspelled field
name before a card ships. Both statements are true at once: a CID carrying an unrecognized key is
rejected by this schema and shall still be accepted by a conformant controller. The schema is an
authoring-time instrument and the specification rule binds a controller at runtime.

### Changed — Known Issues retired, and one recorded

Three Known Issues entries across [`README.md`](README.md),
[`profiles/README.md`](profiles/README.md) and [`examples/v0.9/README.md`](examples/v0.9/README.md)
described signal-naming defects — `CLKREQ3`, `CLKREQ2#`, `PERST#` — that were already fixed in the
JSON. The new validator reported none of them, which prompted a direct check of all 35 JSON files in
the repository: zero disagreements between a `#` suffix and a declared `active_level`. The fixes
landed in commit `472885c` and the entries had gone stale. All three are retired, with the reasoning
kept in place so nothing is re-reported.

One Known Issue is new. The Section 8.3 profile identifier grammar is written with exactly two
protocol groups, while Section 7.4.3 permits up to eight and
`OAC-PROF-CONN0-PCIeGen6-x4-IN-` (repeated four times) `v1` ships with four. The validator generalizes the grammar to one
through eight, which is the only reading under which the repository's own documents are conformant,
and the discrepancy is now recorded against the specification rather than worked around silently.

---

## [0.9] — 2026-12-17 — Tooling only: the CID Editor's `$schema` field becomes editable

No change to the specification, the schemas, or any published document. The `$schema` requirement,
both default URIs, and the rule that a CID is an object of exactly `"$schema"` and `"oac_cid"` are
exactly as the 2026-12-16 revision left them.

### Changed — `$schema` is now a default rather than a constraint

The Document Identity field was read-only on the argument that the value is not the author's to
choose. That argument held for the common case and failed for every other one. A schema under
review lives at a different tag; a vendor validating internally before publication points at a fork
or at a local copy; a document authored against the next revision has to name it before the editor
has moved. In each case the editor could write the document but not the one line that says what it
is, and the author's only recourse was to export and hand-edit — which is precisely the
unreviewed, invisible retarget the read-only field was meant to prevent.

Both fields — Document Identity in CID mode and the `$schema` row in Profile Identity — are now
ordinary text inputs, still filled at startup from the `CID_SCHEMA_URI` / `PROFILE_SCHEMA_URI`
constants, which remain the one place to change when the release tag moves. `buildSchema()` and
`buildProfileJSON()` read the field instead of the constant and still assign it first, so `$schema`
stays the document's first member. A **Default** button beside each field restores the pinned URI,
and clearing the form restores it too: a cleared form is a new document.

Three things keep an edit from being silent. The input turns amber for as long as its value differs
from the default. The validator's existing `$schema` warning now names both URIs and says plainly
that a divergence is deliberate if the document targets another revision, a fork, or a local copy.
And a blank field omits the key rather than quietly restoring the default, which is how every other
required text field in the editor behaves and which makes the "root `$schema` is required" error
reachable from Guided mode for the first time.

### Changed — importing a document keeps the `$schema` it declares

Import used to retarget. The field was a mirror of a constant, so a file naming any other schema was
rewritten to the editor's on the next save, and the identity banner said so. Now the field is
populated from the raw imported object before the form is repopulated, so a declared `$schema`
survives the round trip whatever it says, and the banner reports what was found instead of what will
be overwritten. A file that declares none still gets the default filled in — it predates the
2026-12-16 revision, and saving from the editor is what adds the key.

One consequence is worth recording, because it inverts a rule the previous revision established.
Guided mode validates the object the editor has just rebuilt, which is why the superseded-key
messages can only ever fire in Manual mode and why `describeImportedIdentity()` exists. `$schema` is
now the exception: the rebuilt object carries the imported value, so `validateCID()` sees it and
keeps warning for as long as it differs. It is reported in both places deliberately — the banner
says what the file declared, the validator says the value is still not the default. The rule for
every *other* import-time check is unchanged: put it in `describeImportedIdentity()`, not in
`validateCID()`.

---

## [0.9] — 2026-12-16 — Workstream review revision 5: document identity — a root `$schema`, two published JSON Schemas, and the revision fields renamed

In-place revision of the v0.9 document; the version identifier is unchanged. **Breaking for an
implementation.** Every CID and every standalone connector profile changes shape at the root, and
both revision fields change name, so a document conformant to revision 4 is not conformant to this
one and a tool that reads `metadata.schema_version` finds nothing. The migration is four
substitutions and is mechanical, but there is no tolerance window: the new names are required and
the old ones are now unrecognized keys. `oac_cid_spec_revision` still reads `0.9` — this revision
renames the field, it does not move the specification version.

Nothing about what a CID *means* changes. No connector declaration, pin map, protocol group rule,
power envelope, profile applicability case, or validation check changed its behaviour. This revision
is about how a document says which specification it was written against and which schema will check
it.

### Added — `OAC-CID-v0.9.schema.json` and `OAC-ConnectorProfile-v0.9.schema.json`

Two JSON Schema Draft 2020-12 documents now sit at the root of this tree, one per document type.
Until now the CID had no machine-readable schema at all: the specification was the only statement of
structure, and the only things that checked a CID were the interactive tools and a reader. An editor
could not tell an author that `opl_max_w` had been misspelled.

Both schemas use `unevaluatedProperties: false` rather than `additionalProperties: false`, so a
subschema composed in with `allOf` can still contribute properties without the outer object
rejecting them, and both admit vendor extension through `patternProperties` on `^vendor_` — the
namespace Section 7.1 already defined. The profile schema duplicates the CID schema's signal-section
`$defs` rather than referencing them across files, so that a profile can be validated on its own
without resolving a second document; **the duplicated definitions must be kept in step by hand.**

### Added — a `$schema` member at the document root, required

A CID is now an object with exactly two members, `"$schema"` and `"oac_cid"`. A standalone connector
profile is likewise `"$schema"` and `"oac_connector_profile"`.

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/cid-v0.9/management/cid/OAC-CID-v0.9.schema.json",
  "oac_cid": { "...": "..." }
}
```

The URI is **pinned to a release tag, never to `main`**, so that a document keeps validating against
the schema it was authored against rather than against whatever the branch holds on the day someone
opens the file. A validator does not fetch it; the member is a pointer for editors, CI, and anyone
reading the file cold.

`$schema` is **not** a version declaration. It names the schema a document is checked against;
`oac_cid_spec_revision` names the specification revision the document was written to. The two move
for different reasons, and Section 7.1 now says so explicitly.

An **embedded** profile — one appearing inside another document, such as a controller profile
library — is a fragment rather than a document. It carries the `oac_connector_profile` object alone
and correctly has no `$schema`.

### Changed — the two metadata revision fields are renamed

| Was | Is | Where |
|---|---|---|
| `metadata.schema_version` | `metadata.oac_cid_spec_revision` | CID `metadata` |
| `metadata.oac_spec_revision` | `metadata.oac_base_spec_revision` | CID `metadata` |
| `schema_version` | `oac_cid_spec_revision` | Connector profile root |

`schema_version` was the wrong name twice over. It did not name a schema version — there was no
schema — and with a real `$schema` member now present the word would name the wrong thing. What the
field has always carried is the revision of *this* specification the document conforms to, so it now
says that. `oac_spec_revision` is renamed for symmetry: it is the OAC **Base** Specification revision,
and in a document that declares two revisions the unqualified name was the ambiguous one. The SCD and
the OAC Metadata file take the same two renames in the same revision, so all three documents now
spell the Base Specification field identically.

### Changed — specification, examples, profiles, template, and tools

Specification Section 7.1 gains the two-member root rule and the `$schema` paragraphs; Table 7.2-1
carries the new names; Section 8.4 gains a Profile Document Structure preamble with its own JSON
block and four new rows in Table 8.4-1 for `profile_id`, `oac_cid_spec_revision`, `profile_version`
and `description`, which the table had never listed; Section 9.3 check 4 now reads on the root
`$schema` and the renamed field; and the Section 10 conformance table follows.

Both appendix examples, all five files in `examples/v0.9/`, all eight files in `profiles/` (four
profiles, each with its minified twin), and the authoring template carry the new root member and the
new names. The [CID Editor](tools/interactive/oac-cid-editor/) emits `$schema` as the first member of
every document it builds, reads both the new and the superseded names when loading so an existing
file still opens, and warns on the superseded ones. The
[compliance logic reference](tools/interactive/oac-cid-compliance-logic/) retitles check 1 from
"Schema Validation" to "Document Identity" and shows both members it now reads.

### Changed — the CID Editor shows the document identity instead of emitting it silently

The editor had been writing a correct `$schema` and reading both the new and the superseded revision
field names since earlier in this revision, but none of it was visible. The URI came from a constant
and appeared nowhere in the form, and the three "superseded by" messages could not fire in Guided
mode at all: Guided mode validates the document the editor has just rebuilt, and by that point the
`$schema` is correct and the superseded keys are gone. An author loading a revision 4 file saw a
clean validation panel, saved, and got a different document back with no indication that anything
had been rewritten.

Two changes close that. A read-only **Document Identity** field now shows the `$schema` the file
will declare — its own card ahead of Metadata in CID mode, since `$schema` sits at the document root
rather than inside `metadata`, and the top of the Profile Identity card in profile mode. It is
read-only because the value is not the author's to choose: a document claiming a schema the editor
did not write it to is worse than one claiming nothing.

And importing a file now reports what that file actually said. The report is taken from the raw JSON
before the form is populated, and names each key that moved — a missing or divergent root `$schema`,
`schema_version`, `oac_spec_revision`, `is_conn0` — along with the value carried over. Where a
superseded and a current spelling both appear, it says which one governs.

Three stale descriptions went with them: the header subtitle read "JSON Schema v0.9" where it means
the CID specification revision, the Getting Started walkthrough still called the metadata fields
"schema version, spec revision", and the About panel linked to a repository that does not exist. The
About panel gains a row naming the dialect and the two schema files. A CSS custom property used by
the tip icons, help tabs, help step numbers and About values had been referenced in four rules
without ever being declared, which left the step-number circles transparent; it is now defined.

### Fixed — a Known Issues row that had stopped describing anything

`README.md` carried a row claiming the three interactive HTML tools "still say *adapter* where the
specification now says *the OAC*, and the compliance logic diagram labels the validation clause 8.3,
which the 2026-10-08 revision renumbered to 9.3," and that the tool READMEs recorded the problem.
None of it still held. The only occurrences of the word in any of the three tools are in the product
name *Open Adapter Card*; the compliance logic diagram labels the validation clause 9.3; the CID
Editor's three references to Section 8.3 are to *Profile Identifiers*, which is the section it
means; and no tool README ever recorded it. The row is removed and the correction recorded in its
place. The compliance logic header subtitle, which read "JSON Schema", now names the specification
revision, matching the editor.

### Changed — the authoring template ships valid

`templates/v0.9/OAC-CID-TEMPLATE.json` previously carried bracketed tokens such as
`"<placeholder>"` in every value position, which meant the file could not validate — the tokens are
not integers, not enumeration members, and not pin designators. Every value is now a working sample
of the right type and within range, so the template validates against `OAC-CID-v0.9.schema.json`
exactly as it ships. An editor squiggle in a copied template is therefore always a real problem
rather than the template's own noise. The `$comment` keys that carry the authoring guidance remain,
and remain to be deleted before publication.

### Fixed — eight conformance defects found while the schemas were being written

These are what a machine-readable schema is for. Each had been in the tree since publication and
none was reported by any existing tool.

- **Protocol groups had no `name`.** Section 7.4 requires one on every protocol group — it is the
  identifier an SCD `cid_binding.cid_group_name` resolves against — and nine groups across the tree
  declared none: one in each of the CONN0 x16 and Eth200G profiles, four in the x4x4x4x4 profile,
  two in the x8x8 profile, and one in the mixed-definition example. They are now named
  `pcie_port0` through `pcie_port3`, `eth_port0`, and `pcie_primary` respectively. The same nine
  groups appear in the two emulator baseboard profile libraries and are corrected there to match.

- **`"minimum_lanes": 0` in the Eth200G profile.** Zero is not a lane count, and the field is not
  the right way to say "no minimum" — an absent `minimum_lanes` already means that, and the required
  lane count is derived rather than declared. The key is deleted.

- **Two discrete signals declared `"active_level": ""`.** `CLKREQ3` in the x4x4x4x4 profile and
  `PERST1#` in the x8x8 profile carried an empty string where the specification allows only
  `ACTIVE_HIGH` or `ACTIVE_LOW`. Both are now `ACTIVE_LOW`, which is what their names, their
  `OPEN_DRAIN` driver type, and their pull-up requirements had always implied. Corrected in the
  minified twins and the two baseboard libraries as well.

- **`REFCLK1` in the mixed-definition example had no pin pair.** It was declared `REFCLK_DIFF`
  with neither `pin_positive` nor `pin_negative`, while `REFCLK0` in the same array declared
  `M9` / `L9`. It was the one document in the tree the new schema rejected. The pin pair `J9` /
  `I9` is now declared; no pin in the file is used twice.

- **`CLKREQ2#` in the x4x4x4x4 profile declared `ACTIVE_HIGH`.** The name carries the active-low
  `#` suffix and the signal is an `OPEN_DRAIN` output with `default_state` `HIGH` and a required
  pull-up — the configuration of an active-low signal. It now declares `ACTIVE_LOW`, in the
  readable file, the minified twin, and the two emulator baseboard profile libraries.

- **`WAKE1#` in the x8x8 profile declared `ACTIVE_HIGH`.** Same shape as `CLKREQ2#` above, and
  sharper: `WAKE0#` sat in the same array identical in every respect except that it declared
  `ACTIVE_LOW`, and the four other signals in the profile were `ACTIVE_LOW` too. It now declares
  `ACTIVE_LOW` in all three places.

  Both of these corrections were first made in the published profile alone and had to be chased
  into the embedded copies afterwards — the second one only turned up in the verification sweep
  that followed. The four published profiles exist as **eight** embedded copies, two per baseboard
  file, and nothing in the tree keeps them in step. After editing any profile, verify all eight.
  All eight are content-identical to their published counterparts as of this revision.

Two further defects were found and are **deliberately left open**, because fixing either means
deciding something about the hardware rather than about the document. Both are the same kind — a
`signal_name` and an `active_level` that disagree, which no schema keyword catches because
`signal_name` is free text and `active_level` is an independent enumeration — and both are now
recorded in Known Issues: the x4x4x4x4 profile names a signal `CLKREQ3` while declaring it
`ACTIVE_LOW`, and the mixed-definition example names one `PERST#` while declaring it `ACTIVE_HIGH`.

### Migration

For a CID: add the `$schema` member at the root, rename `schema_version` to `oac_cid_spec_revision`
and `oac_spec_revision` to `oac_base_spec_revision` inside `metadata`. For a standalone profile: add
`$schema`, rename `schema_version` to `oac_cid_spec_revision`. Embedded profiles take the rename
only. Nothing else moves.

---

## [0.9] — 2026-12-16 — Emulator layout: the drawing's caption collapses, the verdict moves under the drawing

**No specification change, no schema change, no behavioural change.** Two layout changes in
[the emulator](../tools/interactive/oac-insertion-discovery-initialization-emulator/). Every check,
every state transition and every composed Assignment is byte-for-byte what it was.

### Changed — the scene caption is now a collapsed disclosure

The paragraph under the hardware visualization ran to roughly 370 words and was always open,
pushing the drawing it describes up the panel and everything below it down. It is now a
`<details>` element titled **About this drawing**, closed by default, and the text inside is
broken into three labelled parts — *Geometry*, *What the drawing reads from your documents*, and
*Voltage-class keying*. **No sentence was cut or reworded**; only the grouping and the default
visibility changed.

A native disclosure was chosen over a hover tooltip on purpose. This text is meant to be read
*alongside* the drawing, often for more than a moment, and hover text cannot be selected or copied,
is unreachable on a touch screen, and disappears the instant the reader looks back at the thing it
describes. A disclosure also keeps the content in the document, so it stays searchable with the
browser's own find, printable, and reachable by a screen reader in reading order.

### Changed — the status banner moved directly beneath the visualization

The banner carrying a run's verdict — **O5 NORMAL OPERATION**, **BLOCKED**, **NOT INSERTED —
Mechanical Keying Mismatch** — previously sat below the PDR repository panel, far enough down the
centre column that a finished run could leave its own conclusion off-screen. It now renders
immediately under the drawing. A run ends with the card either seated or withdrawn, and the banner
is the sentence explaining which; reading it next to the thing that just moved is the point of it.
Panel order in the centre column is now the visualization, the status banner, the PDR repository,
the SCDA Acceptance State Sensor, the composed SCDA, and the issues list.

`showStatus()` and `resetSim()` address the banner by id, so neither was touched.

---

## [0.9] — 2026-12-16 — Fixed: the emulator described the MQDB-04 as the power interface

**No specification change, no schema change, no check changed its verdict.** This is a factual
correction to descriptive text in [the emulator](../tools/interactive/oac-insertion-discovery-initialization-emulator/),
its README, and one historical entry in this file. Reported by the workstream against the keying
mismatch run.

### Fixed — the MQDB-04 is a coolant interface, and the ordering requirement covers two mating events

Two event log lines and three passages of surrounding prose described the OAC's power interface as
the mating of an *MQDB-04 blade* with a *busbar receptacle*. That conflated two separate things.

The **MQDB-04 connectors are the blind-mate quick disconnects that carry coolant into the manifold**
on a direct-liquid-cooled card — Section 7.7.3, Table 6, *MQDB-04 Liquid Cooling Interface
Requirements*. They are not a power interface, and an air-cooled OAC carries none at all while still
taking power. **Power crosses independently, at the OAC power connector and the busbar.** Section
7.8 orders the alignment pins ahead of *both* events, which is exactly what allows the voltage-class
keying gate to act before any coolant or electrical connection is made:

> The alignment pin interfaces shall achieve initial engagement before either the OAC MQDB-04
> connectors contact the manifold or the OAC power connector contacts the busbar receptacle.

The two log lines now read:

| | |
|---|---|
| Initial engagement | *Alignment pins at initial engagement — the baseboard pins enter the OAC's sockets before either the OAC's MQDB-04 connectors contact the manifold or its power connector contacts the busbar.* |
| Withdrawal after a keying mismatch | *The OAC is withdrawn to the unseated position. No connection was made between the OAC power connector and the busbar, OAC_PRSNT[0:6]# was never grounded, and the slot was never energized.* |

The same correction was applied to the visualization's scene note, to the *Voltage-class mechanical
keying* section of the emulator README, and to the 2026-11 keying entry further down this file.
That last one is a change to a historical entry, made deliberately: a changelog is a record of what
changed, not a licence to leave a false statement about the hardware standing in a published
document.

### Note — the source of the confusion, now corrected upstream

The wording was not invented here. As published in **v0.9 Final**, page 74, Section 7.8 lacked the
commas separating its two clauses:

> The alignment pin interfaces shall reach first engagement prior to contact between the MQDB-04
> power connectors and the busbar receptacles.

Read as a single noun phrase, that makes "MQDB-04 power connectors" mate with "busbar receptacles"
— one interface under the wrong name. Section 7.9.3 carried the same ambiguity. **The workstream
corrected both sentences in the v1.0 draft on 2026-12-16**, and 7.9.3 now reads *"before any contact
occurs between the MQDB-04 or power interfaces."* The ordering requirement itself never changed;
only its punctuation did. Anyone working from v0.9 Final will still meet the ambiguous form, so the
emulator README flags it where the keying gate is described.

### Fixed — a section citation on the keying requirement

The mismatch log attributed *"A 12V adapter shall not fully engage with a 50V baseboard
implementation"* to Section 7.9.3.1. Those two sentences are **Requirements 5 and 6 of Section
7.9.3.2**; 7.9.3.1 is *Mechanical Keying*, which states the softer *"shall only mate with"* form.
The citation now reads 7.9.3.2. The initial-engagement ordering, separately, was cited as 7.9.3.1
in the emulator source and is **Section 7.8** — also corrected.

---

## [0.9] — 2026-12-16 — Emulator UI: run controls moved to the top, two headings disambiguated

**No specification change, no schema change, no behavioural change.** Three presentation changes in [the emulator](../tools/interactive/oac-insertion-discovery-initialization-emulator/). Every check, every state transition and every composed Assignment is byte-for-byte what it was.

### Changed — the Simulation panel moved to the top of the left column

**Seat OAC and Start Sequence**, **Reset Simulation** and **Export Event Log** were the fourth of five sections in the left column, below Platform Policy. They are now the first, and pinned — the section is `position: sticky` so it stays in view as the column scrolls.

The reason is that Platform Policy grows. It renders one row per field the loaded SCD Definition declares, so a Definition with a long field list pushed the Start button below the fold — and the file that did the pushing was the last one loaded before the reader wanted to press it. Run controls should not move because of what was loaded into the panels above them.

The two secondary buttons now share a row rather than stacking full-width, which is the layout the Virtual Baseboard section already used for **Load Config** / **Export Config**. The primary button keeps full width.

The Start button is still disabled until a slot is configured and all three OAC files are loaded, and that gating is unchanged — it is keyed to the element, not to its position. A disabled Start button at the top of the page is doing the same job the gate notes do further down: it says the prerequisites are not met.

### Changed — `OAC JSON` is now `OAC Files`

The heading on the section holding the three loaders. What they load are the OAC's **management files** — the Metadata file, the CID and the SCD Definition — each of which the specification names as a file and reaches through a File Descriptor PDR and a `DfOpen`. That they happen to be JSON is an encoding detail and the least interesting thing about them; the PDR walk the panel below narrates is a walk over files.

### Changed — the `OAC` heading in Loaded Schemas is now `OAC CID`

That summary block sat between **OAC Metadata** and **OAC SCDD** under the single word `OAC`, which named the card rather than the document and read as though the other two were somehow not the OAC's. It now names the artifact it is summarising. The internal role key is unchanged — it is still `OAC`, threaded through `loadSchema()` and the whole run — so this is a label change and nothing reaches it but the reader.

---

## [0.9] — 2026-12-16 — Examples renamed: rail, connector class and OPL-MAX now appear in the filename

**No specification change and no document content change.** Every example in [`examples/v0.9/`](examples/v0.9/) carries the same `oac_cid` object it carried before. The schema, the field set and the twelve validation rules of Table 9.3-1 are untouched. What changed is the five filenames, the `metadata.description` strings that referred to the files by letter, and the prose in the READMEs and in this file that did the same.

### Renamed — the five v0.9 CID examples

| Old name | New name |
|---|---|
| `OAC-CID-0.9-2500W-PCIe-x16-(Example_using_connector_profile).json` | [`OAC-CID-0.9-50V-125A-2500W-ProfileRef.json`](examples/v0.9/OAC-CID-0.9-50V-125A-2500W-ProfileRef.json) |
| `OAC-CID-0.9-SW-2500W-16L_PCIe-96L_Ethernet(Example_mixed_definition).json` | [`OAC-CID-0.9-50V-100A-2500W-MixedDefinition.json`](examples/v0.9/OAC-CID-0.9-50V-100A-2500W-MixedDefinition.json) |
| `OAC-CID-0.9-ExampleA-Excursion-4800W.json` | [`OAC-CID-0.9-50V-125A-4800W-Excursion-Conservative.json`](examples/v0.9/OAC-CID-0.9-50V-125A-4800W-Excursion-Conservative.json) |
| `OAC-CID-0.9-ExampleB-Excursion-600W.json` | [`OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json`](examples/v0.9/OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json) |
| `OAC-CID-0.9-ExampleC-Excursion-3000W.json` | [`OAC-CID-0.9-50V-100A-3000W-Excursion-PulseCurrent.json`](examples/v0.9/OAC-CID-0.9-50V-100A-3000W-Excursion-PulseCurrent.json) |

The convention is now uniform: `OAC-CID-<schema>-<rail>-<connector class>-<OPL-MAX>-<what it demonstrates>.json`.

**The rail is first because it is the one fact with a mechanical consequence.** `power.primary.input_voltage` fixes the voltage-class key — "A" for 50V, "E" for 12V, per Table 3 of the Base Specification — and a card keyed for one class does not seat in a slot cut for the other. Four of these five documents are `+50V` and one is `+12V`, and until today a reader could not tell which was which without opening the file. The entry below added a tool that refuses to seat on exactly that mismatch; the demonstration needs the `+12V` card, and the card was the hardest one in the folder to find.

The old names had each been formed to a different rule. Two carried a form factor abbreviation and a parenthesised sentence, which had to be percent-encoded in every Markdown link that reached them. Three carried a bare letter. None carried a voltage.

**Form factor was considered and deliberately excluded.** It is not a CID field — it appears only in free-text `description` strings, and three of the five documents never state it at all — so putting it in a filename would have asserted something the document does not declare. It stays in the table in the examples README, where it reads as the editorial note it is.

### Renamed — the SCD example triples, to end a collision

The three matched CID, Definition and Assignment sets in [`../scd/examples/`](../scd/examples/) were also named `Example A`, `Example B` and `Example C`. Two unrelated A/B/C series meant "the Example B CID" named a `+50V` bifurcatable card or a `+12V` 600 W card depending on which folder the reader had in mind, and the baseboard README referenced both within three lines of each other. Those nine files are now `Triple A`, `Triple B` and `Triple C` — the term that folder's own README headings already used — and this folder now uses no letters at all. The SCD changelog carries the full mapping.

### Changed — descriptions and prose

Three `metadata.description` strings named themselves by letter (`"Excursion Example A: …"`) and now name themselves by position (`"Excursion example, conservative declaration: …"`). One of them additionally described its own power envelope by comparison to "Example A" and "Example B" and now describes it by comparison to "the conservative declaration" and "the one at the ceiling". No other value in any example changed.

Fifty-seven filename references across nine READMEs and the two changelogs were repointed, including the percent-encoded `%28`/`%29` link forms. The examples README gained a **Naming Convention** section stating the pattern and the reasoning, replacing a note that had existed only to explain the parentheses. Two template READMEs cited `OAC-CID-0.9-ExampleA-Minimal.json` as a hypothetical filename; since that no longer matches any convention in the repository, the illustration was reworded.

---

## [0.9] — 2026-12-16 — Tooling only: voltage-class mechanical keying, corrected HSIO placement, and a folder name that matches the tool

**No specification change.** The CID document, its schema, its field set, and its validation rules are untouched, and so is the `oac_baseboard_config` format. No shipped example was regenerated. This entry records a rename, one new behaviour in one interactive tool, and a correction to that tool's mechanical drawing.

### Renamed — the folder now matches the filename and the display name

| Old path | New path |
|---|---|
| `management/tools/interactive/oac-insertion-emulator/` | [`management/tools/interactive/oac-insertion-discovery-initialization-emulator/`](../tools/interactive/oac-insertion-discovery-initialization-emulator/) |

The HTML file has been `OAC-Insertion-Discovery-Initialization-Emulator.html` and the tool has displayed that title since the rename recorded two entries below; only the folder had been left behind, across two separate moves. All three now agree. The rename was taken with `git mv`, so the history follows the files.

**Why *Insertion* stays in the name.** It was the weakest word in the title — the tool spent its whole run on discovery and initialization and treated seating as an animation. The keying work below changed that on the same day: insertion is now a gate that can fail, a wrongly keyed OAC never seats at all, and refusing to seat is the first thing the tool can demonstrate.

Inbound links were repointed in eleven READMEs and in two places in this file. Narrative paths in earlier entries were deliberately left as written, under the rule recorded at the foot of the entry below.

### Added — voltage-class mechanical keying, and a run that can end before O0

Base Specification v1.0-Draft Section 7.9.3.1 defines keying through D-shaped alignment pins and mating sockets, where the angular orientation of the pin's flat differentiates adapter voltage class. It names two arrangements — **12V OAC Configuration** and **50V OAC Configuration** — and then refers the reader onward for the parts themselves: *"Alignment pin and socket part numbers are specified in OAC Compatible Connector Part Numbers and Placement."*

That is **Table 3, the Connector Callout Table**, and it names the same two things by letter:

| Table 3 row | Keying | Amphenol header | Amphenol receptacle |
|---|---|---|---|
| Alignment Pins – 50V | **"A" Keying** | 10203047-101LFC | 10203046-101LFC |
| Alignment Pins – 12V | **"E" Keying** | 10203047-105LFC | 10203046-105LFC |

**50V is the "A" key and 12V is the "E" key**, they are distinct part numbers rather than two settings of one part, and Figure 44 shows the letter cast into the guide-module body — which is how an integrator tells them apart on a bench. Both namings are the specification's own and the tool now carries both, reading for example *50V OAC Configuration ("A" Keying)*. Internally it still works in `12V` and `50V`: the voltage is the fact, the letter is the marking.

The drawing now shows two alignment pins standing on the baseboard flanking the high-speed field — one on assembly DATUM-D immediately west of CONN0, one 132.60 mm east of it immediately east of CONN6 — with the mating sockets on the card and the letter marked outboard of each. They are taller than the power connector because Section 7.8 requires the alignment pin interfaces to achieve initial engagement before either the OAC's MQDB-04 connectors contact the manifold or its power connector contacts the busbar, and that ordering is what makes the gate meaningful. (This sentence was corrected in place on 2026-12-16 — see the entry at the top of this file.) In side elevation the ground flat reads as a chamfer on one top corner, and a square pin marked with a dash means no voltage class has been established yet.

**Those two positions are constants, and must stay constants.** Everything else in this drawing is data-driven — the receptacles are the ones the baseboard configuration wires, the card's connectors the ones the CID declares — but Section 7.9.3 states that the pin locations *"are fixed and shall be implemented at the specified coordinates on all compliant adapters and chassis designs"*, that they *"shall not vary based on adapter function, connector population, or I/O configuration"*, and that *"alignment pin positions shall not be relocated to improve proximity to, or alignment with, a reduced connector population."* A document declaring only CONN0 still draws its east pin at full width with bare board between, and that gap is deliberate.

Pressing **Seat OAC and Start Sequence** now holds the card at the position where the pins have entered and neither the MQDB-04 connectors nor the power connector has made contact, and compares the two keys there. On a mismatch the pins, the sockets and both labels turn red, the card animates back to the unseated position, the banner reads **NOT INSERTED — Mechanical Keying Mismatch**, and the run ends. `OAC_PRSNT[0:6]#` is never grounded, no rail is energized, no MCTP endpoint appears, the PDR walk never begins, and none of the twelve CID checks run. The event log is ten lines long, and the brevity is the point.

### Fixed — the high-speed connector positions were off by one dimension

Placing the alignment pins required reading Figure 17, *HSIO Connector Placement – Detail A*, closely enough to put them on the right side of CONN0, and that read found an error in the connector pitch the drawing had been using since the visualization was rebuilt.

Detail A dimensions from assembly DATUM-D and its caption states *"Dimensions are to PIN_1 of HSIO connectors."* The printed values are 0.00, 24.40, 41.70, 59.00, 76.30, 93.60, 110.90, 128.20 and 132.60. The tool had been treating 0.00 as CONN0's PIN_1 and dropping 132.60, which shifted every connector one dimension west and made the field one position short at its east end. In fact **0.00 is the west alignment pin**, PIN_1 is each connector's **east-most** contact column, the seven connector dimensions are 24.40 through 128.20, and **132.60 is the east alignment pin**.

Contact pitch is 2.0 mm, so CONN0 at four pair by eleven columns runs back to 4.40 mm and each four-pair-by-eight position runs back 14.0 mm from its own PIN_1. The housings were resized to match: CONN0 is now 20.0 mm wide and CONN1 through CONN6 are 14.0 mm, against 23.0 mm and 16.3 mm before. The spacing between adjacent contact fields comes out at 3.3 mm rather than the 1.4 mm the old figures implied, so neighbouring housings now show daylight between them instead of very nearly touching.

The connector *ordering, naming and data-driven population are unchanged* — only the coordinates and widths moved. No document, schema or example was affected; this was always a drawing constant.

### Not added — a keying field, in either document

**Neither the CID nor `oac_baseboard_config` gained a keying field, and the configuration dialog gained no keying control.** The key is derived on both sides: the slot's from `slot.voltage`, the card's from `power.primary.input_voltage`.

This was a deliberate reversal of the obvious design. A settable baseboard key would let a configuration describe a slot that cannot be built — a connector cut for one voltage class with its alignment pins clocked for the other — and nothing in the format could catch it. Deriving instead means the two can never disagree, which is correct for a part and is the reason no existing configuration needs editing.

The consequence worth stating plainly: because both keys come from the same two declarations the voltage check reads, a keying mismatch always fires ahead of CID check 1 and check 1 is never reached on that path. **This does not make check 1 redundant,** and the tool says so in the log and in its README. Section 7.9.3 pairs the mechanical safeguard with a programmatic one precisely for the case where keying has failed, and an implementation that skipped the voltage check because the connector "cannot physically mate" would be conformant only until it was not.

### Changed — documentation

[`oac-insertion-discovery-initialization-emulator/README.md`](../tools/interactive/oac-insertion-discovery-initialization-emulator/) gained a *Voltage-class mechanical keying* section, a **NOT INSERTED** row in the terminal outcomes table, and a note under the configuration format explaining why no field was added. That section carries the Table 3 part numbers, the fixed-coordinate rule from Section 7.9.3, and Table 3 note 7 on the pins serving alignment and keying both. [`baseboards/README.md`](../tools/interactive/oac-insertion-discovery-initialization-emulator/baseboards/) records the second consequence `slot.voltage` now carries, notes that all three examples are therefore "A" keyed, states that setting `connectors` never moves a pin, and adds the mismatch pairing to its table: all three example baseboards are `+50V` slots, so any of them loaded against the published `+12V` card `OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json` demonstrates the refusal using files already in this repository.

---

## [0.9] — 2026-12-15 — Tooling only: the Insertion Emulator leaves the CID folder

**No specification change.** The CID document, its schema, its field set, and its validation rules are untouched. No file inside the tool changed either — this entry records a relocation and the link and README work it required.

### Moved — out of `cid/tools/`, up to `management/tools/`

| Old path | New path |
|---|---|
| `management/cid/tools/interactive/oac-insertion-emulator/` | `management/tools/interactive/oac-insertion-emulator/` |

Both paths in that table are historical. The folder was renamed again the following day — see the entry above — and its current location is [`management/tools/interactive/oac-insertion-discovery-initialization-emulator/`](../tools/interactive/oac-insertion-discovery-initialization-emulator/).

The `baseboards/` subfolder and its three example configurations moved with it. The tool's HTML file is byte-identical and carries no relative links of any kind, so nothing inside it needed changing; every path correction was in surrounding Markdown.

**Why.** The entry below this one added a required OAC Metadata loader and a fifteen-record PDR repository panel. After it, the tool reads an [OAC Metadata file](../metadata/), a CID, and an [SCD Definition](../scd/), composes an SCD Assignment, and walks the records of the [OAC PDR Reference](../pdr/). Exactly one of those four documents is the CID. Filing the tool under the CID artifact had become a claim about its scope that the tool no longer supported, and the symptom was visible in the links: its README reached four directory levels back out to `metadata/`, `pdr/` and `scd/examples/`, and those three folders reached four levels back in. It now sits one level above the artifact folders and reaches each of them at the same depth.

**What did not move.** The [CID Editor](tools/interactive/oac-cid-editor/) and the [Compliance Logic](tools/interactive/oac-cid-compliance-logic/) diagram remain in `cid/tools/interactive/`. Both read and write one artifact — one authors CIDs, the other draws the twelve CID compatibility checks — so the folder is still the right home for them, and `cid/tools/` is still a CID tools folder rather than a general one.

**The rule this establishes,** now recorded in [`management/README.md`](../README.md): a tool lives with the artifact whose rules it enforces, and `management/tools/` is for the ones that enforce no single artifact's. The test is *whose rules*, not *how many files*. `validate-scd.py` accepts a `--cid` argument and resolves connector profiles, so by file count it looks cross-artifact; every check it performs is an SCD conformance check, the CID is an input the Definition is measured against, and it stays in `scd/tools/`.

### Changed — the READMEs on both sides of the move

Two new READMEs were written, at [`management/tools/`](../tools/) and [`management/tools/interactive/`](../tools/interactive/). The second carries the emulator's full description, its baseboard configuration format section, and its two-version alignment table, all lifted from `cid/tools/interactive/README.md`.

That file and [`cid/tools/README.md`](tools/) were rewritten to describe two tools rather than three, each keeping a short pointer to where the emulator went and why, since a link that simply disappears teaches nothing. The same pointer was added to [`cid/README.md`](README.md), whose directory tree and tooling table both listed the emulator. Inbound links were repointed in [`cid/examples/v0.9/README.md`](examples/v0.9/), [`metadata/README.md`](../metadata/), [`pdr/README.md`](../pdr/) and [`scd/examples/README.md`](../scd/examples/), and the new directory was added to the repository root README and to `management/README.md`.

**Paths quoted in changelog entries below this one are historical and were deliberately left alone.** They record where the tool was at the time of each change, which is what a changelog is for; they are not links to follow.

---

## [0.9] — 2026-12-15 — Tooling only: the Insertion Emulator discovers its files instead of being handed them

**No specification change.** The CID document, its schema, its field set, and its validation rules are untouched. This entry records changes to one interactive tool and the two READMEs that describe it.

### Added — a required OAC Metadata loader, ahead of the CID

The emulator opened the CID slot as soon as a baseboard had been configured. That modelled a controller that already knew the CID's `FileIdentifier`, which is the one thing it cannot know: the identifier comes out of the metadata file's role list, and Base Specification v1.0-Draft §10.2.7.1.5 prohibits locating the CID by a predefined file name instead.

There is now a fourth slot, **Load OAC Metadata (`oac_metadata`)**, sitting between the baseboard configuration and the two file loaders. It is required — the Start button stays disabled without it — and the CID and SCDD slots stay shut behind it, each saying why if clicked early. The published example [`management/metadata/examples/OAC-METADATA-0.9-ExampleA-Minimal.json`](../metadata/examples/) loads into it unmodified.

The document is read rather than counted. It is validated at the slot against Metadata Specification Section 7.4 — root key, the three mandatory roles, the fixed file names, and identifiers that are present, `uint16` and distinct — because a document whose `cid` and `scdd` share an identifier is an authoring error rather than a card that failed, and narrating it as a run outcome would teach the wrong lesson. A role the tool does not recognize is passed over and counted in the slot line, which is what Section 5.2 asks of a controller: absent is malformed, unrecognized is not. The three identifiers it carries are then the values every `DfOpen` in the log quotes and the values the File Descriptor records in the new PDR panel show, so loading a metadata file with different identifiers renumbers the whole run.

### Added — the fifteen-record PDR repository, walked rather than tabulated

File retrieval was three log lines that named a `FileIdentifier` and moved on. The upstream management controller's actual problem at step 0 — it holds no identifier and one string — was invisible.

A new **OAC PDR Repository** panel holds the fifteen records of [`management/pdr/OAC-PDR-Reference-v0.9.md`](../pdr/): two Entity Association PDRs, then a File Descriptor PDR, a File Size Monitoring Sensor and a Device File State Sensor for each of the four management files, plus the SCDA Acceptance State Sensor. The panel is drawn in full and dimmed before the run, because the repository is a property of the card and not of the run; rows light as the walk reaches them and the current row is highlighted.

The walk the event log now narrates has one entry point, and it is a `FileName` match against a `PDRType` 30 record. Every step after it follows an identifier the step before produced, and a sensor is bound to its file by `EntityInstanceNumber`. **Nothing reads a record handle to decide what a record is.** PDR Reference Sections 3 and 4 state that handles are neither normative nor required to be contiguous or ordered, and that a controller shall not infer a record's content from its handle nor assume any ordering of the repository; the note under the panel says so, and an emulator that quietly keyed on handles would contradict its own caption. The handles shown are the Reference's worked example and their contiguity is a readability convenience.

Two values in the panel are not the Reference's to fix, and both come from live data. Each `FileIdentifier` is read out of the loaded metadata document. Each size sensor reads the real byte count of the document in hand — including the Assignment's, computed from the bytes the emulator composes between `DfOpen` and `DfClose`, which is the one file whose size the controller determines rather than discovers. Where no document has been loaded the panel falls back to the Reference's example size and marks it; implementation-chosen values keep the Reference's `*`.

The step narration gained the distinctions the panel makes visible: the three fixed-length files whose `FileMaximumSize` is an exact transferred size against the Assignment's genuine upper bound with `FatalHigh` set equal to it; `SuperiorDirectoryFileIdentifier` of `0xFFFF` on all four, so neither association is a file directory; and the Assignment as the only management file whose record advertises write capability.

Step 0 is now described in the README as **partly functional** rather than as narration. The transfers are still narration — this is an offline tool and there is no OAC to query — but the metadata file is genuinely loaded, parsed and resolved.

---

## [0.9] — 2026-12-15 — Tooling only: Insertion Emulator realigned to Base Specification v1.0-Draft, and the baseboard becomes a configuration

**No specification change.** The CID document, its schema, its field set, and its validation rules are untouched. This entry records changes to two interactive tools, three example documents, a new folder of tool input examples, and the READMEs that describe them. The example changes are confined to `metadata` and to one declared `power.excursion` array; no field was added to or removed from the CID itself.

### Added — the event log can be kept from the log panel, and copied as well as exported

The log has always been exportable, but the only control sat in the Simulation panel on the opposite
side of the window from the log itself. That is a reasonable place for a run control and a poor
place for a control that acts on the log, and the result was a tool whose export was hard to find
by looking at the thing it exports.

The Event Log panel header now carries **Copy** and **Export**. The Simulation panel keeps its
**Export Event Log** button, so nothing moved out from under anyone used to it.

**Copy** is new. It puts the log on the clipboard as the same text the `.txt` export writes —
header block, then one line per event as `[seconds]  [TYPE]  message`, chronological oldest first,
with the order stated — which is the shorter path when the log is going into a ticket or a message
rather than a file. Both destinations are rendered by one function, so a pasted log and a saved log
cannot disagree about what the run said.

The tool is normally opened straight from the filesystem, and a `file://` page is not a secure
context, so `navigator.clipboard` is usually absent rather than merely failing. The control falls
back to a hidden selection and, if the browser refuses that too, reports **Press Ctrl+C** rather
than claiming a copy that did not happen.

Both header controls are disabled until there is a log to keep. The Simulation panel's button is
left enabled and keeps its "no events to export" message, because it sits among the run controls,
where an empty log is a thing a reader may genuinely not have noticed yet.

### Fixed — an absent `minimum_lanes` is a conformant declaration, not a warning

The emulator reported `OAC minimum_lanes not declared` as a **WARN** on check 8, which pushed every
otherwise-clean card that omits the field to a **DEGRADED** verdict. The field is Optional, and
Specification Section 7.4.3 states what its absence means: *"When absent, the OAC shall operate with
any lane count the host negotiates, down to the protocol minimum."* That is a complete statement of
the card's tolerance, not a gap in the document. There is no vendor floor to test and therefore
nothing in that check that could withhold `OAC_PWR_EN`, so the outcome is now a **PASS** that says
so in those terms.

The same group was logged as `CONN0.(unnamed)`. The single-object `high_speed_lanes` form carries no
`name` by design — names exist to disambiguate groups *within an array* — so the placeholder
reported a second field as missing that the schema never asked for. A group is now labelled with the
bare connector id when the connector declares exactly one, and `connector.name` only when it
declares an array.

### Fixed — check 9 derives its required lanes instead of reading a field that does not exist

Check 9 selected the lanes it would verify with a filter on `lane.required === true`. Lane objects
carry **no** `required` property. Section 7.4.3 is explicit on this point — *"No explicit `required`
field is present on individual lane objects; the upstream management controller shall derive each
lane's required status from `minimum_lanes`"* — and no CID, connector profile, or template in this
repository has ever contained one. The filter therefore matched nothing on every conformant
document, and the check reported "no lanes marked required" and verified no pin at all. It read as
a passing check and was dead code.

Required status is now derived as the specification describes: when `minimum_lanes` is *N*, lanes 0
through *N*−1 in **both** directions form a contiguous required block whose pin assignments are
compared against the slot, and every lane above the floor is a negotiated performance lane that is
not gated here. A group declaring no floor has no required lanes and is reported as such.

The effect is that check 9 now does work. The Triple B pairing, which previously verified nothing,
verifies sixteen lane objects against the baseboard pin map; a pin assignment altered inside the
required block fails, and the same alteration above the floor does not. The Compliance Logic
diagram's field label for this check read `lanes[required=true]`, encoding the same stale model, and
now reads `lanes[0 … minimum_lanes-1]`, both directions. The `required` field on **clocking** and
**discrete signal** objects is real, is part of the schema, and was not touched.

### Renamed — the tool is no longer named for the CID alone

The *CID Insertion Emulator* is now the **OAC Insertion, Discovery and Initialization Emulator**. The old name described what the tool did before the v1.0-Draft rework. It now evaluates the CID, the SCD Definition, the composed Assignment, and the SCDA Acceptance State Sensor reading before it will model `OAC_PWR_EN`, and the CID is one of four things checked rather than the whole of it.

The folder and filename moved with the name:

| Was | Is |
|-----|-----|
| `tools/interactive/oac-cid-insertion-emulator/` | `tools/interactive/oac-insertion-emulator/` |
| `OAC-CID-Insertion-Emulator.html` | `OAC-Insertion-Discovery-Initialization-Emulator.html` |

Links to the old path are stale and will not resolve. Every reference inside this repository was updated in the same pass; the archived copies under the project reference folders were deliberately left alone, since they document earlier versions of the tool. "Insertion Emulator" remains the short form in surrounding prose.

### Changed — the hardware visualization is redrawn to the Base Specification mechanical geometry

The seating animation previously used a generic card-in-a-slot graphic built from styled HTML
blocks. Its proportions were invented, and in one respect it was materially wrong: it drew a
**single monolithic signal connector**. The Base Specification defines a seven-position high-speed
field, and a tool whose entire subject is per-connector CID evaluation should not be showing one
connector where the form factor has seven.

The scene is now hand-authored inline SVG laid out from the mechanical figures. The board is the
stepped 400 mm by 178 mm outline, with the MQD cutout removing the lower east corner — the right
edge steps in to 336 mm below a height of 125 mm. The bulkhead bracket and
its mounting tabs stand at the west edge and carry the three status LEDs. The power connector sits
on the busbar centerline at 122 mm and is drawn as two blades in one housing — +12V or +50V west,
GND east, key at the bottom centre. The high-speed field is drawn as seven bays, **CONN0 through
CONN6 ordered west to east** at the published placement pitch relative to the assembly datum, with
**CONN0 at four pair by eleven columns and CONN1 through CONN6 at four pair by eight**. The MQD
manifold fills the cutout, its west face on the cutout wall at 336 mm and its top under the
cutout ceiling, spanning 96 mm to 122 mm in height, fed by a pair of hoses off the cold plate,
with its two quick disconnects hanging from its underside into the void the cutout leaves.

**Both connector fields are drawn from the documents in hand.** The receptacles are the positions
the committed baseboard configuration wires; the card's connectors are the positions the loaded
CID declares. Each keeps its true pitch, so an omitted position leaves its gap rather than closing
up, and a position declared with `populated: false` is drawn as an empty housing — giving it
contacts would claim signals the document does not declare.

That makes the mismatch cases legible before a single check has run: a card connector over bare
baseboard is a connector the slot does not wire, and a receptacle with no connector above it is
slot capacity the card does not use. Before a slot is configured and a CID is loaded, both fields
show all seven positions, which is a statement about the form factor rather than about any card.

No image was extracted from or copied out of the specification document, and no raster or external
file was added — the drawing is vector markup inside the single HTML file, so the tool's "no
external dependencies, no network access" property is unchanged. A side effect of the move to a
scaling `viewBox` is that the scene no longer breaks below 520 px wide, where the old fixed-pixel
blocks drifted relative to the board edges.

### Changed — the baseboard is configured, not loaded as a second CID

The emulator previously asked for a baseboard capability file in `oac_cid` form. That worked arithmetically and misled conceptually: a CID is a Capability and Identification Document **an OAC publishes about itself**, and a baseboard publishes no such thing. Reusing the schema taught readers that a slot and a card are the same kind of object.

A **virtual baseboard configuration** replaces it. The slot is now defined through a dialog in the tool and stored in its own `oac_baseboard_config` format, carrying platform identity, the slot's power envelope and optional transient capability, its connector wiring, and the controller's capability — the connector profile library and the identifier namespaces its firmware recognises. It can be exported and reloaded.

The compatibility engine was not rewritten. The configuration is **projected** into a CID-comparable capability view by a single function, and every compatibility check, profile resolution, and `cid_binding` resolution reads that projection and never sees the configuration format. The two shapes meet in exactly one place.

There is no backward compatibility path and none is needed: no baseboard capability file was ever published in this repository. The format is a tool input, not a specification artifact, and carries no OCP standing.

**Configuring the slot is now a prerequisite.** The CID and SCD Definition loaders stay shut until it is done, and say why when clicked. This is not sequencing theatre — the CID is evaluated *against* the slot and the Assignment is composed *from* platform values the slot supplies, so neither operation has an input before the configuration exists. A management controller knows its own platform long before a card arrives.

Reconfiguring after a run clears the screen. Results produced against a slot that no longer exists would otherwise read as current.

### Changed — the slot's rail is `voltage`, not `input_voltage`

The configuration dialog's Slot Power Delivery section labelled the rail **Input Voltage**, and the exported document carried it as `oac_baseboard_config.slot.input_voltage`. Both were inherited from the CID, and both named the field from the wrong end of the connector: the slot *supplies* that rail. The label is now **Voltage** and the key is now `slot.voltage`.

The CID is unchanged. `power.primary.input_voltage` keeps its name, because for an OAC the rail genuinely is an input, and renaming it would make the document wrong in the opposite direction. The two vocabularies meet where they already met — at the single function that projects the configuration into its CID-comparable capability view — so no compatibility check, profile resolution, or Assignment composition was touched.

The three shipped examples were regenerated against the new key. A configuration exported before this change will not load silently: the dialog's validation now recognises a stray `input_voltage` and says that the slot voltage moved to `voltage` and the value needs reselecting, rather than letting the missing rail surface later as a CID voltage-mismatch failure that blames the card.

### Added — three example baseboard configurations

`tools/interactive/oac-insertion-emulator/baseboards/` — now
[`../tools/interactive/oac-insertion-discovery-initialization-emulator/baseboards/`](../tools/interactive/oac-insertion-discovery-initialization-emulator/baseboards/) — holds a three-connector 2500 W / 100 A slot with the full profile library, a high-power 5000 W / 125 A slot that declares its own transient envelope and recognises a vendor PEN namespace, and a 2500 W / 125 A slot whose controller holds **no profile library at all**.

The third is the instructive one. It accepts the Triple B CID, which declares its connector explicitly, and refuses the Triple A CID, whose profile reference it cannot resolve — the sequence stops at check 6, the Definition is never retrieved, and the acceptance sensor stays at state 3. An empty library is a legitimate platform, not a broken file.

Each example states the CID and Definition pairings it is built for and the outcome to expect. Their README documents the format, its validation rules, and what the dialog refuses to commit.

### Added — the composed Assignment is exposed and exportable

The Assignment the controller composes is now shown as a complete `oac_scda` document and can be exported. Previously it existed only as internal state, which made the configuration phase the one part of the sequence a reader had to take on trust.

Its contents follow the configuration. A slot configured as slot 7 produces `"ocp.slot_id": 7`; a controller whose recognised namespaces omit a vendor PEN skips that vendor's fields under SCD Specification Annex B step 3d.

The document is written **before** validation runs, so an Assignment the OAC goes on to reject is still exportable. That is deliberate: a rejected Assignment is the one most worth examining, and the SCD Specification defines no rejection vocabulary that would explain it. The exported file is accepted by [`validate-scd.py`](../scd/tools/), so an emulator run can be cross-checked against the independent validator — the two should agree on the acceptance state, and a disagreement is worth reporting.

### Changed — Platform Policy rows backed by the configuration are locked

`ocp.slot_id` and `ocp.max_power_w` are platform facts, not policy choices. Both rows are now pre-filled from the baseboard configuration, locked, and marked with their provenance instead of an omit checkbox; the marker says which side supplied the power figure when the slot offers more than the OAC declares. Allowing an operator to contradict the configuration just committed would only produce an Assignment no real controller would compose.

The initial power set points stay editable on purpose. They are a decision about how to bring a particular card up, not a property of the slot.

Whether a row starts omitted now follows the configuration's recognised namespace list rather than a hardcoded rule about the `pen.` prefix. Configure a controller that knows a vendor's PEN and its fields are answered; leave it out and they are skipped.

### Added — a controller profile library, and connector profile resolution as CID check 6

The emulator previously had no notion of which connector profiles a platform recognises, which meant a CID declaring `connector_profile` was carried past the pin-level checks with nothing to compare. The emulator now holds the profiles this controller's firmware recognises — originally as a fourth loader, and, as of the baseboard configuration change recorded below, as part of the baseboard configuration itself — and a new **check 6, Connector Profile Resolution**, runs before the per-connector checks and expands resolved references into pin-level form. The remaining checks renumber from 6–11 to 7–12.

Its outcomes mirror the [Compliance Logic](tools/interactive/oac-cid-compliance-logic/) diagram exactly: an unrecognised `OAC-PROF-` identifier fails, a missing `VENDOR-` profile FRU File fails, a populated connector declaring neither a profile nor an explicit `high_speed_lanes` fails, and a connector declaring **both** fails, since Specification Section 8.2 makes them mutually exclusive — a profile is not a set of defaults to be partially overridden.

The check had to be inserted before the pin-level checks rather than appended, because those checks compare sections a profile-declared connector does not carry until the reference is expanded. Resolution also feeds the SCD phase: a protocol group declared inside a profile is a legitimate `cid_binding` target, so a Definition binding into a profile-declared connector now resolves when the controller holds the profile and fails to resolve when it does not — the same behaviour `validate-scd.py` gets from `--profiles`.

An empty profile library is a supported and useful configuration. It is the shortest demonstration that an unresolvable profile reference leaves a controller with no pinout to validate and no basis for a power decision.

`applicable_conns` is matched against the connector id with the range form understood: `CONN1-6` covers `CONN1` through `CONN6`, and the bare `CONN` token covers any connector. Treating `CONN1-6` as a literal string is the easy mistake, and it produces a warning on every multi-connector profile in [`profiles/`](profiles/).

### Changed — the event log reads newest first

The on-screen log now inserts at the top. It is read while the sequence is still playing, so the line that just arrived is the one worth having under the eye, and the timestamps carry the true order regardless. The exported `.txt` was deliberately **not** reversed: a log read afterwards as a document wants to run forward in time. Both the panel header and the export header state which order they are in, because an unlabelled reversed log is read wrong.

### Changed — the connector-profile example CID declares `power.excursion`

[`examples/v0.9/OAC-CID-0.9-50V-125A-2500W-ProfileRef.json`](examples/v0.9/) now declares a six-point excursion profile on the recommended interval grid of Table 7.3.2-2. It was the only remaining example CID with no declaration, which made it the one file that produced the "uncharacterized, not zero" warning on every emulator run — unhelpful in the document most often loaded first.

The declared peak of 2.00 at 10 µs implies exactly 100 A at the +50V input, which is the BK125 connector's derated continuous rating. That is deliberate: it keeps this example clear of the open question about pulse-current ratings that the pulse-current excursion example exists to raise. Every point sits inside the piecewise Section 10.1.4 envelope.

The two `metadata` defects recorded in that directory's README — the absent `schema_version` and `oac_spec_revision`, and the description reading "645W OPL-EMG" against a declared 625 — were deliberately left alone by *that* change, so that neither would be obscured by it. They are corrected separately below.

### Fixed — the two original example CIDs declare their required metadata

[`examples/v0.9/OAC-CID-0.9-50V-125A-2500W-ProfileRef.json`](examples/v0.9/) and [`examples/v0.9/OAC-CID-0.9-50V-100A-2500W-MixedDefinition.json`](examples/v0.9/) carried a `metadata` object holding nothing but a `description`. Table 7.2-1 marks **`schema_version` and `oac_spec_revision` as Required**, and these were the only two CIDs in the repository missing either. Both now declare `"0.9"` for each.

The omission was not cosmetic. `oac_spec_revision` is what CID check 12 compares a card against, so an example shipped as a reference was the one file that could not exercise the last check in the sequence — and a reader copying it as a starting point inherited a non-conformant document.

The same two descriptions also read "645W OPL-EMG" against a declared `opl_emg_w` of `625`. The free text now states 625. The declared value is unchanged and always governed; only the prose was wrong.

Nothing structural moved — no connector declaration, pin map, profile reference, or power envelope in either file was touched. The three excursion examples were already conformant and are unmodified. With these closed, every example in `examples/v0.9/` declares the metadata the specification requires, and the directory README's Known Issues section is now empty.

### Changed — the Insertion Emulator now models both power-enable gates

The emulator encoded a v0.9-era sequence that went from "the CID checks passed" directly to asserting `OAC_PWR_EN`. Base Specification v1.0-Draft §10.2.6.2 requires **two** gates — successful CID-based compatibility validation *and* SCDA acceptance reported by the SCDA Acceptance State Sensor — with an entire mandatory configuration phase between them. The old narration taught the wrong model, and the wrong model is the one that produces a card sitting dark in a slot whose CID checks all passed.

- The sequence is rebuilt around the six numbered operations of v1.0-Draft §10.2.7.1, with Metadata discovery, interoperability determination, configuration, delivery and validation, and the acceptance gate each shown as a distinct labelled step. The order is normative and the diagram set in [`base_specification_artifacts/sequencing_uml/`](../../base_specification_artifacts/sequencing_uml/) now carries matching `_v1.0-Draft` figures.

- **The SCD phase is functional, not narrated.** The tool takes a further input file, an [SCD Definition](../scd/), checks its Definition conformance against the CID, resolves its binding objects, composes an Assignment per SCD Specification Annex B, runs the Section 11.3.1 validation checks in order, and lights the resulting state on an SCDA Acceptance State Sensor card. A Platform Policy panel lets the operator supply or omit each field, so the Section 7.7 Missing Configuration path — a required field left unsupplied is **not** a rejection — can be reached deliberately rather than described.

- The insertion animation is reframed as **mechanical seating into an unpowered slot**. The OAC does not support hot insertion or hot removal, and the O-state sequence begins when the platform applies +12V_AUX. The log also records that gating +12V_AUX on the presence signal is optional under §10.2.7.1.1, because reading the presence edge as a hot-plug trigger is the common misreading of that phase.

- The primary power ordering is now drawn explicitly: the busbar is energized at the CID-declared voltage and **confirmed present and in range before** `OAC_PWR_EN` is asserted, and the accepted configuration latches on the O3 to O4 transition as an OAC-side action.

### Fixed — two defects in the CID high-speed lane checks

Both were pre-existing and both produced findings that were not real. These are the checks numbered **8 and 9** after the renumbering above; they were 7 and 8 when the defects were found.

- **The lane-parameter check compared `link_role`**, a field removed from the v0.9 schema because link topology has no bearing on the power decision. Every run therefore emitted a spurious warning that the field was undeclared. The comparison is removed.

- **The lane-parameter and lane-pin checks read `high_speed_lanes` as a single object.** The field is polymorphic — a single object, an array of objects, or absent — and the baseboard capability format documented in the tools README uses the array form. Against an array every field read as undefined, producing spurious warnings about undeclared protocol, direction, and lane counts, and silently skipping every group after the first on a multi-group connector. Both checks now normalize the three shapes and pair OAC groups to baseboard groups **by name**, never by array position; an array index carries no meaning, and group names are unique within a connector, so the connector-and-name pair is the key. Findings are reported per group.

### Note on draft status

The sequencing the tool animates tracks an unratified working draft. The tool carries a badge saying so and the READMEs state it in every place the tool is described. The artifact schemas it reads remain v0.9. These two versions are independent and must not be conflated.

---

## [0.9] — 2026-12-01 — Workstream review revision 4

In-place revision of the v0.9 document. **Not breaking, and the CID itself does not change at all.** No schema key, no field, no constraint, no rejection behaviour, no tooling. The CID remains a FRU Data File classified `FRUDataFile` and retrieved per PLDM for FRU Data (DSP0257), and a CID conformant to revision 3 is conformant to this one.

One sentence is corrected. It described a *different* document and was made wrong by a change in [OAC-SCD-SPEC](../scd/specification/) — see its [CHANGELOG](../scd/CHANGELOG.md), revision 5. Separately, the PDR citations are rebased onto the DMTF specification that now carries the PDR definitions, and Annex B becomes a pointer to a consolidated reference.

### Changed

- **Section 6.1** described the Slot Configuration Definition as "a separate FRU Data File published by the same OAC management controller." It is no longer FRU data. The sentence now names it the Slot Configuration Data (SCD) Definition, records that it is a Device File classified `OtherFile` and retrieved per DSP0242, and states why the two documents are classified differently: the CID is an inventory of what the card has on its connectors, settled before installation, while the SCD Definition is a negotiation template that exists to be answered by the platform.

  The reason for spelling this out rather than deleting the clause is that the asymmetry is surprising on first encounter. A reader who finds the CID classified `FRUDataFile` and the SCD Definition classified `OtherFile`, with no explanation at either end, will reasonably suspect one of them is a mistake.

### Changed — PDR citations rebased onto DSP0251

- **Every citation naming DSP0248 as the source of a PDR record format or field now names DSP0251.** DMTF carried the PDR definitions in DSP0248 through version 1.3.1 and relocated them into DSP0251 v1.0.0, *PLDM Platform Descriptor Record (PDR) Specification*, concurrently with DSP0248 v1.4.0. Section 6.3 is the only clause affected; it cites DSP0251 for the File Descriptor PDR and for the `FileIdentifier` uniqueness rule, and carries a note recording the relocation so that an implementer working from DSP0248 1.3.1 knows the same records are there.

- **Section 2** adds DSP0251 v1.0.0 to the normative references and advances DSP0248 to v1.4.0. Citations to DSP0248 that concern PLDM monitoring and control behaviour — reading a sensor, setting an effecter — are unchanged, because that behaviour did not move.

  No requirement changes. The records an OAC publishes, and every field value this specification fixes on them, are the same before and after; only the document a reader is sent to for the record format is different.

### Changed — Annex B becomes a pointer

- **Annex B keeps its letter and its heading; its body is replaced by a pointer** to the OAC PDR Reference at [`management/pdr/`](../pdr/). Cross-references into Annex B still resolve, and no following annex letter moves.

  Tables B-1 through B-4 duplicated material that OAC-SCD-SPEC Annex C and OAC-METADATA-SPEC Annex B also carried in part. The fields most exposed to drift between the three — `ContainerID`, `PLDMTerminusHandle`, and the entity instance numbering that binds a sensor to its file — are shared across all four management files, so they are exactly the fields a reader has to see together. The consolidated reference is informative; this specification continues to carry every requirement.

- **A gap is recorded rather than closed.** OAC-METADATA-SPEC Section 6.3 and OAC-SCD-SPEC Section 6.3 each require `SuperiorDirectoryFileIdentifier` to be `0xFFFF` on their own files' File Descriptor PDRs, absent a directory. This specification has never stated it for the CID, and does not state it now. Nothing turns on the silence — the OAC management files are a flat set and no specification provides for a directory — but the four files should be stated alike, and the PDR Reference Section 12 carries the item for workstream resolution.

---

## [0.9] — 2026-11-09 — Workstream review revision 3

Third in-place revision of the v0.9 document. The version identifier is unchanged, by workstream decision: every change below is additive or confined to discovery, and a reader holding the CID, SCD, and Metadata documents should not have to reconcile three revision numbers to know the set is consistent.

Three changes to the specification, plus the tooling that implements them. The first resolves the open item that Section 6.3 had carried since the first publication of this document. The second and third implement the power excursion proposal — the nesting clarification is listed separately because it stands on its own, but it is the prerequisite the proposal identified as the one item that had to be settled before the field could be adopted safely.

### Changed — file discovery now goes through the OAC Metadata file

**Breaking for upstream management controllers.** A controller that locates the CID by matching the `FileName` `OAC_CID.json` against the OAC's File Descriptor PDRs will not work against an OAC built to this revision. OAC implementations are affected only by the addition of the metadata file itself; no field on the CID's own File Descriptor PDR changes value.

- **Section 6.3 is rewritten, and its WORK IN PROGRESS annotation is lifted.** The annotation had flagged the hard-coded `FileName` and the match-on-name-then-open-by-identifier sequence as under review, and named the metadata-file alternative as the thing being considered. The workstream has adopted that alternative. Discovery now proceeds from the OAC Metadata file, defined in the new [OAC-METADATA-SPEC](../metadata/specification/); the CID is declared under its `cid` role, and a controller resolves that role to obtain the `FileIdentifier` it opens.

- **`FileName` remains `OAC_CID.json` and remains fixed.** This is worth stating plainly because it reads as a contradiction. The name is no longer the discovery mechanism — it is descriptive, retained so the CID stays identifiable in a PDR repository dump, in a firmware image, and to diagnostic tooling, and so that the `file_name` the metadata advertises can be checked against the record it describes. An OAC shall assign the name to no other file.

- **Fallback is prohibited, not merely discouraged.** A controller whose metadata retrieval fails shall not drop back to matching `OAC_CID.json`. That shim is the obvious compatibility move and it is exactly the wrong one: it energizes a slot on data obtained by a path the OAC never advertised, which is the failure the whole management model exists to prevent.

- **Section 9.2 step 3 is rewritten** to retrieve and validate the metadata file and resolve the `cid` role, and the step list now states what changed and why rather than leaving an implementer to infer it from a diff. The failure paragraph is extended to cover metadata retrieval failure and the dangling-identifier case — a `FileIdentifier` advertised under `cid` for which no File Descriptor PDR exists is a *malformed metadata document*, not a missing CID, because the card said the file was there and it was not.

- **Table 10.1-1 gains two OAC rows** — declare the CID under the `cid` role, and assign `OAC_CID.json` to no other file. **Table 10.2-1's locate-by-FileName row is replaced** by a resolve-the-`cid`-role row, and a second row is added prohibiting the fallback.

- **Annex B's scoping NOTE is removed.** It existed only to mark the annex's values provisional to the extent Section 6.3 was provisional. Section 6.3 is settled, so the note has nothing left to scope. Table B-2's `FileName` and `FileIdentifier` rows are reworded: the name is no longer "the discriminator an upstream management controller matches on."

- **Section 2 adds OAC-METADATA-SPEC** to the normative references.

### Changed — unrecognized keys are ignored at every level of nesting

**Section 7.1.** The rule previously read, in a single sentence shared with the vendor-prefix requirement, that "the upstream management controller shall ignore unrecognized keys" — stated among the rules governing top-level keys within `"oac_cid"`, and so readable as scoped to that level alone.

It is now stated separately and explicitly for any level of nesting, with the reason given: scoped to the top level, the rule leaves undefined the behavior of a controller that meets an unfamiliar member inside `"power"`, inside a connector object, or inside anything nested within them — which is exactly where this specification's own extensions arrive, the `power.excursion` array below being the immediate case. A paragraph is added clarifying that ignoring a key means proceeding as though it were absent, and does not license treating the containing object as malformed or skipping validation of the keys that *are* recognized.

This is a clarification rather than a new requirement, but it is a load-bearing one: a controller that rejected an unfamiliar nested key would be conformant under the old wording's narrowest reading, and would fail against every CID carrying an extension.

### Added — `power.excursion`, an optional declared power excursion profile

Adopted from proposal `2026-11-power-excursion`. **Additive and backward compatible in both directions.** A controller that does not implement the field ignores it under the nesting rule above and budgets as it does today; an OAC that does not declare it is budgeted against the Base Specification ceiling, which is today's behavior.

- **Section 7.3 is amended.** `"power"` now has two members: the mandatory `"primary"` and the optional `"excursion"`. The division is stated as sustained versus transient, and the absence of `"excursion"` is given its meaning explicitly — an OAC that omits it has not claimed it makes no excursions, it has declined to characterize them.

- **New Section 7.3.2 defines the field.** A bare array of 2 to 8 `{ interval_us, ratio_max }` entries in strictly ascending interval order. The shape is a bare array rather than an object because the quantity being declared is one curve, and an enclosing object would exist to hold a single key.

- **`ratio_max` is normalized to `opl_max_w` and to nothing else.** Two consequences are stated in the specification because neither is what a reader expects: the profile does not rescale at OPL-EFF, so a lower sustained level does not buy a larger absolute excursion; and the profile applies only at OPL-MAX and OPL-EFF, with an effective ratio of 1 at OPL-RED, OPL-EMG, and OPL-SET. An excursion allowance at a level entered specifically to relieve a platform constraint would defeat the level. No `reference_level` field and no absolute peak wattage field are defined — both would be derivable from `opl_max_w`, and a derivable field is a field that can disagree with its source.

- **Table 7.3.2-2 recommends a canonical interval grid** of 10, 100, 1,000, 10,000, 100,000, and 1,000,000 microseconds, so that profiles from different vendors compare without interpolation. The ceilings tabulated beside it are the Base Specification Section 10.1.4 envelope rounded *down* to two decimal places — `4 − 0.2171 × ln(1000)` is 2.5003, not 2.5000 — and the specification directs validators to evaluate the envelope rather than consult the table, because a conformant declaration may sit in the gap. The envelope is stated piecewise, which Table 29 of the Base Specification makes explicit and which the logarithmic form alone does not: it is 3 for T ≤ 100 µs and 1 for T ≥ 1,000,000 µs, and the logarithm applies strictly between them. A validator that extrapolates the logarithm to 10 µs admits a ratio of 3.50 against a true ceiling of 3.

- **Interpolation is nearest-shorter-interval, not linear.** For an undeclared interval T the controller uses the `ratio_max` of the nearest declared interval shorter than T; below the shortest declared point it uses the Section 10.1.4 envelope; above the longest it uses the longest point's ratio. The rule rounds toward the larger ratio in every direction, which is the conservative direction for a power budget. Linear interpolation would hand the controller a smaller number than the OAC actually guaranteed, about a gap the OAC guaranteed nothing across.

- **Section 9.3 gains check 12 and new Table 9.3-1**, carrying six checks: ascending intervals, `ratio_max` within the Section 10.1.4 envelope, monotonically non-increasing ratios, `ratio_max` ≥ 1.0, 2-to-8 entry count, and the implied peak current. The envelope check is the one that makes the field enforceable rather than advisory; without it a declaration constrains nothing.

- **The implied-current check is reported, not judged.** `ratio_max × opl_max_w ÷ input_voltage` is computed and logged but no threshold is applied, because the Base Specification states rated and derated *continuous* current for BK100 and BK125 and continuous current is a thermal figure. It is not comparable to a 10 microsecond transient, and no pulse rating exists to compare against. The question of whether the connectors carry an I²t limit or a current-versus-duration curve is open with the connector and mechanical subgroup; if one arrives, this check can be promoted from informational to normative without any change to the field.

- **Tables 10.1-1 and 10.2-1 gain conditional conformance rows.** Five OAC rows, all classified *Mandatory (if power.excursion present)* except the declaration itself, which is Optional. Five controller rows, including the obligation to budget against the Section 10.1.4 envelope when the field is absent and the prohibition on linear interpolation. The controller table also gains the nesting rule from the previous section, which had been stated in Section 7.1 without a conformance row.

- **Annex A.1 now declares an excursion profile**, and the accompanying discussion works the arithmetic through: at `opl_max_w` of 3,000 W the 2.8 ratio at 10 microseconds implies 168 A at the +50V input, against 180 A had the OAC declared nothing. The example is annotated this way because the implied current is above the BK125 derated continuous rating and a reader meeting that for the first time will reasonably suspect a validation failure. Sections 5 and 7.6 are updated in step: the overview lists excursion behavior among the declared categories, and the ordering conventions fix `primary` before `excursion` and `interval_us` before `ratio_max`.

**Not in this revision.** The proposal's companion SCD field, `ocp.excursion_ratio_max`, which would let a platform clamp a declared profile from the Assignment side, is not adopted here. The CID half stands alone: it improves the platform's budget whether or not the clamp exists.

### Changed — tooling

All three interactive tools are updated in the same pass, per this project's rule that a field is not adopted until the tooling that produces and consumes it agrees with the specification.

- **CID Editor.** A new Power Excursion card, off by default. The recommended grid of Table 7.3.2-2 loads in one click, or intervals can be entered by hand; each row displays the Section 10.1.4 ceiling beside the declared ratio, and a plot draws the declared profile against the envelope. The profile is drawn as a **step function**, because the nearest-shorter-interval rule is literally a step — a connected line would show the reader an interpolation the specification does not permit. All six checks of Table 9.3-1 run live, and the implied-current figure is emitted as an informational warning rather than an error.

- **Insertion Emulator.** A new check 5, evaluating the declared profile against the slot's transient capability. The comparison is made in **absolute watts**, not ratio against ratio: each document's ratios are normalized to its own `opl_max_w`, so comparing them directly is meaningless when the two OPL-MAX values differ. A baseboard that declares no profile is assumed to support the full Section 10.1.4 envelope, since the Base Specification requires it to tolerate any conformant OAC. A malformed OAC profile is rejected rather than budgeted against — the log states that the transient budget was not evaluated instead of reporting a PASS it did not earn. The remaining checks renumber from 5–10 to 6–11.

- **Compliance Logic diagram.** A new check 6 card, and the flow now starts from the OAC Metadata file rather than from an already-retrieved CID. Three pre-existing defects are fixed while the file was open: the verdict condition read "checks 1–11" against a 12-check diagram and now reads 1–13; the high-speed lane check compared `link_role`, which was removed from the v0.9 schema in revision 2; and the profile resolution check described a profile as a set of defaults that could be partially overridden, which Section 8.2 prohibits. The caveat note in its README, recording that the diagram had not been regenerated since the Section 8.3 to 9.3 renumbering, is retired because the diagram now has been.

- **Version strings.** Stale `0.7` and `0.8` strings surviving in the Editor's About panel and export-filename fallbacks and in the Insertion Emulator's subtitle and log banner are corrected to `0.9`. These were cosmetic — the field sets and rules were already v0.9 — but they were the kind of cosmetic error that gets quoted back as fact.

---

## [0.9] — 2026-10-09 — Workstream review revision 2

Second in-place revision of the v0.9 document, applying three decisions taken in the OCP OAC
workstream review of 2026-10-09. The version identifier is unchanged.

### Changed

- **Table 7.3.1-1 `opl_set_max_w` removed** — the configurable OPL-SET range is now bounded below by
  `opl_set_min_w` and above by `opl_max_w`. A settable level above the OAC's maximum validated
  operating point would not be a valid operating point, so a separately declared ceiling could only
  restate `opl_max_w` or contradict it. The presence of `opl_set_min_w` is now what declares OPL-SET
  support. Section 7.3.1 and the Section 10.1 compliance table were reworded accordingly.
- **Connector profile `is_conn0` replaced by `applicable_conns`** — a boolean naming one connector
  position could not express a CABLE profile at all, and it stated the answer rather than the
  question. `applicable_conns` is a non-empty array of position tokens drawn from `"CONN0"`,
  `"CONN1"` through `"CONN6"`, the all-six shorthand `"CONN1-6"`, and `"CABLE"`, each token
  appearing at most once. A profile may therefore be ratified against one specific position, against
  an arbitrary subset of CONN1 through CONN6, or against all six. CONN1 through CONN6 share a pin
  field, so naming one of them is not an electrical claim; it records where the profile was ratified
  for use, which is a property of the baseboard the profile was drawn up against rather than of the
  connector. What the array shall not do is mix geometry classes: CONN0 has nine assignable columns,
  CONN1 through CONN6 have eight, and CABLE is its own case, so an array spanning more than one of
  them would leave the assignable column count of the profile undefined and shall be treated as
  unrecognized.
- **Profile identifier grammar extended to `CABLE` and to per-position segments** — the connector
  segment of a profile identifier is now `CONN0`, one of `CONN1` through `CONN6`, `CONN`, or
  `CABLE`. Section 8.3 makes the segment derived rather than independent information: `["CONN0"]`
  yields `CONN0`; a single-token array naming one of CONN1 through CONN6 yields that position, so
  `["CONN6"]` yields `OAC-PROF-CONN6-…`; an array naming more than one of them, including by the
  `"CONN1-6"` shorthand, yields `CONN`; and `["CABLE"]` yields `CABLE`. A profile whose segment
  and `applicable_conns` value disagree shall be treated as unrecognized. Per-position segments
  fragment the namespace by design — the identifier records what the profile was ratified for, not
  every position that would accept it physically. The existing namespace is unaffected — no ratified
  identifier changes.
- **`presence_detect` object flattened to the `mpesti_capable` field** — the wrapper object held one
  field, and its optionality made the absent case ambiguous to tooling. `mpesti_capable` is now a
  direct member of the connector object, defined in Table 7.4.1-1 alongside the other top-level
  connector fields. It is **required in the CONN0 connector object and prohibited in the CONN1
  through CONN6 and CABLE connector objects**, because the M-PESTI overload is defined only for
  CONN0. A `false` value is now a positive statement that the overload is not implemented rather
  than an absence of information. Section 7.4.2 was retitled from "presence_detect Object" to
  "mpesti_capable Field" rather than deleted, so Sections 7.4.3 through 7.4.5 and every
  cross-reference to them are unchanged. Table 7.4.2-1 was removed.
- **Section 7.6 field ordering** — a sixth rule fixes the order of the top-level connector fields as
  `id`, `populated`, `impedance_ohm`, `mpesti_capable` (CONN0 only), `connector_profile`, followed by
  the signal sections in the order `high_speed_lanes`, `clocking`, `discrete_signals`.
- **Section 8.5 open case restated** — the first work-in-progress case is now expressed in terms of
  `["CONN1-6"]`. `applicable_conns` can express the resolution directly, as `["CONN0", "CONN1-6"]`,
  once the workstream settles the ninth column; the prohibition in Table 8.4-1 on mixing geometry
  classes within one array is what holds the case closed in the meantime. The case itself remains
  open.

### Revisited from the 2026-10-08 revision

- The 2026-10-08 revision recorded the collapse of `opl_set_min_w` and `opl_set_max_w` as declined.
  That decision stands for the **floor**, and for the reason recorded then: `opl_set_min_w` is what
  lets a vendor keep a platform from throttling the OAC into uselessness. Only the **ceiling** is
  removed here, and it is removed as redundant with `opl_max_w` specifically. The floor is not up
  for re-proposal.

### Associated artifacts

- **OAC SCD Specification v0.9** — `opl_set_max_w` was load-bearing in the SCD and could not be left
  behind. The Section 9 `ocp.initial_power_level_set_w` effecter `Range.max`, the Section 12 clamp,
  the Section 12 mandatory conformance row, the Section 7 placement narrative, the Section 13
  embedded CID fragment, and SCD Examples B and C now bound the effecter by `opl_max_w`.
- **`scd/tools/validate-scd.py`** — the `POWER_REGISTRY` entry for `ocp.initial_power_level_set_w`
  resolves its upper bound to `opl_max_w`.
- **Connector profiles** — all four ratified profiles and their `-minified` variants carry
  `applicable_conns` in place of `is_conn0`.
- **CID template and examples** — `opl_set_max_w` removed; `mpesti_capable` added to every CONN0
  connector object in the CID examples, the SCD examples, and both Annex A documents.
- **`OAC-CID-Editor.html`** — the `opl_set_max_w` input removed, the `is_conn0` checkbox replaced by
  an `applicable_conns` control, and `mpesti_capable` emitted as a flat field in Section 7.6 order.
  The `applicable_conns` control is a row of per-position checkboxes — CONN0, CONN1 through CONN6,
  and CABLE — that enforces the no-mixed-class rule interactively and can never be left empty.
  Selecting all six of CONN1 through CONN6 emits the `"CONN1-6"` shorthand. The selection drives the
  pin map column count and the connector segment of the suggested identifier, so a profile ratified
  against one position is offered `OAC-PROF-CONN6-…` rather than `OAC-PROF-CONN-…`. Switching away
  from CONN0 still prompts before clearing column-9 pin assignments, and declining the prompt now
  restores the previous selection rather than snapping back to CONN0. The loader still reads
  pre-revision documents: `is_conn0` and `presence_detect` are accepted on input and reported as
  superseded, so existing work is not lost.
- **`OAC-CID-Editor.html` CID-mode placement check** — now that a profile identifier can name one
  specific position, the editor verifies in CID mode that a referenced `connector_profile` is
  applied to a position its connector segment names, per the Section 8.5 rejection rule. The segment
  is derivable from the identifier alone, so no profile document is needed to make the check.

---

## [0.9] — 2026-10-08 — Workstream review revision

Revision of the published v0.9 document in response to the OAC workstream review recorded in
`OAC_WS_CID_Feedback_20261008.docx`. The version identifier is unchanged; v0.9 was edited in place.

### Added

- **Section 8, Connector Profile JSON Document Structure** — connector profiles are no longer a
  subsection of the `connectors` array. The former Sections 7.4.1.1 (mutual exclusivity), 7.4.1.2
  (profile identifiers), and 7.4.1.3 (profile file format) are now Sections 8.2, 8.3, and 8.4, joined
  by a new 8.1 General and a new 8.5 Profile Applicability to Connector Positions. Section 8 is
  written to reference Section 7 for shared field definitions and to state its differences from it
  explicitly. CID Retrieval and Validation moved from Section 8 to Section 9, and Compliance from
  Section 9 to Section 10; Annex C became Annex B.
- **Table 7.4.3-2, lanes Array Element Fields** — the lane-level fields `lane_index`, `direction`,
  `pin_positive`, and `pin_negative` are now a table of their own. Table 7.4.3-1 gains an explicit
  `lanes` row and describes the protocol group alone. The two had previously been run together into
  a single malformed table, which made it look as though lane counts and individual pin assignments
  were fields of the same object.
- **Section 9.3 validation item 11** — a connector that carries high-speed signals but declares
  neither a profile nor explicit lane definitions is incompletely defined, and the slot shall not be
  energized.
- **Normative references DSP0236, DSP0248, and DSP0249** — all three were cited normatively in the
  body without appearing in Section 2.

### Changed

- **Mechanical keying and the CID** (Sections 1 and 5) — rewritten. Keying discriminates on exactly
  one attribute, the +12 V / +50 V primary input voltage class, per Base Specification Section
  7.9.3.1. For every other class of incompatibility the CID *is* the enforcement mechanism and is
  intended to be, which is safe because the primary busbar is not energized until interoperability
  has been determined from the CID and configuration applied through the SCD. The previous claim that
  the CID "shall not be used as a substitute for hardware mechanical keying" is withdrawn.
- **Section 6.3 Fixed Length File semantics** — the CID's size is fixed for as long as a given CID is
  being served, not across firmware updates. A firmware update may replace the CID with one of a
  different size, and `FileMaximumSize` is updated accordingly. The previous "size unchanged between
  firmware updates" wording was incorrect.
- **Section 7.2.2 `platform_token`** — "closed platform" replaced throughout by "tightly coupled" and
  "validated pairings", with a new paragraph stating that a validated pairing is defined by the act
  of validation and not by who owns the two parts. Three of the six constraints — multi-vendor,
  multi-generation, and open-market use — are demoted from *shall* to advisory notes; the matched-set
  requirement, the unrecognized-token fallback, and the `iana_pen` dependency remain *shall*.
- **Section 7.4.2 `presence_detect`** — rewritten. Presence detection is neither optional nor
  negotiable; every populated connector ties Pin A1 to GND per Base Specification Section 9.4.8.2.12,
  and that is never declared in the CID. The object exists for exactly one purpose, to declare the
  M-PESTI overload on CONN0 Pin A1 permitted by Base Specification Section 9.4.8.2.12.1. Its absence
  is complete information, not missing information.
- **Section 7.4.3 `high_speed_lanes` presence** — stated as three explicit rules keyed on whether the
  connector declares a `connector_profile`, replacing "optional … if and only if". The section now
  says plainly that the field is optional only in the sense that a conformant connector object may
  omit it, never in the sense of a free choice.
- **Section 8.3 profile knowledge requirement** — a conformant upstream management controller carries
  built-in knowledge of the ratified profiles *its baseboard can support*, not of every ratified
  profile, and handles every other identifier robustly rather than treating it as a parse failure.
  The previous text required knowledge of all ratified profiles and said "baseboard management
  controllers".
- **Section 6.2** — the `-minified` suffix paragraph relocated here from the connector profile
  identifier section, generalized to cover profile files as well as the CID.
- **Section 6.2 encoding is no longer a mandate.** The relocated text had hardened into a
  requirement that production OACs publish minified JSON, with expanded format merely
  tolerated. That was never the intent. Expanded and minified are now both stated to be
  valid encodings of the CID; an upstream management controller shall accept either and
  shall not reject a CID, or treat it as malformed, over its whitespace encoding. Minified
  is **recommended** for production CID files as a size and retrieval-latency optimization,
  and the clause says so explicitly. Section 3.5 no longer restricts expanded format to
  authoring and debugging "only", Section 3.6 no longer calls minified "the normative
  encoding", and the Annex B file-size sensor reading is no longer described as the
  minified byte count. For profile files, the minified form is now the *recommended* choice
  for firmware integration rather than one that "takes precedence". Matching corrections
  were made in `README.md`, `specification/README.md`, `templates/v0.9/README.md`, and
  `examples/v0.9/README.md`, each of which had restated the mandate.
- **Section 9.1 storage and exposure** — the CID is stored in non-volatile memory on the OAC and
  *exposed* by the OAC management controller. Storage and exposure are now distinguished explicitly.
  "the OAC adapter's management controller" is gone, as is a duplicated "upstream upstream".
- **Section 9.4 retrieval timeout** — the ≥ 5 s floor is retained; the justification "to accommodate
  adapters with management controllers that perform initialization at power-on" is deleted, since
  `OAC_MC_RDY` is already asserted before retrieval begins.
- **Annex A** — replaced. Two complete, labelled, schema-valid documents: A.1 Profile-Referencing CID
  and A.2 Explicitly Defined CID, with the prose between them reworked. The previous second example
  combined `connector_profile` with an explicit `discrete_signals` override on the same connector,
  which Section 8.2 prohibits and the CID editor already rejects, and referenced a malformed profile
  identifier. The first example declared no signal definitions of any kind.
- **Terminology** — the document now says "the OAC" throughout, matching the SCD specification.
  "adapter" is reserved for the proper name *Open Adapter Card*. "Baseboard management controller"
  is gone in favour of "upstream management controller".
- **Base Specification cross-references** — Sections 9.1.1, 9.1.2, and 9.1.4 corrected to 10.1.1,
  10.1.2, and 10.1.4 against the v0.9-Final numbering.
- **Section 2** — the `OCP OAC v0.9` row cited "Version 0.8"; corrected. The MessagePack and
  RFC 1952 rows are removed, orphaned when compression was dropped at v0.9. DSP0242 is now cited
  undated, matching the SCD specification's convention.
- **Contents block** — rebuilt. It had numbered the Section 7 subsections one lower than the body and
  listed Compliance as Section 10 while the body numbered it 9.
- **Numbering gaps closed** — Section 7.4.3.2 became 7.4.3.1 (there was no 7.4.3.1), and Annex C
  became Annex B (there was no Annex B). The Section 9.2 retrieval steps ran 1–5 then 8, 9.

### Annotated as work in progress

- **Section 6.3 in its entirety** — the hard-coded `FileName`, the match-on-name-then-open-by-
  identifier discovery sequence, and the File Descriptor PDR and sensor PDR field constraints that
  follow from them. An alternative has been raised in which an OAC publishes a metadata file
  enumerating the files it exposes together with their identifiers and roles. Annex B carries a note
  scoping it to the same annotation.
- **Section 8.5** — whether an `is_conn0: false` profile may be applied to CONN0, which would leave
  CONN0's ninth assignable column undefined; and whether a CID may supplement or partially override a
  referenced profile at all. Section 8.2 forbids both today. The normative rule is unchanged: a
  profile applied to an inconsistent connector position is rejected.

### Considered and declined

Three review items were declined by the workstream and should not be re-proposed:

- Renaming OPL-EMG to drop "Operational". The Base Specification defines it as an Operational Power
  Level and the OAC is operational at it; the change would propagate back into the Base Specification.
- Collapsing `opl_set_min_w` and `opl_set_max_w` as redundant with OPL-EMG and OPL-MAX. They are
  optional, and they let a vendor enforce a configurable floor above OPL-EMG so that a platform
  cannot throttle the OAC into uselessness.
- Dropping the Section 7.6 section-order and CONN0-first ordering rules. They are retained
  deliberately, as a defense against implementations that index into the arrays positionally.

### Associated artifacts

- `profiles/README.md` — the protocol abbreviation table reference updated from Table 7.4.1.2-1 to
  Table 8.3-1. The "BMC Support Requirement" clause is retitled "Controller Support Requirement"
  and rewritten: it required built-in knowledge of *all* OCP-ratified profiles, where Section 8.3
  now requires knowledge only of those the baseboard supports, plus robust handling of an
  unrecognized reference.
- README terminology — the sweep that renamed "adapter" to "OAC" and "baseboard management
  controller" to "upstream management controller" was extended across the CID README set
  (`examples/`, `profiles/`, `templates/`, `tools/`, and the three `tools/interactive/` tool
  READMEs). Literal UI labels that the interactive HTML renders — the **Adapter CID JSON** and
  **Insert Adapter** buttons — are quoted verbatim and deliberately unchanged, because the HTML
  itself is out of scope for this revision and a README that renamed its own buttons would
  misdescribe the tool.
- `tools/interactive/oac-cid-compliance-logic/README.md` — annotated to record that the diagram
  was authored against the original Section 8.3 numbering and has not been regenerated.
- `tools/interactive/oac-cid-editor/README.md` — the minified-output description no longer directs
  implementers to compress with MessagePack or Gzip per DSP0220; compression was removed from the
  CID at v0.9.
- `specification/README.md` — section coverage map, key normative points, and open items rebuilt.
- `../scd/README.md` and `../scd/specification/OAC-SCD-Specification-v0.9.md` — DSP0257 corrected
  from Version 1.0 to Version 2.0, and the SCD README's DSP0242 row brought in line with the
  undated-reference convention the SCD specification already follows.

---

## [0.9] — 2026-10-06 — Initial publication

### Added

- **Protocol group `name` field** — Optional string field on each `high_speed_lanes` protocol group. Allows upstream management controllers, diagnostic tools, and CID authoring software to reference specific protocol groups by a stable, human-readable label (e.g. `"pcie_primary"`, `"eth_fabric"`). Convention: lowercase letters with underscores for word separation.
- **`ssc_supported` field on clocks** — Required boolean on each clock entry indicating whether the clock supports Spread Spectrum Clocking. Applies to both `INPUT` and `OUTPUT` clocks.
- **`connector_profile` mutual exclusivity enforcement** — Normative language clarified: when `connector_profile` is declared, `high_speed_lanes`, `clocking`, and `discrete_signals` shall not be present in the same connector object.
- **`minimum_lanes` field** — Optional vendor-imposed operational floor on protocol groups. The upstream management controller should block slot energization if fewer lanes than this value are electrically routed from the baseboard to the connector.
- **Clocking maximum** — A connector shall not declare more than 16 clock signals. Implementations that encounter a `clocking` array with more than 16 elements shall treat the connector as malformed.
- **`is_conn0` field on Connector Profiles** — Boolean field distinguishing CONN0 profiles (9 assignable columns) from CONN1–6 profiles (8 assignable columns).
- **Connector Profile `profile_version` field** — Semantic version of the specific profile definition, distinct from `schema_version`.
- **Profile naming convention** — OCP-ratified profiles use the pattern `OAC-PROF-<CONN0|CONN>-<proto>-x<lanes>-<dir>-v<n>[-minified]`.
- **`-minified` file suffix** — Minified JSON profile variants (functionally equivalent to expanded form, whitespace removed for firmware storage).
- **Protocol group numbering** — Protocol groups are now numbered starting at index 0 throughout all tooling and documentation.

### Changed

- **`link_subdivision` removed from CID** — Lane bifurcation mode selection has been moved to the Slot Configuration Data (SCD) mechanism. The `link_subdivision` field is no longer part of the CID schema. Adapters that previously declared `link_subdivision` shall omit it; the upstream management controller shall use SCD to communicate the selected bifurcation mode to the adapter.
- **`ssc_capable` and `ssc_default` removed** — Replaced by the simpler `ssc_supported` boolean. SSC capability and default state are no longer part of the clock schema; `ssc_supported` indicates only whether SSC is supported on the clock.
- **`link_role` removed** — The `link_role` field (ENDPOINT/ROOT/SWITCH) has been removed from the protocol group schema. Link role is an architectural property of the system topology and is not required for BMC compliance evaluation.
- **`minimum_lanes` is Optional** (was Required) — Vendors should declare `minimum_lanes` only when a specific minimum bandwidth is required for correct adapter operation. When absent, the adapter accepts any lane count the host negotiates.
- **`sris_capable` removed** — SRIS (Separate Reference Clock with Independent Spread Spectrum) is a PCIe link-training concern handled autonomously by the PCIe hardware and is not required in the CID.
- **Protocol group `link_direction`** — Restored as a direct field on the protocol group (previously considered under `link_role`). Values: `"INBOUND"` or `"OUTBOUND"`.

### Tooling (CID Editor)

- Added Connector Profile authoring mode
- Added Visual Pin Map with per-pin assignment picker
- Added real-time validation with error/warning panel
- Added syntax-highlighted Manual JSON editing mode
- Added live two-way sync between Guided and Manual modes
- Added Export JSON dropdown (Formatted / Minified)
- Added Import JSON with auto-detection of CID vs. Connector Profile
- Added `✦ Suggest ID` button for Connector Profile identifiers
- Added help modal with Getting Started, Field Reference, Keyboard Shortcuts, and About tabs
- Added `?` hover tooltip icons on key fields
- Added keyboard shortcuts (Alt+G, Alt+M, Alt+I, Alt+E, ?, Esc)
- Pin A1 blocked in Visual Pin Map (reserved for OAC_PRSNT#/M-PESTI)
- Protocol group numbering changed to 0-based

---

## [0.7] — Previous

Initial DMTF-style specification. JSON encoding replacing YAML. FRU File alignment per DSP0220. Operational Power Levels (OPL-MAX, OPL-EFF, OPL-RED, OPL-EMG, OPL-SET). Connector naming updated to CONN0–CONN6. `connector_profile` field for standard pinout references. Updated power connector types (100A/125A). Discrete signals updated with `driver_type`, `default_state`, `pulldown` fields.

---

## [0.3-draft]

Initial draft. YAML encoding. Basic power, connector, and lane schema.
