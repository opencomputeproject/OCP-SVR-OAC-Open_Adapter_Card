# tools

This folder contains the tooling for authoring, validating, and visualizing OAC Connector Interface Definition (CID) documents.

## Structure

```
tools/
├── validate-cid.py       ← Command-line validator for CID and connector profile documents
├── test-validate-cid.py  ← Self-test for the validator
└── interactive/          ← Self-contained browser-based tools (open HTML directly)
    ├── oac-cid-editor/            ← Guided JSON CID authoring and editing tool
    └── oac-cid-compliance-logic/  ← Static reference diagram of the controller compliance check sequence
```

## Choosing the Right Tool

| Goal | Tool |
|------|------|
| Check a CID or connector profile for conformance, in a terminal or a build | [`validate-cid.py`](validate-cid.py) |
| Author a new CID document from scratch | [OAC CID Editor](interactive/oac-cid-editor/) |
| Import and inspect an existing CID file | [OAC CID Editor](interactive/oac-cid-editor/) |
| Understand the upstream management controller's CID compliance check sequence | [OAC CID Compliance Logic](interactive/oac-cid-compliance-logic/) |
| Watch a CID evaluated against a live slot, in sequence with the metadata file and the SCD | [OAC Insertion, Discovery and Initialization Emulator](../../tools/interactive/oac-insertion-discovery-initialization-emulator/) — **not in this folder** |

Both browser tools are self-contained single-file HTML pages with no server or build step required. Open them directly in any modern browser. Both are aligned to the CID v0.9 schema, including the optional `power.excursion` profile.

## validate-cid.py

```
python3 tools/validate-cid.py <document> [<document> ...] [--profiles profiles/]
```

The document kind is detected from the root member, so CIDs and connector profiles may be mixed in
one invocation. Validating the whole published tree looks like this:

```
python3 tools/validate-cid.py examples/v0.9/*.json templates/v0.9/*.json profiles/*.json \
                              --profiles profiles
```

Two layers run in sequence. The first is Draft 2020-12 validation against
[`../OAC-CID-v0.9.schema.json`](../OAC-CID-v0.9.schema.json) or
[`../OAC-ConnectorProfile-v0.9.schema.json`](../OAC-ConnectorProfile-v0.9.schema.json), loaded from
disk; `--no-schema` skips it and `--schema` points it elsewhere. Nothing is fetched, and a `$schema`
URI inside a document is compared as a string and never dereferenced, so the tool behaves the same
on a build machine and on a bench. The second layer applies the rules JSON Schema cannot express:
key order, array ordering, uniqueness, cross-field comparisons, the Section 7.3.2 excursion
envelope, and the resolution of `connector_profile` references against the directory given to
`--profiles`. Without that directory, references are not checked at all rather than guessed at.

Findings carry three severities. An **ERROR** is a `shall` the document breaks and rejects it. A
**WARNING** is either a `should`, or a `shall` the specification states ambiguously enough that the
tool declines to fail a document on its own reading; each one names the section and says which of
the two it is. A **NOTE** is reported, not judged — Section 9.3 Table 9.3-1 check 6 requires exactly
that treatment for implied peak current, and a few advisory limits get it too. `--strict` promotes
warnings to failure, `--quiet` suppresses notes. Exit status is 0 when every document is accepted,
1 when any is rejected, 2 on a usage or I/O error, and 3 when the `jsonschema` package is missing.

The schema layer is **on** by default here and **off** by default in
[`validate-scd.py`](../../scd/tools/validate-scd.py), which is deliberate rather than an oversight.
That tool predates its schemas and is run on machines where `jsonschema` may not be installed, so
turning the layer on by default would break invocations that work today; this one was written after
both schemas existed and has no such history to preserve. Pass `--no-schema` to get the semantic
half alone, which is the mode a machine without the package can run.

Findings are named, not numbered. [`validate-scd.py`](../../scd/tools/validate-scd.py) prints `0xNN`
codes because the SCD specification defined a rejection code table until the workstream withdrew it
at revision 7, and its self-test asserts on them. The CID specification never defined such a table,
so numbering findings here would imply a vocabulary a conformant OAC is expected to report.

### What it cannot check

Six of the specification's checks compare the CID against the slot the OAC was inserted into —
available lane count, the baseboard's power budget, keying, and the rest. A file cannot answer
those. For a CID evaluated against a configured baseboard, use the
[Insertion Emulator](../../tools/interactive/oac-insertion-discovery-initialization-emulator/).

### Self-test

```
python3 tools/test-validate-cid.py
```

Asserts that every published CID, template and profile is accepted with no ERROR and no WARNING,
that all eight profile copies embedded in the emulator baseboards are read as fragments and accepted,
that each check fires on a document mutated in memory to break it, and that the checks the
specification does *not* support stay silent — most importantly that a protocol group omitting
`minimum_lanes` draws no finding of any kind, which Table 7.4.3-1 makes conformant and complete.
The Section 7.3.2 envelope is tested directly at both breakpoints, because it is piecewise and the
likeliest implementation error is permissive below 100 µs.

## The emulator is no longer here

The Insertion Emulator lived in `interactive/` until 2026-12-15 and now lives in
[`../../tools/interactive/oac-insertion-discovery-initialization-emulator/`](../../tools/interactive/oac-insertion-discovery-initialization-emulator/).
It reads an [OAC Metadata file](../../metadata/), a CID, and an [SCD Definition](../../scd/),
composes an Assignment, and walks the [PDR repository](../../pdr/) while it does so. One of those
four documents is the CID, which is why it sits above the artifact folders rather than inside this
one. Links to the old path are stale.

Every tool that remains here operates on a CID document that is already in hand. Locating it is the job of the OAC Metadata file, which the upstream management controller reads first; the Compliance Logic diagram shows that step in its sequence, but none of these tools performs it. See [`../../metadata/`](../../metadata/).

See [interactive/README.md](interactive/README.md) for full tool descriptions.
