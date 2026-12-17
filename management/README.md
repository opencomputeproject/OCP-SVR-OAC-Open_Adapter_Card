# Management

**OAC Base Specification Revision:** 0.9 (Draft)
**Related Base Specification sections:** 10.2.3 Connector Interface Definitions (CID) · 10.2.4 Slot Configuration Data (SCD) · 10.2.5 Management Data Model

The companion specifications that define what an OAC and its upstream management controller say to
each other before the slot is energized. Each is a normative specification in its own right, with its
own schema, templates, examples, and tooling.

---

## Contents

| Directory | Specification | Artifacts |
|-----------|---------------|-----------|
| [metadata/](metadata/) | OAC Metadata Specification, v0.9 | `OAC_METADATA.json` |
| [cid/](cid/) | OAC Connector Interface Definition (CID), v0.9 | `OAC_CID.json` |
| [scd/](scd/) | OAC Slot Configuration Data (SCD), v0.9 | `OAC_SCDD.json`, `OAC_SCDA.json` |
| [pdr/](pdr/) | OAC PDR Reference, v0.9 (informative) | The Platform Descriptor Records describing all four files |

Each of the first three directories also carries the JSON Schemas for its documents — five in all,
JSON Schema Draft 2020-12, one per document type. Every document in this tree declares the schema
that checks it in a root `$schema` member, pinned to a release tag rather than to `main` so that a
document keeps validating against the schema it was authored against. Nothing fetches the URI at
runtime; a controller reading a document from an OAC ignores the member entirely.

The first three are listed in the order a controller reads them. The metadata file is read first and is a
different kind of document from the other three: it declares nothing about the card, it only says
which files the card publishes and under which `FileIdentifier` each one is opened. Everything the
controller decides, it decides from the CID and the SCD.

`pdr/` is not a fourth specification. It is an informative reference collecting, in one place, every
Platform Descriptor Record the three specifications require an OAC to publish — the File Descriptor
PDRs, the sensor PDRs, and the Entity Association PDRs that relate them. The three specifications'
PLDM field value annexes point there rather than repeating the records.

A fifth directory, [`tools/`](tools/), holds no specification and no artifact at all. It is where
tooling goes when it spans the artifacts rather than serving one of them — currently the
[Insertion Emulator](tools/interactive/oac-insertion-discovery-initialization-emulator/), which reads the metadata file, the
CID and the Definition, composes an Assignment, and walks the PDR repository while it does so.
Tooling that reads a single artifact stays with that artifact in `cid/tools/`, `scd/tools/` or
`metadata/tools/`.

---

## Why the CID and the SCD Are Separate

The metadata file is a catalogue and decides nothing. The CID and the SCD are where the decisions
are made, and the reason they are two documents rather than one is worth setting out, because the
boundary between them governs where any new field belongs.

An OAC slot carries up to 5 kW and is not hot-pluggable. A baseboard therefore cannot discover a
card by energizing it and observing the result — it has to find out what the card is, and decide
whether it can host it, while the card is still running on +12V_AUX alone.

That produces two separate conversations, and they are separate because they have different failure
modes.

**The CID answers one question: is this OAC electrically and mechanically compatible with this
slot?** It is a declaration, read-only, flowing one way. The OAC states its connector population, pin
maps, protocol groups, clocking requirements, and power envelopes. The controller compares that
against what the slot can supply. If the answer is no, nothing further happens and the busbar is
never energized. A yes is a precondition of energizing the slot and not by itself a licence to do so;
the second condition is the SCD's, below.

**The SCD answers everything after that.** It is an exchange. The OAC publishes a **Definition**
listing every field it will accept — with type, bounds, a response class, and a mandatory default —
and the upstream management controller writes back an **Assignment**. The Assignment is sparse: it
carries the fields the controller has an opinion about and leaves the rest to their declared
defaults, except that a field the Definition classed `required` has to be supplied before the slot
will be energized. This replaces hardware strapping: typed, named, self-describing fields instead of
a fixed handful of pulled-up pins.

