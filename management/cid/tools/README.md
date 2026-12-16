# tools

This folder contains the tooling for authoring, validating, and visualizing OAC Connector Interface Definition (CID) documents.

## Structure

```
tools/
└── interactive/        ← Self-contained browser-based tools (open HTML directly)
    ├── oac-cid-editor/            ← Guided JSON CID authoring and editing tool
    └── oac-cid-compliance-logic/  ← Static reference diagram of the controller compliance check sequence
```

## Choosing the Right Tool

| Goal | Tool |
|------|------|
| Author a new CID document from scratch | [OAC CID Editor](interactive/oac-cid-editor/) |
| Import and inspect an existing CID file | [OAC CID Editor](interactive/oac-cid-editor/) |
| Understand the upstream management controller's CID compliance check sequence | [OAC CID Compliance Logic](interactive/oac-cid-compliance-logic/) |
| Watch a CID evaluated against a live slot, in sequence with the metadata file and the SCD | [OAC Insertion, Discovery and Initialization Emulator](../../tools/interactive/oac-insertion-discovery-initialization-emulator/) — **not in this folder** |

Both tools here are self-contained single-file HTML pages with no server or build step required. Open them directly in any modern browser. Both are aligned to the CID v0.9 schema, including the optional `power.excursion` profile.

## The emulator is no longer here

The Insertion Emulator lived in `interactive/` until 2026-12-15 and now lives in
[`../../tools/interactive/oac-insertion-discovery-initialization-emulator/`](../../tools/interactive/oac-insertion-discovery-initialization-emulator/).
It reads an [OAC Metadata file](../../metadata/), a CID, and an [SCD Definition](../../scd/),
composes an Assignment, and walks the [PDR repository](../../pdr/) while it does so. One of those
four documents is the CID, which is why it sits above the artifact folders rather than inside this
one. Links to the old path are stale.

Both tools that remain here operate on a CID document that is already in hand. Locating it is the job of the OAC Metadata file, which the upstream management controller reads first; the Compliance Logic diagram shows that step in its sequence, but neither tool performs it. See [`../../metadata/`](../../metadata/).

See [interactive/README.md](interactive/README.md) for full tool descriptions.
