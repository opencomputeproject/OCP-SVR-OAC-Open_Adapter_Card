# OAC Connector Profiles

This directory contains OAC Connector Interface Definition (CID) connector profiles. A connector profile defines standard `high_speed_lanes`, `clocking`, and `discrete_signals` assignments for a given connector position and protocol configuration, allowing a CID to reference the profile by identifier rather than repeating the full pin-level declarations for every OAC that uses the same pinout.

---

## Profile Categories

Every file in this directory belongs to exactly one of three categories. The category is a statement about a profile's **standing with the OCP OAC workstream**, not about the quality or completeness of the file, and the distinction is normative — it determines whether a CID may reference the profile at all.

| Category | Definition | Maintained by | Referenceable from a CID? |
|----------|------------|---------------|---------------------------|
| **[Example](#example)** | Illustrative examples, published to highlight capabilities and optionality for the connector profiles. They demonstrate the profile document format, the naming convention, and configurations such as bifurcated protocol groups. | Contributed; not version-controlled as a standard | No |
| **[Under Review](#under-review)** | Profiles submitted to the workstream by members and currently being assessed by the OCP OAC workstream. These are the candidates intended to become ratified. Pin assignments may still change during assessment. | Submitting member, under workstream assessment | No — not until ratified |
| **[OAC OCP Ratified](#oac-ocp-ratified)** | Profiles under strict version control and maintained by the OCP OAC workstream. A ratified profile's pin assignments are fixed for the life of its `-v<n>` revision; a change requires a new revision. | OCP OAC workstream | Yes |

**No profile in this directory is OCP-ratified today.** The [OAC OCP Ratified](#oac-ocp-ratified) section below is empty.

The use of `connector_profile` in a CID is **mutually exclusive** with explicit signal definitions. When a connector object declares `connector_profile`, the `high_speed_lanes`, `clocking`, and `discrete_signals` sections shall not be present in that connector object. Only OCP-ratified profiles may be referenced — so until the workstream ratifies a profile, a CID shall declare `high_speed_lanes`, `clocking`, and `discrete_signals` explicitly. Where the specification and the files under [`examples/v0.9/`](../examples/v0.9/) reference a profile identifier, they do so on the assumption that the profile under review is ratified as proposed; those references are illustrative and are not a claim of ratification.

A profile moves between categories in one direction only: a submission the workstream takes up moves from Under Review to OAC OCP Ratified, or is withdrawn. Example files are not in that queue and do not advance. See [Proposing New Profiles](#proposing-new-profiles) for how a file enters a category.

---

## Naming Convention

All profile identifiers use the prefix `OAC-PROF-` and follow this pattern:

```
OAC-PROF-<CONN0|CONN1..CONN6|CONN|CABLE>-<proto1>-x<lanes1>-<dir1>[-<proto2>-x<lanes2>-<dir2>]-v<n>[-minified]
```

| Token | Values | Description |
|-------|--------|-------------|
| `CONN0` \| `CONN1`..`CONN6` \| `CONN` \| `CABLE` | `CONN0`, `CONN1` through `CONN6`, `CONN`, or `CABLE` | The connector position or positions the profile is ratified against — or, for a profile not yet ratified, proposed against. `CONN0` = CONN0 only (9 assignable columns); `CONN1` through `CONN6` = that one position (8 assignable columns); `CONN` = more than one of CONN1 through CONN6, including all six; `CABLE` = the CABLE position. Derived from the profile's `applicable_conns` field, with which it shall agree |
| `<proto>` | e.g. `PCIeGen6`, `Eth200G` | Protocol abbreviation per Table 8.3-1 of the specification |
| `x<lanes>` | e.g. `x16`, `x4` | Total high-speed lane count for this protocol segment |
| `<dir>` | `IN` or `OUT` | Signal direction: `IN` = INBOUND (host→OAC), `OUT` = OUTBOUND (OAC→host) |
| `-v<n>` | e.g. `-v1`, `-v2` | Profile revision (incremented when pin assignments change) |
| `-minified` | optional | File contains minified JSON (no optional whitespace); functionally equivalent to the expanded form |

The `profile_id` field inside the JSON file shall always use the base identifier **without** the `-minified` suffix, regardless of whether the file itself is minified. The suffix applies only to the filename.

---

## Example

> **Category: Example.** Illustrative examples that highlight capabilities and optionality for the connector profiles. Not submitted to the workstream, not under assessment, and not referenceable from a CID.

The files below are published to show how the profile document format and the naming convention handle bifurcated protocol groups — one connector carrying several independent protocol groups, each with its own lane count and direction. They are **examples only**. They are not under review, they are not proposed for ratification, and they shall not be referenced by a CID's `connector_profile` field. An OAC with one of these configurations declares its signals explicitly in the CID.

| File ID | Connector | Protocol | Lanes | Direction | Files |
|---------|-----------|----------|-------|-----------|-------|
| `OAC-PROF-CONN0-PCIeGen6-x8-IN-PCIeGen6-x8-IN-v1` | CONN0 | PCIe Gen6 (x8+x8 bifurcation) | x8+x8 | INBOUND | [expanded](OAC-PROF-CONN0-PCIeGen6-x8-IN-PCIeGen6-x8-IN-v1.json) · [minified](OAC-PROF-CONN0-PCIeGen6-x8-IN-PCIeGen6-x8-IN-v1-minified.json) |
| `OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1` | CONN0 | PCIe Gen6 (x4+x4+x4+x4 quad bifurcation) | x4×4 | INBOUND | [expanded](OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1.json) · [minified](OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1-minified.json) |

These files carry well-formed `OAC-PROF-` identifiers because the naming convention is part of what they illustrate. A conformant `profile_id` is not a ratification claim, and an upstream management controller shall not treat one as such.

---

## Under Review

> **Category: Under Review.** Submitted to the OCP OAC workstream by members and currently being assessed. Intended to become ratified, but not referenceable from a CID until that happens.

The two profiles below have been submitted to the OCP OAC workstream and are under assessment for ratification. They are the only profiles in this directory intended to become OCP-ratified. Their pin assignments may still change during assessment. Review comments belong on the pull request or issue tracking each one.

| Profile ID | Connector | Protocol | Lanes | Direction | Files |
|------------|-----------|----------|-------|-----------|-------|
| `OAC-PROF-CONN0-PCIeGen6-x16-IN-v1` | CONN0 | PCIe Gen6 | x16 | INBOUND | [expanded](OAC-PROF-CONN0-PCIeGen6-x16-IN-v1.json) · [minified](OAC-PROF-CONN0-PCIeGen6-x16-IN-v1-minified.json) |
| `OAC-PROF-CONN-Eth200G-x16-OUT-v1` | CONN1–6 | Ethernet 200G | x16 | OUTBOUND | [expanded](OAC-PROF-CONN-Eth200G-x16-OUT-v1.json) · [minified](OAC-PROF-CONN-Eth200G-x16-OUT-v1-minified.json) |

---

## OAC OCP Ratified

> **Category: OAC OCP Ratified.** Under strict version control and maintained by the OCP OAC workstream. These are the only profiles a CID may reference from `connector_profile`.

**There are no OCP-ratified connector profiles at this time. This section is intentionally empty.**

Ratification is an act of the OCP OAC workstream, taken separately from merging a file into this repository. Once a profile is ratified, the workstream maintains it under strict version control: the pin assignments carried by a given `-v<n>` revision are fixed, and any change to `high_speed_lanes`, `clocking`, or `discrete_signals` requires a new revision with an incremented `-v<n>` rather than an edit in place. This is what makes a ratified identifier safe for an upstream management controller to resolve from built-in knowledge, and it is why only this category may be referenced from a CID's `connector_profile` field.

The profiles listed under [Under Review](#under-review) are the expected first entries here. This section and the table below are populated as the workstream ratifies them.

| Profile ID | Connector | Protocol | Lanes | Direction | Ratified | Files |
|------------|-----------|----------|-------|-----------|----------|-------|
| _None._ | | | | | | |

---

## Controller Support Requirement

An upstream management controller that claims conformance with the OAC CID Specification shall have built-in knowledge of the OCP-ratified profiles that the baseboard supports, published at or before the declared `oac_cid_spec_revision`. No runtime fetch is required. A controller that encounters a `connector_profile` it does not recognize shall handle the reference robustly and shall not energize the slot on the strength of an unresolved profile. See [OAC-CID-Specification-v0.9.md](../specification/OAC-CID-Specification-v0.9.md) Section 8.3.

Because the [OAC OCP Ratified](#oac-ocp-ratified) category is empty, a controller has nothing it is obliged to recognize today. The [Under Review](#under-review) profiles are the expected first entries in that set; the [Example](#example) files are not, and a controller shall treat the identifiers of both categories as unrecognized until ratification moves a profile into the ratified set.

If an OAC's connector configuration does not match any available OCP-ratified profile, the OAC shall define its `high_speed_lanes`, `clocking`, and `discrete_signals` explicitly in the CID — `connector_profile` shall not be used in that case.

---

## Profile File Format

```json
{
  "$schema": "https://raw.githubusercontent.com/.../refs/tags/cid-v0.9/management/cid/OAC-ConnectorProfile-v0.9.schema.json",
  "oac_connector_profile": {
    "profile_id":            "OAC-PROF-...",
    "oac_cid_spec_revision": "0.9",
    "profile_version":       "1.0",
    "applicable_conns": ["CONN0"],
    "description":    "...",
    "high_speed_lanes": { ... },
    "clocking":       [ ... ],
    "discrete_signals": [ ... ]
  }
}
```

`applicable_conns` declares the connector position or positions the profile was ratified against — or, for a profile in the [Example](#example) or [Under Review](#under-review) category, the positions it was drawn against. It is a non-empty array drawn from `"CONN0"` (9 assignable columns, col 1–9), `"CONN1"` through `"CONN6"` (8 assignable columns each, col 1–8), the shorthand `"CONN1-6"` (exactly equivalent to naming all six of those positions, and not to be combined with any individual one of them), and `"CABLE"`, with each token appearing at most once.

All tokens in one array shall be drawn from a single geometry class — CONN0, the CONN1 through CONN6 set, or CABLE. The three classes differ in assignable column count, so an array that mixes them leaves the column count of the profile undefined and shall be treated as unrecognized.

The connector segment of `profile_id` is derived from this field and shall agree with it. `["CONN0"]` gives `CONN0`; a single-token array naming one of CONN1 through CONN6 gives that position, so `["CONN6"]` gives `CONN6`; any array naming more than one of CONN1 through CONN6, including `["CONN1-6"]`, gives `CONN`; and `["CABLE"]` gives `CABLE`.

CONN1 through CONN6 share a pin field and would each accept any profile drawn for that field, so naming one position is not an electrical claim. It records where the profile is ratified — or, before ratification, proposed — for use, which is a property of the baseboard the profile was drawn up against rather than of the connector. A profile that is genuinely position-agnostic says so with `["CONN1-6"]`. A profile is not required to define all three signal sections.

---

## Known Issues

**None open.** Every profile in this folder, and every minified twin, is accepted by
[`../tools/validate-cid.py`](../tools/validate-cid.py) with no error and no warning.

**Resolved on 2026-12-16** and recorded here so they are not re-reported. All three were
naming-versus-behaviour disagreements of the kind no schema keyword catches — `signal_name` is free
text and `active_level` is an independent enumeration, so each file was structurally valid and said
two different things — and each was present in both the readable file and its minified twin.

Two signals declared `active_level` `ACTIVE_HIGH` while carrying the active-low `#` suffix, an
`OPEN_DRAIN` driver, `default_state` `HIGH` and a required pull-up: `CLKREQ2#` in the x4x4x4x4
profile, and `WAKE1#` in the x8x8 profile, whose sibling `WAKE0#` was identical in every respect
except that it declared `ACTIVE_LOW`. Both now declare `ACTIVE_LOW`.

The third ran the other way. `CLKREQ3` in the
[x4x4x4x4](OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1.json)
profile declared `ACTIVE_LOW` but carried no `#` suffix, while `CLKREQ0#`, `CLKREQ1#` and
`CLKREQ2#` in the same array did. Section 7.4.5 states that an active-low signal **shall** use the
`#` suffix, so the name was the part that was wrong; it is now `CLKREQ3#`. The profile is not
ratified, so renaming the signal cost nothing — a CID referencing a ratified profile could not have
been treated so lightly.

`validate-cid.py` now reports the first form as an error and the second as a warning, so neither
class can return unnoticed. Section 7.4.5 states the rule only in the active-low direction, which
is why the two carry different severities.

Each correction had to be made in three places, not one: the readable file, its minified twin, and
the copies embedded in the emulator baseboard capability declarations under
[`../../tools/interactive/oac-insertion-discovery-initialization-emulator/baseboards/`](../../tools/interactive/oac-insertion-discovery-initialization-emulator/baseboards/).
Each of the two baseboard files carries its own copy of all four published profiles, so the four
profiles exist as eight embedded copies, and both of these defects were first corrected in the
published file alone and left the embedded copies behind. **After editing any profile, verify all
eight.** All eight are equal to their published counterparts as of this revision.

---

## Proposing New Profiles

To propose a new profile for OCP ratification, open a pull request against this repository with the proposed profile JSON file and a description of the OAC configuration it targets. State the category you are proposing the file for, because that determines how it is handled:

- **[Under Review](#under-review)** — you are asking the workstream to assess the pinout for ratification. A submission the workstream takes up is listed in that section for the duration of the assessment. When the workstream ratifies it, the file moves to [OAC OCP Ratified](#oac-ocp-ratified) and this README is updated; only then does the profile become referenceable from a CID.
- **[Example](#example)** — you are illustrating the document format, the naming convention, or an optional capability rather than standardizing a pinout. Say so in the pull request so the file is filed as an example and is not taken into the assessment queue.

Nothing is submitted directly to [OAC OCP Ratified](#oac-ocp-ratified). Entries arrive there only by workstream ratification of a profile that has been through [Under Review](#under-review).