The division is a single question:

> **Does the platform need this to decide whether to power the OAC at all?**
> **Yes → CID. No → SCD.**

Power envelopes stay in the CID, because the platform weighs them before `OAC_PWR_EN`. The link
subdivision *menu* lives in the SCD Definition, because the platform does not need it to make the
power decision.

A consequence worth stating plainly: **the SCD can only narrow what the CID declared.** The platform
states the budget it is willing to supply, bounded by the OPL range the CID already published. A
configuration document never raises a hardware limit.

---

## The Four Documents

All four are required for OAC compliance. An OAC publishes the metadata file, the CID, and the SCD
Definition; the upstream management controller writes the SCD Assignment. There is no conformant
configuration in which any of the four is absent, and no branch of the sequence below that skips
one — an OAC that publishes three of them cannot be brought up, and a controller that writes no
Assignment does not reach `OAC_PWR_EN`. An OAC with little to configure satisfies the requirement
with a small Definition answered by an Assignment that supplies the values the Definition asks for;
what compliance obliges is the exchange, not the complexity of what is exchanged.

| | Metadata | CID | SCD Definition (SCDD) | SCD Assignment (SCDA) |
|---|---|---|---|---|
| Root key | `oac_metadata` | `oac_cid` | `oac_scdd` | `oac_scda` |
| `FileName` | `OAC_METADATA.json` | `OAC_CID.json` | `OAC_SCDD.json` | `OAC_SCDA.json` |
| Direction | OAC → controller | OAC → controller | OAC → controller | controller → OAC |
| Transport | PLDM for File Transfer (DSP0242) | PLDM for FRU Data (DSP0257) | PLDM for File Transfer (DSP0242) | PLDM for File Transfer (DSP0242) |
| File kind | Fixed Length File | Fixed Length File | Fixed Length File | Regular File |
| Writable by controller | No | No | No | Yes — this is the only one |
| Size limit | — | — | 64 KB transferred | 64 KB transferred |
| Density | Complete | Complete | Complete | **Sparse** |
| Retention | Persistent | Persistent | Persistent | Volatile, bounded by +12V Aux |
| Required | Always | Always | Always | Always |

All four are minified UTF-8 JSON per ECMA-404, carried over MCTP on the OAC Management USB 2.0
interface on CONN0.

### How a file is found

The `FileName` row above is not the discovery mechanism, and this is the one thing in the table most
likely to be misread. A controller does not locate the CID by matching the string `OAC_CID.json`
against the OAC's File Descriptor PDRs. It retrieves the metadata file, resolves the `cid` role to a
`FileIdentifier`, and opens that identifier.

**`FileName` names a file; `FileIdentifier` opens it.** The names above remain fixed and remain
assigned to no other file, because a fixed name keeps each document identifiable in a PDR repository
dump, in a firmware image, and to diagnostic tooling — and because the metadata file advertises the
name alongside the identifier, so the two can be checked against each other. The name is descriptive
now, not functional.

The hard-coded string does not disappear; it reduces from three to one. A controller still has to
know `OAC_METADATA.json` by name in order to find the metadata file, and nothing can remove that —
discovery has to start somewhere. What changes is that the CID, the Definition, and the Assignment
are now found through a document the OAC publishes, which is what reduces adding a fourth management
file to defining a role in a later revision of the metadata specification rather than reserving
another name in a published document and recompiling every controller.

Falling back to name matching when metadata retrieval fails is prohibited in all three
specifications, not merely discouraged. It is the obvious compatibility shim and it is exactly wrong:
it would energize a slot on data obtained by a path the OAC never advertised.

---

## Sequence

Everything here happens in Operational State **O3 (Management Initialized)** — after +12V_AUX is
good and the MCTP session is up, but **before `OAC_PWR_EN` is asserted**.

