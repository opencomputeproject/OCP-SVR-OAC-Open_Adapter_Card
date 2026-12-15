# OAC Connector Profiles

This directory contains OAC Connector Interface Definition (CID) connector profiles. A connector profile defines standard `high_speed_lanes`, `clocking`, and `discrete_signals` assignments for a given connector position and protocol configuration, allowing a CID to reference the profile by identifier rather than repeating the full pin-level declarations for every OAC that uses the same pinout.

**No profile in this directory is OCP-ratified.** The files fall into two groups, and the distinction between them is normative:

- **[Profiles Under Review](#profiles-under-review)** — proposed to the OCP OAC workstream for ratification. These are the candidates intended to become OCP-ratified profiles. Their pin assignments may still change during review, and nothing here constitutes ratification until the workstream says so.
- **[Illustrative Examples](#illustrative-examples)** — published only to demonstrate the profile file format and the naming convention. They are not under review and are not proposed for ratification.

The use of `connector_profile` in a CID is **mutually exclusive** with explicit signal definitions. When a connector object declares `connector_profile`, the `high_speed_lanes`, `clocking`, and `discrete_signals` sections shall not be present in that connector object. Only OCP-ratified profiles may be referenced — so until the workstream ratifies a profile, a CID shall declare `high_speed_lanes`, `clocking`, and `discrete_signals` explicitly. Where the specification and the files under [`examples/v0.9/`](../examples/v0.9/) reference a profile identifier, they do so on the assumption that the profile under review is ratified as proposed; those references are illustrative and are not a claim of ratification.

---

## Naming Convention

All profile identifiers use the prefix `OAC-PROF-` and follow this pattern:

```
OAC-PROF-<CONN0|CONN1..CONN6|CONN|CABLE>-<proto1>-x<lanes1>-<dir1>[-<proto2>-x<lanes2>-<dir2>]-v<n>[-minified]
```

| Token | Values | Description |
|-------|--------|-------------|
| `CONN0` \| `CONN1`..`CONN6` \| `CONN` \| `CABLE` | `CONN0`, `CONN1` through `CONN6`, `CONN`, or `CABLE` | The connector position or positions the profile is ratified against. `CONN0` = CONN0 only (9 assignable columns); `CONN1` through `CONN6` = that one position (8 assignable columns); `CONN` = more than one of CONN1 through CONN6, including all six; `CABLE` = the CABLE position. Derived from the profile's `applicable_conns` field, with which it shall agree |
| `<proto>` | e.g. `PCIeGen6`, `Eth200G` | Protocol abbreviation per Table 8.3-1 of the specification |
| `x<lanes>` | e.g. `x16`, `x4` | Total high-speed lane count for this protocol segment |
| `<dir>` | `IN` or `OUT` | Signal direction: `IN` = INBOUND (host→OAC), `OUT` = OUTBOUND (OAC→host) |
| `-v<n>` | e.g. `-v1`, `-v2` | Profile revision (incremented when pin assignments change) |
| `-minified` | optional | File contains minified JSON (no optional whitespace); functionally equivalent to the expanded form |

The `profile_id` field inside the JSON file shall always use the base identifier **without** the `-minified` suffix, regardless of whether the file itself is minified. The suffix applies only to the filename.

---

## Profiles Under Review

The two profiles below have been proposed to the OCP OAC workstream and are under review for ratification. They are the only profiles in this directory intended to become OCP-ratified. Review comments belong on the pull request or issue tracking each one.

| Profile ID | Connector | Protocol | Lanes | Direction | Files |
|------------|-----------|----------|-------|-----------|-------|
| `OAC-PROF-CONN0-PCIeGen6-x16-IN-v1` | CONN0 | PCIe Gen6 | x16 | INBOUND | [expanded](OAC-PROF-CONN0-PCIeGen6-x16-IN-v1.json) · [minified](OAC-PROF-CONN0-PCIeGen6-x16-IN-v1-minified.json) |
| `OAC-PROF-CONN-Eth200G-x16-OUT-v1` | CONN1–6 | Ethernet 200G | x16 | OUTBOUND | [expanded](OAC-PROF-CONN-Eth200G-x16-OUT-v1.json) · [minified](OAC-PROF-CONN-Eth200G-x16-OUT-v1-minified.json) |

---

## Illustrative Examples

The files below are published to show how the profile document format and the naming convention handle bifurcated protocol groups. They are **examples only**. They are not under review, they are not proposed for ratification, and they shall not be referenced by a CID's `connector_profile` field. An OAC with one of these configurations declares its signals explicitly in the CID.

| File ID | Connector | Protocol | Lanes | Direction | Files |
|---------|-----------|----------|-------|-----------|-------|
| `OAC-PROF-CONN0-PCIeGen6-x8-IN-PCIeGen6-x8-IN-v1` | CONN0 | PCIe Gen6 (x8+x8 bifurcation) | x8+x8 | INBOUND | [expanded](OAC-PROF-CONN0-PCIeGen6-x8-IN-PCIeGen6-x8-IN-v1.json) · [minified](OAC-PROF-CONN0-PCIeGen6-x8-IN-PCIeGen6-x8-IN-v1-minified.json) |
| `OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1` | CONN0 | PCIe Gen6 (x4+x4+x4+x4 quad bifurcation) | x4×4 | INBOUND | [expanded](OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1.json) · [minified](OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1-minified.json) |

These files carry well-formed `OAC-PROF-` identifiers because the naming convention is part of what they illustrate. A conformant `profile_id` is not a ratification claim, and an upstream management controller shall not treat one as such.

---

## Controller Support Requirement

An upstream management controller that claims conformance with the OAC CID Specification shall have built-in knowledge of the OCP-ratified profiles that the baseboard supports, published at or before the declared `schema_version`. No runtime fetch is required. A controller that encounters a `connector_profile` it does not recognize shall handle the reference robustly and shall not energize the slot on the strength of an unresolved profile. See [OAC-CID-Specification-v0.9.md](../specification/OAC-CID-Specification-v0.9.md) Section 8.3.

Because no profile in this directory is ratified, a controller has nothing it is obliged to recognize today. The profiles under review are the expected first entries in that set; the illustrative examples are not, and a controller shall treat their identifiers as unrecognized.

If an OAC's connector configuration does not match any available OCP-ratified profile, the OAC shall define its `high_speed_lanes`, `clocking`, and `discrete_signals` explicitly in the CID — `connector_profile` shall not be used in that case.

---

## Profile File Format

```json
{
  "oac_connector_profile": {
    "profile_id":     "OAC-PROF-...",
    "schema_version": "0.9",
    "applicable_conns": ["CONN0"],
    "description":    "...",
    "high_speed_lanes": { ... },
    "clocking":       [ ... ],
    "discrete_signals": [ ... ]
  }
}
```

`applicable_conns` declares the connector position or positions the profile was ratified against. It is a non-empty array drawn from `"CONN0"` (9 assignable columns, col 1–9), `"CONN1"` through `"CONN6"` (8 assignable columns each, col 1–8), the shorthand `"CONN1-6"` (exactly equivalent to naming all six of those positions, and not to be combined with any individual one of them), and `"CABLE"`, with each token appearing at most once.

All tokens in one array shall be drawn from a single geometry class — CONN0, the CONN1 through CONN6 set, or CABLE. The three classes differ in assignable column count, so an array that mixes them leaves the column count of the profile undefined and shall be treated as unrecognized.

The connector segment of `profile_id` is derived from this field and shall agree with it. `["CONN0"]` gives `CONN0`; a single-token array naming one of CONN1 through CONN6 gives that position, so `["CONN6"]` gives `CONN6`; any array naming more than one of CONN1 through CONN6, including `["CONN1-6"]`, gives `CONN`; and `["CABLE"]` gives `CABLE`.

CONN1 through CONN6 share a pin field and would each accept any profile drawn for that field, so naming one position is not an electrical claim. It records where the profile was ratified for use, which is a property of the baseboard the profile was drawn up against rather than of the connector. A profile that is genuinely position-agnostic says so with `["CONN1-6"]`. A profile is not required to define all three signal sections.

---

## Proposing New Profiles

To propose a new profile for OCP ratification, open a pull request against this repository with the proposed profile JSON file and a description of the OAC configuration it targets. A submission the workstream takes up is listed under [Profiles Under Review](#profiles-under-review) for the duration of the review. This README is updated when the workstream ratifies a profile, and only then does the profile become referenceable from a CID.

If the intent is to illustrate the document format rather than to standardize a pinout, say so in the pull request so the file is filed under [Illustrative Examples](#illustrative-examples) instead and is not taken into the review queue.
