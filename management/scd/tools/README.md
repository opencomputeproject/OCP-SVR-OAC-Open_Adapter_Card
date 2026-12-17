# tools

Tooling for validating OAC Slot Configuration Data documents against the CID and against the SCD Definition they were composed from.

## Contents

| File | Description |
|------|-------------|
| [validate-scd.py](validate-scd.py) | Validator implementing Specification Sections 7, 9, 11, and 13, reporting a diagnostic code per finding and the SCDA Acceptance State of Section 11.4. An optional `--schema` flag adds Draft 2020-12 validation against the two schemas beside the specification |

## Requirements

Python 3.8 or later. No third-party dependencies for the default run. The optional `--schema` layer
needs [`jsonschema`](https://pypi.org/project/jsonschema/); without it the flag exits `2` with an
install hint, and every other mode is unaffected.

## Usage

```
python3 validate-scd.py --scdd <scdd.json> [--scda <scda.json>]
                        [--cid <cid.json>] [--profiles <dir>] [--schema]
```

| Argument | Description |
|----------|-------------|
| `--scdd` | Path to the SCD Definition. Required |
| `--scda` | Path to an SCD Assignment to check against that Definition. Optional |
| `--cid` | Path to the OAC's CID. Optional, and needed to resolve `cid_binding` entries |
| `--profiles` | Directory containing connector profiles (`OAC-PROF-*.json`) |
| `--schema` | Also validate each document against its Draft 2020-12 JSON Schema. Off by default |
| `--scdd-schema`, `--scda-schema` | Override the schema files `--schema` loads. Default to the two beside the specification |

A Definition can be checked on its own, which is what an OAC vendor wants during authoring:

```
python3 validate-scd.py \
    --scdd ../examples/OAC-SCDD-0.9-TripleB-Bifurcatable-VendorField.json
```

A full triple resolves every binding as well:

```
python3 validate-scd.py \
    --cid  ../examples/OAC-CID-0.9-TripleC-MultiConnector-NameReuse.json \
    --scdd ../examples/OAC-SCDD-0.9-TripleC-MultiConnector-NameReuse.json \
    --scda ../examples/OAC-SCDA-0.9-TripleC-Slot1-PartialSubdivision.json
```

An unresolvable `connector_profile` reference is reported only when some field actually binds into that connector. A CID may legitimately reference profiles this invocation was not given, and complaining about one nothing depends on is noise. When a binding does reach into a profile-declared connector, supply `--profiles`; a profile can be the sole source of a connector's protocol groups and therefore of the names those bindings resolve against.

Exit status: `0` accepted, and energizable where an Assignment was supplied, `1` rejected, `2` tool or input error, `3` not rejected but reporting State Set 15 state 4, and therefore not energizable.

### --schema

By default this tool checks the root `$schema` key as a string and goes no further; it does not
fetch the schema and does not validate against it. `--schema` adds that second layer, loading
[`../OAC-SCDD-v0.9.schema.json`](../OAC-SCDD-v0.9.schema.json) and
[`../OAC-SCDA-v0.9.schema.json`](../OAC-SCDA-v0.9.schema.json) from disk. The URI in the document is
still never dereferenced, so the tool behaves identically on a build machine and on a bench.

```
python3 validate-scd.py --scdd ../examples/OAC-SCDD-0.9-TripleA-Minimal-NoSubdivision.json --schema
```

The flag is off by default because the two layers answer different questions and a build machine
without `jsonschema` should still be able to run the semantic half. This tool predates its schemas,
so turning the layer on by default would break invocations that work today; the sibling
[`../../cid/tools/validate-cid.py`](../../cid/tools/validate-cid.py) was written after its schemas
existed, has no such history to preserve, and therefore runs the schema layer by default with a
`--no-schema` opt-out. The asymmetry is deliberate. They are complementary in both
directions, which is why neither replaces the other: an unrecognized key at the root of `oac_scdd`
is a misspelling the schema closes off and the semantic checks never look at, while a controller
assigning a sentinel value is a well-formed integer in a well-formed object that only Section 7.9
rule 4 makes a defect.

Schema violations print in the finding list with `----` where a code would go, and they reject the
document:

```
REJECTED        bad.json
  ----  SCHEMA (Definition)              $.oac_scdd: Unevaluated properties are not allowed ('typpo_field' was unexpected)
  SCDA Acceptance State: 2 (Invalid Configuration)
```

The blank code column is deliberate. The `0xNN` codes below are the remains of the rejection code
table the specification withdrew at revision 7, and that table never had an entry for a schema
violation; printing one would invent a code the workstream retired the authority to assign.

**Acceptance is not energization, and the tool reports both.** Where `--scda` is supplied, the last line of a successful run is the SCDA Acceptance State the OAC's sensor would carry per Section 11.4. An Assignment that omits a field in effect that the Definition marks `required` is not rejected — an absent key is not a validation failure, and making one of it would break the atomicity of Section 11.3 — but it is not a valid configuration either: it reports state 4, Missing Configuration, and Section 11.1 step 6 forbids the upstream management controller to assert `OAC_PWR_EN` on that reading. Exit `3` is that case: the document is conformant and the slot still does not come up.

```
ACCEPTED  0x00  OAC-SCDA-0.9-TripleC-Slot1-PartialSubdivision.json
  SCDA Acceptance State: 1 (Valid Configuration) -- OAC_PWR_EN may be asserted
```

A field whose `applies_when` predicate is unsatisfied is not **in effect** per Section 7.9 and is not counted against the state, because defaulting it deprives the OAC of nothing. The same exclusion covers a sentinel held on such a field.

Two caveats on the codes.

**They are this tool's vocabulary, not the specification's.** The codes were a rejection code table in the specification until the workstream withdrew that table at revision 7, on the grounds that no transport for a rejection code had been agreed and that the subject belongs with a future OAC Base Specification release. The specification now defines no rejection reporting and leaves it to the OAC vendor; see Section 11.3.4. The codes were kept here because a diagnostic tool needs a stable way to name a finding. Read a code as this tool's name for a defect, never as what a conformant OAC reports — there is no longer any such thing. The withdrawn table remains retrievable from git history at the commit named in the revision 7 entry of [`../CHANGELOG.md`](../CHANGELOG.md).

**Some findings are Definition-side.** The original table enumerated what an OAC reports when rejecting an *Assignment*. This tool also checks the Definition, which no OAC ever rejects, and reuses the nearest code for those defects — `0x03 MISSING_SECTION` for a descriptor with no `default`, for instance. A Definition-side finding is an authoring diagnostic. What it tells the upstream management controller is that the OAC is non-conformant and the sequence of Section 11.1 shall not proceed, which Sections 7.6 and 11.2.1 require of the controller directly.

## What It Checks

| Area | Checks |
|------|--------|
| Definition document | Well-formed JSON, `oac_scdd` root key, recognized `oac_scd_spec_revision`, a closed `metadata` key set per Table 7.2-1, `definition_revision` an integer ≥ 1 *where declared*, non-empty `fields`, no `null` values |
| Field descriptors | Identifier namespace (`ocp.` or `pen.<PEN>.`), membership of the Section 10 registry for anything `ocp.` prefixed, character set, 128-character limit, uniqueness, `display_name` and `description`, type — the retired `string` type and its `max_length` key are both reported — response class, **mandatory default**, min/max declared as a pair, only on integers, and with `min` not above `max`, enumeration values and value uniqueness, default membership in the enumeration |
| Sentinel semantics | A `sentinel_default` must be an integer field with min/max and a default **outside** the range, and must declare `response: "required"` per Section 7.6 rule 3; an out-of-range default **not** flagged is reported, which is what distinguishes a deliberate sentinel from a typo |
| Gating | `applies_when.field` must name a declared descriptor, and that descriptor must not itself carry `applies_when`. A chain would make the predicate depend on a second predicate, which Section 7.9 forbids. `applies_when.equals` must be of the governing field's declared type: Section 7.5's prohibition on coercion binds the predicate too, and the comparison is made strictly, so a boolean predicate is never satisfied by the integer `1` |
| CID bindings | `protocol_group` bindings carry both `cid_connector` and `cid_group_name` and no `constraint`; `power.primary` bindings carry `constraint: "opl_range"` and neither connector field |
| Subdivision identifiers | The identifier's connector and group segments must agree with its binding, and every declared mode must be a well-formed `x`-notation string |
| Against the CID | Every binding resolves to a real `(connector, group name)` pair; subdivision mode lane counts sum to the group's `total_lanes`; registry power fields' `min`/`max`/`default` match the CID's OPL fields; no residual `link_subdivision` left in the CID |
| Group names | Duplicate names **within** a connector are rejected. Names reused **across** connectors are accepted — see below |
| Assignment document | `oac_scda` root key, recognized `oac_scd_spec_revision`, a closed `metadata` key set per Table 9.2-1, duplicate JSON keys, `null` values. The `definition_revision` echo is deliberately **not** compared against the Definition |
| Assignment values | Every key declared in the Definition, type conformance with no coercion, integer range, enumeration membership by value, and refusal of the sentinel value |
| SCDA acceptance state | Which `required` fields in effect the Assignment left to their declared defaults, and therefore whether the OAC would report State Set 15 state 1 or state 4. A field whose `applies_when` predicate is unsatisfied is not counted. This is reported alongside acceptance, never as a rejection |
| Cross-field power | `ocp.initial_power_max_w` does not exceed `ocp.max_power_w`, and `ocp.initial_power_min_w` does not exceed `ocp.initial_power_max_w`. A field omitted from the Assignment is compared at the default it falls back to |
| Transferred size | Both documents are re-serialized minified and measured against the 64 KB limit of Section 13 |

## The Case Worth Calling Out

Protocol group names are unique within a connector, not across the document. Triple C declares a group named `pcie_primary` on both CONN0 and CONN2, which is conformant. Under per-connector scoping the expected implementation error is **over**-enforcement, so cross-connector reuse draws no finding, deliberately — anyone reintroducing a document-wide uniqueness check would reject reference material this repository publishes. The matching defect, the same name twice on one connector, is still rejected.

## What It Deliberately Does Not Report

Four things are silent by design, and each was a check that existed or was proposed and then removed. Cross-connector group name reuse, per the section above. An Assignment echoing a `definition_revision` that differs from the Definition's, and one omitting the echo entirely — the echo is informational, the OAC does not validate it, and Section 6.4's management controller reset model is what establishes Definition currency. And an `optional` field explicitly carrying `"sentinel_default": false`, which is legitimate: the Section 7.6 rule 3 check is conditioned on the sentinel flag, and widening it to the response class alone would flag every optional field in every Definition.

There is also no separate check for the Section 11.4 prohibition on assigning a sentinel, which is a deliberate omission rather than a gap. Under a Definition conformant to Section 7.6 rule 3, *holds a sentinel* and *is a defaulted `required` field in effect* are the same condition, so counting defaulted `required` fields already reports the prohibition exactly. Under a Definition that is not conformant, it is rejected before any acceptance state is computed. The scoping by *in effect* is load-bearing: rule 4 forbids the controller to assign a sentinel, so counting a gated sentinel whose predicate is unsatisfied would put state 1 permanently out of reach and deadlock the slot.

## Duplicate Keys

Duplicate JSON keys are detected through an `object_pairs_hook` rather than after parsing, because `json.load` on its own collapses them silently — which is exactly the resolution Section 9.5 refuses to pick. A duplicate reaches the finding list; it never reaches the parsed document.

All shipped examples validate clean.

## Limitations

The tool validates documents against each other. It does not validate a CID against the CID specification, evaluate baseboard capability — whether the *platform* can supply the selected power or accept the selected subdivision — or exercise the PLDM transport. A CID supplied with `--cid` is read as the thing the Definition binds into, and is taken as given; nothing here reports a defect that lies wholly inside it. To check the CID itself, run [`../../cid/tools/validate-cid.py`](../../cid/tools/validate-cid.py) over it first. Its Section 13 size check re-serializes each document minified and measures that, which is the right quantity but not the identical byte sequence a given OAC will transmit; treat a result near the limit as advisory. For CID authoring and platform compatibility, see the [interactive tools](../../cid/tools/interactive/) in the CID directory.