```
  0.  Upstream management controller reads OAC_METADATA.json  (PLDM for File Transfer)
          └─ resolves the cid, scdd, and scda roles to FileIdentifiers
          └─ retrieval or validation failure?  stop here. No fallback.
  1.  Upstream management controller reads the CID            (PLDM for FRU Data)
          opened by the FileIdentifier the cid role advertises
  2.  Upstream management controller evaluates compatibility and power feasibility
          └─ incompatible?  stop here. The busbar is never energized.
  3.  Upstream management controller reads the Definition     (PLDM for File Transfer)
          opened by the FileIdentifier the scdd role advertises
  4.  Upstream management controller composes an Assignment from the Definition
  5.  Upstream management controller writes the Assignment    (PLDM for File Transfer)
          DfOpen (write, exclusive) → DfWrite → DfClose
          └─ OAC validates: accepted whole, or rejected whole. Never partially.
          └─ replaceable while still in O3
  6.  Upstream management controller reads the SCDA Acceptance State Sensor
          └─ Valid Configuration?        proceed to step 7
          └─ Missing Configuration?      a required field in effect is unassigned.
                                         Do not proceed.
                                         Supply it and return to step 4, while still in O3.
          └─ Invalid Configuration?      stop here. The busbar is never energized.
          └─ Not Configured?             the default state. Nothing has been accepted or
                                         rejected yet. Do not proceed. Either no Assignment
                                         has been written, or one is still being validated.
  7.  OAC_PWR_EN asserted                     O3 → O4, configuration latches
```

Five consequences of that ordering are load-bearing.

The metadata file is read **before** anything else, and it is the only file found by name. An
upstream management controller that cannot retrieve or validate it stops at step 0 and does not
proceed by guessing.

The CID is read **before** the Definition — an upstream management controller that cannot supply
`opl_emg_w` stops at step 2 and never reads the Definition at all.

**Acceptance is not the gate; the sensor reading is.** An OAC accepts a sparse Assignment, so
acceptance alone does not establish that the configuration is the one the platform intended. Step 6
is a read, not an inference: the upstream management controller shall not assert `OAC_PWR_EN` on a
signal edge, a boot counter, or the mere absence of a rejection. Only **Valid Configuration**
advances the sequence. **Missing Configuration** means no valid configuration is in force: the
Assignment defaulted a field in effect that the Definition marked `required`, so the slot is not
energized. The
controller supplies the field and writes again, which Section 11.5.7 of the SCD specification
permits for as long as the OAC remains in O3.

The accepted configuration **shall not be stored in non-volatile memory**; a persisted Assignment
would carry the previous chassis's slot identifier and power level into a new platform while
reporting a valid configuration, so the new controller would leave it alone.

**A retry is bounded.** Two of the four readings send the upstream management controller round again.
*Not Configured* sends it back to read the sensor once more and, if the reading has not moved, to
compose another Assignment; *Missing Configuration*, wherever there is a field left to supply, sends
it back to supply the field and write again. Each is the right action and each is also a loop — an
OAC that keeps reporting the same state returns the controller to the same step forever. The
controller is required to implement a limit on attempts, a timeout on the sequence, or both, covering
the sensor re-reads as well as the rewrites, and on exhausting it to terminate without asserting
`OAC_PWR_EN`. The limit itself is a platform decision; the obligation to have one is not. The two
readings that stop outright — *Invalid Configuration*, and *Missing Configuration* where the
Definition itself was non-conformant and there is no field to supply — are not retries, and the
controller does not turn them into one.

Every branch in the sequence is a stop or a bounded retry; none of them is a shortcut. Every conformant
metadata file declares all three roles, so there is no path in which the upstream management
controller skips the configuration exchange and energizes on the CID alone. This also disposes of an
inference the controller previously had to make: an OAC that published no SCD records used to look
exactly like an OAC that had failed to publish them, and now neither card gets past step 0 — a
metadata file missing a role is malformed, not descriptive. An OAC with little to configure
publishes a small Definition, and the Assignment that answers it is correspondingly short.

---

## PLDM Data Model

