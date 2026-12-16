# OAC CID Interactive Tools

Interactive HTML tools for authoring, validating, and visualizing OAC Connector Interface Definitions (CIDs). Both tools are self-contained single-file HTML pages — open directly in any modern browser, no server or installation required.

Both read JSON per the CID v0.9 schema and reflect OCP OAC Base Specification v0.9.

A CID does not arrive from nowhere. Locating it is the job of the **OAC Metadata file** — the first
file the upstream management controller reads and the only one it finds by name. Both tools here
take the CID as already in hand; the Compliance Logic diagram shows the discovery step but does not
perform it. See [`../../../metadata/`](../../../metadata/) for what happens before the CID is
opened.

The tool that *does* perform discovery is the
[OAC Insertion, Discovery and Initialization Emulator](../../../tools/interactive/oac-insertion-discovery-initialization-emulator/),
which is no longer in this folder. It resolves the `cid` role out of a loaded metadata document,
walks the fifteen-record PDR repository of the [OAC PDR Reference](../../../pdr/), evaluates the
CID against a configured slot, and then runs the whole SCD configuration exchange. Because four
documents cross its loaders and only one is the CID, it moved to
[`../../../tools/interactive/`](../../../tools/interactive/) on 2026-12-15 — one level above the
artifact folders, reaching each of them symmetrically. Links to the old path are stale.

---

## Tools

| Tool | File | Purpose |
|------|------|---------|
| [CID Editor](#cid-editor) | `oac-cid-editor/OAC-CID-Editor.html` | Guided form editor for authoring and exporting JSON CID documents |
| [Compliance Logic](#compliance-logic) | `oac-cid-compliance-logic/OAC-CID-Compliance-Logic.html` | Static reference diagram of the upstream management controller's CID compliance check sequence |

---

## CID Editor

A multi-panel editor for authoring OAC CID documents and OCP-ratified Connector Profiles. Operates in two top-level modes — **CID** (full OAC document) and **Connector Profile** (reusable pinout definition) — each with **Guided** (form-based) and **Manual** (raw JSON with syntax highlighting) editing sub-modes. All modes stay in two-way sync.

**Sections covered:** metadata, power (input voltage, connector type, all OPL fields, declared power excursion profile), connectors (impedance, connector_profile reference, M-PESTI, high-speed lanes with protocol groups and link subdivision, clocking, discrete signals).

**Power Excursion:** An optional card, off by default. Enabling it offers the recommended interval grid of specification Table 7.3.2-2 in one click, or intervals can be entered by hand. Each row shows the Base Specification Section 10.1.4 ceiling at that interval alongside the declared ratio, and a plot draws the declared profile against the envelope. The profile is drawn as a **step**, because the nearest-shorter-interval rule of Section 7.3.2 is literally a step function — the plot and the normative rule agree by construction. Out-of-envelope points are marked in red.

**Visual Pin Map:** Expandable pin grid for each connector. Click any available cell to assign HS lane, clock, or discrete signal pins. Assigned pins are color-coded by type and labeled with protocol group and lane index. Pin A1 is permanently blocked (reserved for OAC_PRSNT#/M-PESTI).

**Live Validation:** Continuous schema validation in both Guided and Manual modes. Errors and warnings appear in a pane below the JSON preview with a badge count in the header.

**Import/Export:** Load any existing CID or Connector Profile JSON (auto-detected). Export as formatted or minified JSON.

**Help:** `?` button opens a modal with Getting Started guide, searchable Field Reference, Keyboard Shortcuts, and About/version info. Field-level `?` tooltip icons provide inline descriptions.

No external dependencies. See [oac-cid-editor/README.md](oac-cid-editor/README.md) for full documentation.

---

## Compliance Logic

A static reference diagram showing the full sequence of CID validation checks performed by the upstream management controller, their evaluated fields, and their possible outcomes (FAIL / WARN / PASS / SKIP). Thirteen checks, covering schema validation, power fields (`input_voltage`, `connector_type`, `opl_max_w`, `opl_emg_w`, `excursion`), connector profile resolution, high-speed lanes, clocking, discrete signals, and spec revision.

This is the diagram the Insertion Emulator's step 1 implements. Where the two disagree, one of them
is wrong and the disagreement is worth reporting.

No external dependencies.

---

## The CID Itself

`high_speed_lanes` is polymorphic — a single object or an **array** of named protocol groups.
`link_role` is not part of the v0.9 schema; it was removed because link topology has no bearing on
the power decision. A CID that still carries it is ignored under the unrecognized-key rule of
specification Section 7.1.

Protocol group names are unique **within a connector**, not across the document. Two connectors may
each declare a group named `pcie_primary`, and both tools here accept that; the expected
implementation error is over-enforcement.

---

## Version Alignment

Both tools are v0.9 throughout in their field sets and validation rules. The stale `0.7` and `0.8`
strings that previously survived in the Editor's About panel and export filenames were corrected on
2026-11-09, in the same pass that added the power excursion support.

When these tools are revised for a future schema version, the version strings to check are: the
Editor's header subtitle, its About panel rows, and its two export-filename fallbacks; and the
Compliance Logic diagram's footer. The Insertion Emulator carries two independent versions of its
own and is covered in
[`../../../tools/interactive/README.md`](../../../tools/interactive/README.md).