Every OAC-published file is described by a **File Descriptor PDR per DSP0251**. This is worth
stating explicitly because it is a common misreading: DSP0257 governs FRU *content*, while the PDR
that describes the file is a separate record with its own home. That home moved — PDR definitions
were carried in DSP0248 through version 1.3.1 and DMTF relocated them into DSP0251 at DSP0248
version 1.4.0. Across this repository, DSP0251 is cited for PDR record formats and fields, and
DSP0248 for PLDM monitoring and control behavior such as effecters and sensor readings.

**`FileClassification` describes content; the file characteristic governs access.** Each of the four
files is classified by what it holds. The CID is an inventory of what the card has on its
connectors, so it alone is `FRUDataFile`. The metadata file describes *other files*, which is what
`MetaDataFile` is for. The Definition is a configuration template and the Assignment is a
configuration document; neither is FRU data, and both are `OtherFile`. This says nothing about how
any of them is read or written — PLDM for File Transfer serves every classification here, and the
sensor obligations DSP0242 imposes follow the *file characteristic*, Fixed Length File or Regular
File, not the classification. The Definition remains a Fixed Length File and remains read-only.

| | Metadata | CID | Definition | Assignment |
|---|---|---|---|---|
| `EntityType` | Device File | Device File | Device File | Device File |
| `FileClassification` | `MetaDataFile` | `FRUDataFile` | `OtherFile` | `OtherFile` |
| `FileName` | `OAC_METADATA.json` | `OAC_CID.json` | `OAC_SCDD.json` | `OAC_SCDA.json` |
| `FcWritesPermitted` | 0 | 0 | 0 | 1 |
| `SuperiorDirectoryFileIdentifier` | `0xFFFF` | `0xFFFF`* | `0xFFFF` | `0xFFFF` |

\* OAC-METADATA-SPEC Section 6.3 and OAC-SCD-SPEC Section 6.3 each require `0xFFFF` on their own
files, absent a directory. OAC-CID-SPEC does not state it for the CID; the value is given here for
consistency, and the gap is carried as an open item in [`pdr/`](pdr/), reference Section 12.

The `FileName` row replaces an `OemFileClassificationName` row that appeared here in earlier
revisions, carrying `oac_scdd` and `oac_scda`. That mechanism was superseded by `FileName` in the
2026-10-06 revision of the SCD specification, and this table had not been updated; see
[`scd/CHANGELOG.md`](scd/CHANGELOG.md). The values above are the current ones.

All File Descriptor PDRs and sensor PDRs for one OAC share a single `ContainerID`;
`EntityInstanceNumber` is what distinguishes the files. A sensor is associated with a file by
carrying that file's `EntityType`, `EntityInstanceNumber`, and `ContainerID`.

Required sensors:

| Sensor | State Set | Applies to |
|--------|-----------|-----------|
| Device File State Sensor | DSP0249 State Set 68 (Device File) | Metadata, CID, Definition, Assignment |
| File Size Monitoring Sensor | Numeric or Compact, BaseUnit Bytes | CID, Definition, Assignment |
| SCDA Acceptance State Sensor | DSP0249 State Set 15 (Configuration) | Assignment |

A size sensor on the metadata file is recommended rather than required — DSP0242 makes it a *should*
for a Fixed Length File, and the Metadata Specification does not tighten it the way the CID and SCD
specifications do for their own files. Every record above is given field by field in
[`pdr/`](pdr/).

The **SCDA Acceptance State Sensor** is how an Assignment's outcome is reported — 1 Valid
Configuration, 2 Invalid Configuration, 3 Not Configured, 4 Missing Configuration. It is the reason
there is no digest or acknowledgement document in the SCD exchange, and it is what step 6 of the
sequence above reads. Earlier revisions of the SCD specification called it the Configuration State
Sensor; the state set, the four states, and their values are unchanged.

Only state 1 advances the sequence. State 2 is terminal — the Assignment was rejected, and the
controller stops rather than retrying. State 3 is the sensor's **default**: an OAC reports it from
management controller reset onward and goes on reporting it until an Assignment has been accepted or
rejected, so a controller reading it learns either that nothing has been written yet or that what it
wrote is still being validated. One reset is exempt — an OAC that restores a retained configuration
on reset reports the state of what it restored, not state 3. State 3 is recoverable, and so is state
4 wherever there is a field left to supply: the controller composes a new Assignment and writes it
again, within the retry bound it is required to enforce. State 4 is the
one most likely to be mishandled, because it is the only one that follows an Assignment the OAC did
not reject. It is still not a valid configuration: the OAC would run, but it would run with a field
*in effect* left unassigned — either a default standing in for a field the Definition marked
`required`, or a sentinel value meaning *not assigned* — so the slot is not energized until the
upstream management controller supplies the value. A field is in effect when it carries no
`applies_when` or when its predicate is satisfied; one that is not in effect is not part of the
configuration and is counted toward neither state. Where state 4 is caused not by an omission but by
a Definition that flagged a sentinel default on a field it classified `optional`, which the SCD
specification forbids, there is no field for the controller to supply and it treats the OAC as
non-conformant instead of retrying.

---

## Interoperability Rules

These are the properties that let a generic controller and an unfamiliar OAC still reach a working
configuration. Each exists because removing it breaks that case.

- **Every SCD field descriptor carries a mandatory default.** This is what makes a sparse Assignment
  safe. Without it, an omitted field would have undefined behavior.
- **The Assignment is sparse, and omitting an `optional` field is a decision.** Omitting it means
  "use the default," which is a complete and valid outcome, not an oversight.
- **`response` classifies the value, not the document — but a defaulted `required` field stops the
  sequence.** The two halves of that sentence bind different parties. The *OAC* still does not
  refuse an Assignment that omits a `required` field: validation does not fail, nothing is rejected,
  the declared default is applied, and — where the field is in effect — the outcome is reported as
  Missing Configuration, which is not a valid configuration. The *upstream
  management controller* may not energize the slot on that reading. Acceptance and energization were
  previously the same decision; they are now two, and `required` is the gate on the second.
- **Marking a field `required` has a cost, and vendors should weigh it.** A `required` field under
  `pen.<IANA PEN>.` cannot be supplied by a controller that has never heard of the vendor, so it
  will hold the slot at step 6 on every generic platform. Classify a vendor field `required` only
  where a controller can reasonably be expected to know what to put in it; otherwise use `optional`
  and let the declared default stand. This is the one place where the interoperability properties
  above are not self-enforcing — the schema cannot tell a well-chosen `required` from a careless
  one.
- **Vendor fields are namespaced, not registered.** `ocp.` is the OCP registry; a vendor uses
  `pen.<IANA PEN>.<field_name>` and needs no OCP registration to do so.
- **Protocol group names are unique within a connector, not across the document.** The binding key
  is the pair `(cid_connector, cid_group_name)`. Two connectors may each declare a group named
  `pcie_primary`, and a conformant validator must accept that. The expected implementation error
  here is over-enforcement.
- **Contradictory power values are rejected, not reconciled.** `ocp.initial_power_max_w` shall
  not exceed `ocp.max_power_w`, and `ocp.initial_power_min_w` shall not exceed
  `ocp.initial_power_max_w`. Either violation is a cross-field failure under SCD Section 11.3.1
  and the OAC rejects the whole document. A controller that has
  composed a set point above the budget it declared in the same document has made an error, and
  absorbing it silently would leave that controller believing something false.
- **Controllers carry built-in knowledge of ratified connector profiles.** A CID may reference a
  profile by identifier instead of repeating a pin map; there is no runtime fetch.
- **Unrecognized keys are ignored at every level of nesting, not just the top.** A controller that
  meets an unfamiliar member inside `"power"` or inside a connector object proceeds as though it were
  absent, and does not treat the containing object as malformed. Without this, the first additive
  extension — `power.excursion` is the one that arrived — would break every controller that predated
  it.
- **The metadata role set is closed, and the controller is nonetheless tolerant.** An OAC publishes
  exactly `cid`, `scdd`, and `scda` — all three mandatory, no fourth key, and no vendor namespace. A
  *controller* still ignores a role it does not recognize rather than rejecting the document. The
  two rules bind different parties at different times: the second is what lets a later revision
  define a fourth role without stranding every controller already in the field.
- **A matching major version is enough.** The metadata file accepts any `oac_metadata_spec_revision` whose major
  component the controller implements. This is looser than the SCD's exact-version match,
  deliberately: the metadata file is the one document a controller must be able to read before it
  knows anything else about the card, so it is the one place where refusing to proceed on a minor
  version difference would cost more than it protects.
- **All three OAC-authored documents declare `oac_base_spec_revision`, and the CID governs.** The
  metadata file, the CID, and the SCD Definition each name the OAC Base Specification revision the
  card was designed against, so a controller learns it from the first file it opens rather than the
  second. The field is deliberately redundant and the redundancy is arbitrated: where the metadata
  file and the CID disagree, the CID wins, because it is the document the energization decision is
  made on. Note that the metadata file's `oac_metadata_spec_revision` is a different thing — a property of
  the document, not of the card — and the two need not match.
- **An OAC's own files stay outside the management model.** The metadata file offered a
  `pen.<IANA PEN>.<name>` vendor role namespace when it was first published; the workstream withdrew
  it, and a document using it is now rejected by the schema. Vendor namespacing survives where it
  earns its keep — inside the SCD, for field and metadata keys — but the metadata file's `files`
  object catalogues the OCP-defined management files and nothing else.

---

## Where to Start

| If you are… | Start at |
|---|---|
| An OAC vendor | [cid/README.md](cid/README.md), then [scd/templates/README.md](scd/templates/README.md), then [metadata/templates/](metadata/templates/) |
| A BMC or baseboard implementer | [metadata/specification/](metadata/specification/) first — it is what you read first at runtime — then [cid/specification/](cid/specification/) and [scd/specification/](scd/specification/) |
| Looking for worked examples | [scd/examples/](scd/examples/) — matched CID + Definition + Assignment triples |
| Authoring a CID interactively | [cid/tools/interactive/](cid/tools/interactive/) |
| Watching the sequence above run instead of reading it | [tools/interactive/oac-insertion-discovery-initialization-emulator/](tools/interactive/oac-insertion-discovery-initialization-emulator/) |
| Validating what you wrote | [scd/tools/](scd/tools/) — `validate-scd.py` · [metadata/tools/](metadata/tools/) — `validate-metadata.py` |
| Wiring an editor or CI up to the documents | The five JSON Schemas at [cid/](cid/), [scd/](scd/) and [metadata/](metadata/) — Draft 2020-12, one per document type |

The SCD examples are the fastest way in. They are the only place the CID, Definition, and Assignment
appear side by side, and a Definition only makes sense against its CID. Read the metadata example
separately; the metadata file is small and self-contained, and pairing it with the others adds
nothing to either.

---

## A Note on Structure

The subdirectories are organized differently, deliberately:

- **CID keeps versioned subfolders** — `templates/v0.9/`, `examples/v0.9/`.
- **SCD is single-revision and flat.** Superseded revisions are retrievable from git history, and
  `scd/CHANGELOG.md` names the commit.
- **Metadata is single-revision and flat**, following the SCD, with the schema at the top of
  `metadata/` rather than in a `schema/` subdirectory — the directory holds one schema and a
  subdirectory for it would be a folder with a single file in it.

Do not harmonize these without raising it with the workstream. Each reflects a decision about how
that specification expects to be consumed.

One further rule governs tooling, and it is about scope rather than versioning: **a tool lives with
the artifact whose rules it enforces, and `tools/` is for the ones that enforce no single
artifact's.** `validate-scd.py` takes a `--cid` argument and still belongs in `scd/tools/`, because
every check it performs is an SCD check and the CID is an input it measures against. The Insertion
Emulator belongs in `tools/` because no one artifact's rules are the ones it is demonstrating. The
test is whose rules, not how many files.

---

## License

Everything in this repository is licensed under the Apache License, Version 2.0. See
[LICENSE](../LICENSE) at the repository root for the full text.
