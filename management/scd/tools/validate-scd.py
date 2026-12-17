#!/usr/bin/env python3
"""
OAC SCD validator.

Validates an SCD Definition and, optionally, an SCD Assignment composed
against it, applying the checks of OAC-SCD-Specification-v0.9 Sections 7, 9
and 11.

The numeric codes this tool prints are its own diagnostic vocabulary and are
not a citation of the specification. They were the specification's rejection
code table until the workstream withdrew it at revision 7; it now defines
no rejection reporting at all and leaves it to the OAC vendor, per Section
11.3.4. The codes were kept here because a diagnostic tool needs a stable way
to name a finding and the self-test suite asserts on them. Read a code as "this
tool's name for this defect," never as "what a conformant OAC reports."

A Definition may be checked on its own. Supplying --cid additionally resolves
every cid_binding against the OAC's Connector Interface Definition, and
--profiles supplies the directory of ratified connector profiles needed to
resolve a CID connector declared by connector_profile reference.

--schema adds a second layer: each supplied document is validated against its
Draft 2020-12 JSON Schema, loaded from the local file beside the specification
and never from the network. It is off by default and changes nothing when
omitted. Two layers are kept apart rather than merged because they answer
different questions -- the schema says whether the document is well formed, the
checks below say whether it means anything -- and because a build machine
without the jsonschema package should still be able to run the semantic half.
Schema violations print with no numeric code, for the reason given above: the
withdrawn table never had one for them.

Usage:
    validate-scd.py --scdd <scdd.json> [--scda <scda.json>]
                    [--cid <cid.json>] [--profiles <dir>] [--schema]

Acceptance is not the same question as energization. Where an Assignment is
supplied, the tool also reports the SCDA Acceptance State the OAC's sensor
would carry per Specification Section 11.4. An Assignment that omits a field
the Definition marks `required` is not rejected -- an absent key is not a
validation failure -- but it is not a valid configuration either: it reports state 4,
Missing Configuration, and Section 11.1 step 6 forbids the upstream management
controller to assert OAC_PWR_EN on that reading.

Exit status is 0 when the documents would be accepted and, where an Assignment
was supplied, the slot would be energized; 1 when they would be rejected --
including on a schema violation under --schema -- 2 on a usage or I/O error,
which is also where a missing jsonschema package lands, and 3
when the Assignment would not be rejected but reports state 4, which is not a
valid configuration and does not energize the slot.
"""

import argparse
import json
import os
import re
import sys

# Specification revisions this tool implements. Exactly one, with no
# compatibility path: Section 11.3.1 check 2 requires an exact match, major and
# minor both, because a partially understood Definition can produce a
# configuration both sides believe is valid and that is not. The metadata file
# deliberately differs and tolerates a differing minor component; see
# OAC-Metadata-Specification-v0.9.md Section 5.2 for why the two rules diverge.
#
# Renamed from SCHEMA_VERSIONS in the 2026-12-16 revision, following the field it reads.
SPEC_REVISIONS = {"0.9"}

# The structural schemas each document declares in its root $schema key, pinned
# to a release tag rather than a mutable branch. Required in every instance as
# of the 2026-12-16 revision. These URIs are compared as strings and are never
# fetched -- this tool performs no network access. The comparison checks only
# that a document names the schema it is being checked against, so that a file
# written for a different revision cannot be silently measured against this
# one's rules.
#
# Validating the document against the schema is a separate layer, off by
# default, reached with --schema. It loads the schema from the local path
# below, never from the URI, for the same reason: a tool that silently reached
# the network would behave differently on a build machine than on a bench.
SCDD_SCHEMA_URI = ("https://raw.githubusercontent.com/opencomputeproject/"
                   "OCP-SVR-OAC-Open_Adapter_Card/refs/tags/scd-v0.9/"
                   "management/scd/OAC-SCDD-v0.9.schema.json")
SCDA_SCHEMA_URI = ("https://raw.githubusercontent.com/opencomputeproject/"
                   "OCP-SVR-OAC-Open_Adapter_Card/refs/tags/scd-v0.9/"
                   "management/scd/OAC-SCDA-v0.9.schema.json")

_SCD_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCDD_SCHEMA_PATH = os.path.join(_SCD_DIR, "OAC-SCDD-v0.9.schema.json")
SCDA_SCHEMA_PATH = os.path.join(_SCD_DIR, "OAC-SCDA-v0.9.schema.json")

VALID_CONNECTOR_IDS = {"CONN0", "CONN1", "CONN2", "CONN3",
                       "CONN4", "CONN5", "CONN6", "CABLE"}


class Findings:
    def __init__(self):
        self.items = []

    def add(self, code, name, detail):
        self.items.append((code, name, detail))

    def __bool__(self):
        return bool(self.items)


def load_profiles(directory):
    """Map profile_id -> profile object, for resolving connector_profile refs."""
    profiles = {}
    if not directory or not os.path.isdir(directory):
        return profiles
    for fn in os.listdir(directory):
        if not fn.endswith(".json"):
            continue
        try:
            with open(os.path.join(directory, fn)) as fh:
                obj = json.load(fh)
        except (OSError, ValueError):
            continue
        prof = obj.get("oac_connector_profile")
        if isinstance(prof, dict) and "profile_id" in prof:
            profiles[prof["profile_id"]] = prof
    return profiles


def protocol_groups(cid_connector, profiles, f, code=0x10,
                    name="CONSTRAINT_CONFLICT"):
    """
    Resolve a CID connector to its ordered list of protocol groups, following a
    connector_profile reference when present.
    Returns None when the structure cannot be resolved.
    """
    profile_id = cid_connector.get("connector_profile")
    source = cid_connector
    if profile_id is not None:
        if profile_id not in profiles:
            f.add(code, name,
                  "connector %s references profile %r which could not be resolved; "
                  "protocol group structure is indeterminate"
                  % (cid_connector.get("id"), profile_id))
            return None
        source = profiles[profile_id]

    hsl = source.get("high_speed_lanes")
    if hsl is None:
        return []
    return hsl if isinstance(hsl, list) else [hsl]


def find_nulls(node, f, path="oac_scdd", code=0x0B, name="NULL_VALUE"):
    """Walk a document reporting every null. Absence and null are not the same
    thing: absence selects a declared default, null selects nothing."""
    if isinstance(node, dict):
        for k, v in node.items():
            if v is None:
                f.add(code, name,
                      "%s.%s is null; absence and null are not equivalent" % (path, k))
            else:
                find_nulls(v, f, "%s.%s" % (path, k), code, name)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            find_nulls(v, f, "%s[%d]" % (path, i), code, name)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

VALID_TYPES = {"integer", "boolean", "enumeration"}
VALID_RESPONSE = {"required", "optional"}
VALID_CID_OBJECTS = {"protocol_group", "power.primary"}

ID_RE = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)*$")
PEN_RE = re.compile(r"^pen\.[1-9][0-9]*\.")
MODE_RE = re.compile(r"^(x[0-9]+)+$")
SUBDIV_PREFIX = "ocp.link_subdivision."

# Specification Tables 7.2-1 and 9.2-1 -- the complete metadata vocabulary of
# each document. Both tables close the set: "An OAC shall not declare a metadata
# key this table does not define." A key outside these sets is reported rather
# than ignored, which is what catches a document still carrying a field a
# previous revision defined.
#
# Both revision keys were renamed in the 2026-12-16 revision: schema_version became
# oac_scd_spec_revision and oac_spec_revision became oac_base_spec_revision.
# The old names are therefore no longer in these sets and a document still
# carrying one is reported twice -- once as an unknown metadata key and once as
# a missing required one. That is the intended outcome and not a double count.
SCDD_METADATA_KEYS = {"oac_scd_spec_revision", "oac_base_spec_revision",
                      "definition_revision", "description"}
SCDA_METADATA_KEYS = {"oac_scd_spec_revision", "definition_revision",
                      "description"}

# Specification Section 10 -- the complete ocp. registry. Section 7.4 reserves
# the ocp. prefix for fields this specification defines, so an ocp. identifier
# outside this set and outside the link subdivision family is not defined by
# anything. That subsumes the identifiers of withdrawn drafts, which is why no
# separate retired-identifier list is kept here.
OCP_REGISTRY = {
    "ocp.slot_id",
    "ocp.max_power_w",
    "ocp.initial_power_max_w",
    "ocp.initial_power_min_w",
}

# Specification Section 10 -- registry fields whose bounds derive from the CID.
# field id -> (min source, max source, default source or None)
POWER_REGISTRY = {
    "ocp.max_power_w": ("opl_emg_w", "opl_max_w", "opl_max_w"),
    "ocp.initial_power_max_w": ("opl_set_min_w", "opl_max_w", None),
    "ocp.initial_power_min_w": ("opl_set_min_w", "opl_max_w", "opl_set_min_w"),
}

# Specification Sections 13.1 and 13.2 -- the same limit for both documents.
MAX_TRANSFERRED_BYTES = 65536


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def _type_matches(ftype, value):
    """Whether a JSON value conforms to a declared field type, strictly.

    Section 7.5 permits no coercion. The bool/int distinction is the one that
    matters in Python, where True == 1 is true and isinstance(True, int) is
    also true, so a naive comparison treats a boolean predicate and an integer
    configuration value as equal.
    """
    if ftype == "integer":
        return _is_int(value)
    if ftype == "boolean":
        return isinstance(value, bool)
    if ftype == "enumeration":
        return isinstance(value, str)
    return True


def _dup_key_hook(pairs):
    """object_pairs_hook that records duplicate keys instead of silently
    dropping them -- ECMA-404 leaves duplicate resolution undefined, so the
    specification requires rejection rather than first-wins or last-wins."""
    seen = {}
    dups = []
    for k, v in pairs:
        if k in seen:
            dups.append(k)
        seen[k] = v
    if dups:
        seen.setdefault("__duplicate_keys__", []).extend(dups)
    return seen


def mode_segments(mode):
    """Return the list of lane-segment widths in a subdivision mode string,
    or None if the string is not a well-formed mode."""
    if not isinstance(mode, str) or not MODE_RE.match(mode):
        return None
    return [int(n) for n in re.findall(r"x([0-9]+)", mode)]


def cid_group_index(cid, profiles, f):
    """Build {(connector_id, group_name): group} from a v0.9 CID, enforcing
    per-connector name uniqueness. Names reused across different connectors are
    conformant and must not be reported.

    Returns (index, unresolved), where unresolved maps a connector identifier to
    the profile reference that could not be read. An unresolved profile is not
    itself a finding: a CID may legitimately reference profiles this invocation
    was not given, and it only matters if some field actually binds into that
    connector. check_bindings reports it there, where it is actionable."""
    index = {}
    unresolved = {}
    for conn in cid.get("connectors", []):
        cid_id = conn.get("id")
        if not conn.get("populated", True):
            continue
        probe = Findings()
        groups = protocol_groups(conn, profiles, probe)
        if groups is None:
            unresolved[cid_id] = conn.get("connector_profile")
            continue
        local = set()
        for grp in groups:
            name = grp.get("name")
            if name is None:
                # A CID predating the group-name requirement, or a profile not
                # yet republished with names. Unnameable groups are simply not
                # bindable; a field that targets one is reported by
                # check_bindings as an unresolved key.
                continue
            if name in local:
                f.add(0x10, "CONSTRAINT_CONFLICT",
                      "connector %s declares two protocol groups named %r; names must "
                      "be unique within a connector, which makes the "
                      "(cid_connector, cid_group_name) pair ambiguous here"
                      % (cid_id, name))
                continue
            local.add(name)
            index[(cid_id, name)] = grp
    return index, unresolved


def check_descriptor(d, i, f, declared_ids):
    """Structural checks on a single field descriptor. Returns the id, or None."""
    where = "fields[%d]" % i
    fid = d.get("id")

    if not isinstance(fid, str) or not fid:
        f.add(0x01, "MALFORMED_JSON", "%s has no usable id" % where)
        return None
    where = "field %s" % fid

    if fid in declared_ids:
        f.add(0x05, "DUPLICATE_KEY",
              "%s is declared more than once; field identifiers are the "
              "Assignment's keys and must be unique" % where)
    if not (fid.startswith("ocp.") or PEN_RE.match(fid)):
        f.add(0x04, "UNKNOWN_FIELD_ID",
              "%s uses an unrecognized namespace prefix; expected 'ocp.' or "
              "'pen.<IANA PEN>.'" % where)
    elif fid.startswith("ocp.") and fid not in OCP_REGISTRY and \
            not fid.startswith(SUBDIV_PREFIX):
        f.add(0x04, "UNKNOWN_FIELD_ID",
              "%s is not defined by the ocp. registry of Specification Section 10; "
              "the ocp. prefix is reserved for fields this specification defines, "
              "so a vendor field belongs under 'pen.<IANA PEN>.' instead" % where)
    if not ID_RE.match(fid):
        f.add(0x04, "UNKNOWN_FIELD_ID",
              "%s contains characters outside lowercase snake_case segments" % where)
    if len(fid) > 128:
        f.add(0x04, "UNKNOWN_FIELD_ID",
              "%s is %d characters; Specification Section 7.4 limits an identifier "
              "to 128" % (where, len(fid)))

    dn = d.get("display_name")
    if not isinstance(dn, str) or not 1 <= len(dn) <= 64:
        f.add(0x06, "TYPE_MISMATCH",
              "%s display_name must be a string of 1..64 characters" % where)
    if not isinstance(d.get("description"), str):
        f.add(0x06, "TYPE_MISMATCH", "%s description must be a string" % where)

    ftype = d.get("type")
    if ftype not in VALID_TYPES:
        f.add(0x06, "TYPE_MISMATCH",
              "%s type is %r; expected one of %s" % (where, ftype, sorted(VALID_TYPES)))
    if d.get("response") not in VALID_RESPONSE:
        f.add(0x06, "TYPE_MISMATCH",
              "%s response is %r; expected 'required' or 'optional'"
              % (where, d.get("response")))

    if "default" not in d:
        f.add(0x03, "MISSING_SECTION",
              "%s declares no default; every field descriptor must carry one, "
              "which is what makes a sparse Assignment safe" % where)

    has_min, has_max = "min" in d, "max" in d
    if has_min != has_max:
        f.add(0x07, "OUT_OF_RANGE",
              "%s declares one of min/max without the other" % where)
    if ftype != "integer" and (has_min or has_max):
        f.add(0x06, "TYPE_MISMATCH",
              "%s declares min/max but is not an integer field" % where)
    # Bounds that are not themselves integers are reported here rather than left
    # to the range comparisons below, which would raise on a str/int comparison.
    bounds_ok = True
    for key in ("min", "max"):
        if key in d and not _is_int(d.get(key)):
            bounds_ok = False
            f.add(0x06, "TYPE_MISMATCH",
                  "%s declares %s as %r, which is not an integer"
                  % (where, key, d.get(key)))
    if (ftype == "integer" and has_min and has_max and bounds_ok
            and d["min"] > d["max"]):
        f.add(0x07, "OUT_OF_RANGE",
              "%s declares min %r above max %r; the range is empty, so no value "
              "could ever be assigned and the field would hold its default "
              "permanently" % (where, d["min"], d["max"]))
    if "max_length" in d:
        f.add(0x06, "TYPE_MISMATCH",
              "%s declares max_length, which was retired in this revision together "
              "with the string type it bounded; see Specification Section 7.5" % where)

    default = d.get("default")
    sentinel = d.get("sentinel_default", False)
    if not isinstance(sentinel, bool):
        f.add(0x06, "TYPE_MISMATCH", "%s sentinel_default must be a boolean" % where)
        sentinel = bool(sentinel)

    if sentinel and d.get("response") != "required":
        f.add(0x07, "OUT_OF_RANGE",
              "%s is flagged sentinel_default but its response is %r; a "
              "sentinel means 'not assigned', so omitting the field cannot be "
              "costless and the descriptor shall declare response 'required'. "
              "See Specification Section 7.6 rule 3" % (where, d.get("response")))

    if ftype == "integer":
        if "default" in d and not _is_int(default):
            f.add(0x06, "TYPE_MISMATCH",
                  "%s is an integer field but its default is %r" % (where, default))
        elif has_min and has_max and bounds_ok and _is_int(default):
            inside = d["min"] <= default <= d["max"]
            if sentinel and inside:
                f.add(0x07, "OUT_OF_RANGE",
                      "%s is flagged sentinel_default but its default %r lies inside "
                      "[%r, %r]; a sentinel must be unassignable"
                      % (where, default, d["min"], d["max"]))
            if not sentinel and not inside:
                f.add(0x07, "OUT_OF_RANGE",
                      "%s default %r lies outside [%r, %r] and is not flagged "
                      "sentinel_default; the flag exists so a deliberate "
                      "out-of-range default is distinguishable from a typo"
                      % (where, default, d["min"], d["max"]))
        elif sentinel:
            f.add(0x07, "OUT_OF_RANGE",
                  "%s is flagged sentinel_default but declares no min/max, so there "
                  "is no range for the sentinel to sit outside of" % where)
    elif sentinel:
        f.add(0x07, "OUT_OF_RANGE",
              "%s is flagged sentinel_default but is not an integer field" % where)

    if ftype == "boolean" and "default" in d and not isinstance(default, bool):
        f.add(0x06, "TYPE_MISMATCH",
              "%s is a boolean field but its default is %r" % (where, default))

    if ftype == "enumeration":
        values = d.get("values")
        if not isinstance(values, list) or not values:
            f.add(0x09, "INVALID_ENUM_VALUE",
                  "%s is an enumeration but declares no values array" % where)
        else:
            literals = []
            for v in values:
                if not isinstance(v, dict) or "value" not in v or "description" not in v:
                    f.add(0x09, "INVALID_ENUM_VALUE",
                          "%s has a values element missing value or description" % where)
                    continue
                if v["value"] in literals:
                    f.add(0x05, "DUPLICATE_KEY",
                          "%s declares the value %r more than once" % (where, v["value"]))
                literals.append(v["value"])
            if "default" in d and default not in literals:
                f.add(0x09, "INVALID_ENUM_VALUE",
                      "%s default %r is not among its declared values %s"
                      % (where, default, literals))
    elif "values" in d:
        f.add(0x06, "TYPE_MISMATCH",
              "%s declares a values array but is not an enumeration" % where)

    cb = d.get("cid_binding")
    if cb is not None:
        if not isinstance(cb, dict):
            f.add(0x06, "TYPE_MISMATCH", "%s cid_binding must be an object" % where)
        else:
            obj = cb.get("cid_object")
            if obj not in VALID_CID_OBJECTS:
                f.add(0x06, "TYPE_MISMATCH",
                      "%s cid_binding.cid_object is %r; expected one of %s"
                      % (where, obj, sorted(VALID_CID_OBJECTS)))
            elif obj == "protocol_group":
                for k in ("cid_connector", "cid_group_name"):
                    if not isinstance(cb.get(k), str):
                        f.add(0x03, "MISSING_SECTION",
                              "%s has a protocol_group binding without %s; protocol "
                              "groups live inside connectors, so the pair is the key"
                              % (where, k))
                if cb.get("cid_connector") not in VALID_CONNECTOR_IDS and \
                        isinstance(cb.get("cid_connector"), str):
                    f.add(0x04, "UNKNOWN_FIELD_ID",
                          "%s cid_binding.cid_connector is %r; expected canonical CID "
                          "casing, one of %s"
                          % (where, cb.get("cid_connector"), sorted(VALID_CONNECTOR_IDS)))
                if "constraint" in cb:
                    f.add(0x10, "CONSTRAINT_CONFLICT",
                          "%s carries constraint on a protocol_group binding" % where)
            else:
                if cb.get("constraint") != "opl_range":
                    f.add(0x03, "MISSING_SECTION",
                          "%s power.primary binding must carry constraint 'opl_range'"
                          % where)
                for k in ("cid_connector", "cid_group_name"):
                    if k in cb:
                        f.add(0x10, "CONSTRAINT_CONFLICT",
                              "%s carries %s on a power.primary binding; "
                              "power.primary is not inside a connector" % (where, k))

    aw = d.get("applies_when")
    if aw is not None:
        if not isinstance(aw, dict) or "field" not in aw or "equals" not in aw:
            f.add(0x03, "MISSING_SECTION",
                  "%s applies_when must carry both field and equals" % where)

    # Registry rules for subdivision identifiers.
    if fid.startswith(SUBDIV_PREFIX):
        if ftype != "enumeration":
            f.add(0x06, "TYPE_MISMATCH",
                  "%s is a link subdivision field but is not an enumeration" % where)
        if not isinstance(cb, dict) or cb.get("cid_object") != "protocol_group":
            f.add(0x03, "MISSING_SECTION",
                  "%s is a link subdivision field but carries no protocol_group "
                  "binding" % where)
        else:
            segs = fid[len(SUBDIV_PREFIX):].split(".")
            if len(segs) != 2:
                f.add(0x04, "UNKNOWN_FIELD_ID",
                      "%s must be ocp.link_subdivision.<connector>.<group_name>; both "
                      "segments are required, because a two-segment id collides as "
                      "soon as two connectors reuse a group name" % where)
            else:
                conn_seg, name_seg = segs
                want_conn = str(cb.get("cid_connector", "")).lower()
                if conn_seg != want_conn:
                    f.add(0x04, "UNKNOWN_FIELD_ID",
                          "%s connector segment is %r but the binding names %r; the "
                          "segment is the CID connector identifier lowercased"
                          % (where, conn_seg, cb.get("cid_connector")))
                if name_seg != cb.get("cid_group_name"):
                    f.add(0x04, "UNKNOWN_FIELD_ID",
                          "%s group segment is %r but the binding names %r"
                          % (where, name_seg, cb.get("cid_group_name")))
        for v in (d.get("values") or []):
            if isinstance(v, dict) and mode_segments(v.get("value")) is None:
                f.add(0x09, "INVALID_ENUM_VALUE",
                      "%s declares %r, which is not a well-formed subdivision mode"
                      % (where, v.get("value")))

    if fid in POWER_REGISTRY and not isinstance(cb, dict):
        f.add(0x03, "MISSING_SECTION",
              "%s is a registry power field and must carry a power.primary binding"
              % where)

    return fid


def check_scdd(scdd, f):
    """Structure-only Definition checks. Returns {id: descriptor}."""
    md = scdd.get("metadata")
    if not isinstance(md, dict):
        f.add(0x03, "MISSING_SECTION", "oac_scdd.metadata is absent")
    else:
        if md.get("oac_scd_spec_revision") not in SPEC_REVISIONS:
            f.add(0x0C, "UNSUPPORTED_SPEC_REVISION",
                  "metadata.oac_scd_spec_revision is %r; recognized revisions are %s"
                  % (md.get("oac_scd_spec_revision"), sorted(SPEC_REVISIONS)))
        if "oac_base_spec_revision" not in md:
            f.add(0x03, "MISSING_SECTION",
                  "metadata.oac_base_spec_revision is required")
        if "definition_revision" in md:
            dr = md.get("definition_revision")
            if not _is_int(dr) or dr < 1:
                f.add(0x06, "TYPE_MISMATCH",
                      "metadata.definition_revision is %r; the field is optional, but "
                      "where it is declared it is an integer >= 1" % (dr,))
        for key in sorted(set(md) - SCDD_METADATA_KEYS - {"__duplicate_keys__"}):
            f.add(0x04, "UNKNOWN_FIELD_ID",
                  "metadata.%s is not a key Specification Table 7.2-1 defines; the "
                  "table closes the set, and vendor metadata belongs in a "
                  "'pen.<IANA PEN>.' prefixed top-level key" % key)

    fields = scdd.get("fields")
    if not isinstance(fields, list) or not fields:
        f.add(0x03, "MISSING_SECTION",
              "oac_scdd.fields must be a non-empty array")
        return {}

    declared = {}
    for i, d in enumerate(fields):
        if not isinstance(d, dict):
            f.add(0x01, "MALFORMED_JSON", "fields[%d] is not an object" % i)
            continue
        fid = check_descriptor(d, i, f, declared)
        if fid is not None and fid not in declared:
            declared[fid] = d

    for fid, d in declared.items():
        aw = d.get("applies_when")
        if not isinstance(aw, dict):
            continue
        governing = aw.get("field")
        if governing not in declared:
            f.add(0x04, "UNKNOWN_FIELD_ID",
                  "field %s has applies_when.field %r, which is not declared in this "
                  "Definition" % (fid, governing))
        elif "applies_when" in declared[governing]:
            f.add(0x07, "OUT_OF_RANGE",
                  "field %s is gated on %s, which is itself gated; a governing field "
                  "shall not carry applies_when, because the predicate is evaluated "
                  "against the value the OAC holds and a chain makes that value depend "
                  "on a second predicate. See Specification Section 7.9"
                  % (fid, governing))
        elif "equals" in aw and not _type_matches(
                declared[governing].get("type"), aw["equals"]):
            # Section 7.5 forbids type coercion, and Table 7.9-1 extends that to
            # the predicate. Without this the comparison below is a bare Python
            # `==`, under which True equals 1 and False equals 0, so a boolean
            # predicate against an integer governing field would silently open
            # or shut the gate and flip the reported acceptance state.
            f.add(0x06, "TYPE_MISMATCH",
                  "field %s declares applies_when.equals as %r, but its governing "
                  "field %s is of type %r; the predicate shall be of the governing "
                  "field's declared type. See Specification Section 7.9"
                  % (fid, aw["equals"], governing, declared[governing].get("type")))

    for key in ("__duplicate_keys__",):
        if key in scdd.get("metadata", {}) or key in scdd:
            f.add(0x05, "DUPLICATE_KEY", "the Definition contains duplicate JSON keys")
            break

    return declared


def check_bindings(declared, cid, profiles, f):
    """Resolve every cid_binding against a v0.9 CID."""
    index, unresolved = cid_group_index(cid, profiles, f)
    primary = cid.get("power", {}).get("primary", {})

    for fid, d in sorted(declared.items()):
        cb = d.get("cid_binding")
        if not isinstance(cb, dict):
            continue

        if cb.get("cid_object") == "protocol_group":
            key = (cb.get("cid_connector"), cb.get("cid_group_name"))
            grp = index.get(key)
            if grp is None and key[0] in unresolved:
                f.add(0x10, "CONSTRAINT_CONFLICT",
                      "field %s binds into connector %s, whose protocol groups come "
                      "from profile %r; supply --profiles pointing at the directory "
                      "holding it, or this binding cannot be checked"
                      % (fid, key[0], unresolved[key[0]]))
                continue
            if grp is None:
                f.add(0x04, "UNKNOWN_FIELD_ID",
                      "field %s binds to connector %r group %r, which the CID does not "
                      "declare; resolving either half alone is not sufficient"
                      % (fid, key[0], key[1]))
                continue
            total = grp.get("total_lanes")
            if _is_int(total):
                for v in (d.get("values") or []):
                    segs = mode_segments(v.get("value")) if isinstance(v, dict) else None
                    if segs is not None and sum(segs) != total:
                        f.add(0x10, "CONSTRAINT_CONFLICT",
                              "field %s declares mode %r summing to %d lanes, but CID "
                              "%s group %s declares total_lanes %d"
                              % (fid, v.get("value"), sum(segs), key[0], key[1], total))
            if "link_subdivision" in grp:
                f.add(0x10, "CONSTRAINT_CONFLICT",
                      "CID %s group %s carries link_subdivision; the mode menu "
                      "belongs in the Definition" % (key[0], key[1]))

        elif cb.get("cid_object") == "power.primary":
            spec = POWER_REGISTRY.get(fid)
            if spec is None:
                continue
            lo_key, hi_key, def_key = spec
            for key, declared_key in ((lo_key, "min"), (hi_key, "max")):
                if key not in primary:
                    f.add(0x10, "CONSTRAINT_CONFLICT",
                          "field %s requires CID power.primary.%s, which is not declared"
                          % (fid, key))
                elif d.get(declared_key) != primary[key]:
                    f.add(0x07, "OUT_OF_RANGE",
                          "field %s declares %s %r but CID power.primary.%s is %r"
                          % (fid, declared_key, d.get(declared_key), key, primary[key]))
            if def_key and def_key in primary and d.get("default") != primary[def_key]:
                f.add(0x07, "OUT_OF_RANGE",
                      "field %s declares default %r but Specification Section 10 fixes "
                      "its default at CID power.primary.%s (%r)"
                      % (fid, d.get("default"), def_key, primary[def_key]))


def check_value(fid, d, value, f):
    ftype = d.get("type")
    if ftype == "integer":
        if not _is_int(value):
            f.add(0x06, "TYPE_MISMATCH",
                  "%s is %r; the Definition declares type integer and no coercion is "
                  "permitted" % (fid, value))
            return
        if d.get("sentinel_default") and value == d.get("default"):
            f.add(0x0A, "SENTINEL_ASSIGNED",
                  "%s assigns the sentinel value %r; the sentinel is a state the "
                  "OAC may hold, not a value the upstream management controller may choose"
                  % (fid, value))
            return
        if "min" in d and "max" in d and not d["min"] <= value <= d["max"]:
            f.add(0x07, "OUT_OF_RANGE",
                  "%s is %r; the Definition declares [%r, %r]"
                  % (fid, value, d["min"], d["max"]))
    elif ftype == "boolean":
        if not isinstance(value, bool):
            f.add(0x06, "TYPE_MISMATCH",
                  "%s is %r; the Definition declares type boolean" % (fid, value))
    elif ftype == "enumeration":
        literals = [v.get("value") for v in (d.get("values") or [])
                    if isinstance(v, dict)]
        if value not in literals:
            f.add(0x09, "INVALID_ENUM_VALUE",
                  "%s is %r; the Definition declares %s. Matching is by value and "
                  "case-sensitive, never by array position" % (fid, value, literals))


def check_scda(scda, declared, scdd, f):
    md = scda.get("metadata")
    if not isinstance(md, dict):
        f.add(0x03, "MISSING_SECTION", "oac_scda.metadata is absent")
    else:
        if md.get("oac_scd_spec_revision") not in SPEC_REVISIONS:
            f.add(0x0C, "UNSUPPORTED_SPEC_REVISION",
                  "metadata.oac_scd_spec_revision is %r; recognized revisions are %s"
                  % (md.get("oac_scd_spec_revision"), sorted(SPEC_REVISIONS)))
        if "definition_revision" in md:
            got = md.get("definition_revision")
            if not _is_int(got) or got < 1:
                f.add(0x06, "TYPE_MISMATCH",
                      "metadata.definition_revision is %r; the field is optional, but "
                      "where it is declared it is an integer >= 1" % (got,))
        # Deliberately no comparison against the Definition. The echo is
        # informational per Specification Section 6.4 and a mismatch is not a
        # rejection, so this tool emits no finding for one.
        for key in sorted(set(md) - SCDA_METADATA_KEYS - {"__duplicate_keys__"}):
            f.add(0x04, "UNKNOWN_FIELD_ID",
                  "metadata.%s is not a key Specification Table 9.2-1 defines" % key)

    assignments = scda.get("assignments")
    if not isinstance(assignments, dict):
        f.add(0x03, "MISSING_SECTION",
              "oac_scda.assignments must be an object; it may be empty, but it must "
              "be present")
        return

    for dup in assignments.pop("__duplicate_keys__", []):
        f.add(0x05, "DUPLICATE_KEY",
              "%s appears more than once; ECMA-404 leaves duplicate resolution "
              "undefined, so it is rejected rather than silently resolved" % dup)

    for fid, value in assignments.items():
        d = declared.get(fid)
        if d is None:
            f.add(0x04, "UNKNOWN_FIELD_ID",
                  "%s matches no field declared in the Definition; a controller that "
                  "does not recognize a field omits it rather than inventing it" % fid)
            continue
        if value is None:
            f.add(0x0B, "NULL_VALUE",
                  "%s is null; absence and null are not equivalent" % fid)
            continue
        check_value(fid, d, value, f)

    check_power_relations(assignments, declared, f)


def check_power_relations(assignments, declared, f):
    """Specification Section 11.3.1 check 8. The two relations hold over the
    values the OAC will operate on, so a field omitted from the Assignment is
    compared at the default it falls back to -- Section 10.4 states that
    explicitly for the minimum, and the same reading governs the maximum."""

    def effective(fid):
        d = declared.get(fid)
        if d is None:
            return None
        v = assignments.get(fid, d.get("default"))
        return v if _is_int(v) else None

    def where(fid):
        return "assigned" if fid in assignments else "defaulted"

    budget = effective("ocp.max_power_w")
    pmax = effective("ocp.initial_power_max_w")
    pmin = effective("ocp.initial_power_min_w")

    if budget is not None and pmax is not None and pmax > budget:
        f.add(0x10, "CONSTRAINT_CONFLICT",
              "ocp.initial_power_max_w is %d W (%s) but ocp.max_power_w is %d W "
              "(%s); the set point shall not exceed the platform's budget, per "
              "Specification Section 10.3"
              % (pmax, where("ocp.initial_power_max_w"),
                 budget, where("ocp.max_power_w")))
    if pmin is not None and pmax is not None and pmin > pmax:
        f.add(0x10, "CONSTRAINT_CONFLICT",
              "ocp.initial_power_min_w is %d W (%s) but ocp.initial_power_max_w is "
              "%d W (%s); the floor shall not exceed the ceiling, per Specification "
              "Section 10.4"
              % (pmin, where("ocp.initial_power_min_w"),
                 pmax, where("ocp.initial_power_max_w")))


def check_size(doc, label, section, f):
    """Specification Section 13. The limit is measured on the minified byte
    sequence as transferred, not on the indented source file, so the document is
    re-serialized with separators carrying no whitespace before it is measured."""
    try:
        minified = json.dumps(doc, separators=(",", ":"),
                              ensure_ascii=False).encode("utf-8")
    except (TypeError, ValueError):
        return
    if len(minified) > MAX_TRANSFERRED_BYTES:
        f.add(0x0E, "SIZE_EXCEEDED",
              "the %s minifies to %d bytes; Specification Section %s sets the "
              "transferred limit at %d bytes (64 KB)"
              % (label, len(minified), section, MAX_TRANSFERRED_BYTES))


def check_schema_key(doc, expected, label, f):
    """The root $schema declaration, required in every instance since the 2026-12-16 revision.

    This is a string comparison and nothing more. The tool neither fetches the
    schema nor validates against it -- that is a separate step with a Draft
    2020-12 validator, and keeping the two apart is deliberate, since a tool
    that silently reached the network would behave differently on a build
    machine than on a bench. What the comparison buys is that a document
    written for another revision cannot be checked against this one's rules
    without saying so.
    """
    if not isinstance(doc, dict):
        return
    got = doc.get("$schema")
    if got is None:
        f.add(0x03, "MISSING_SECTION",
              "the %s declares no root '$schema'; it is required as of "
              "the 2026-12-16 revision and shall be %r" % (label, expected))
    elif got != expected:
        f.add(0x0C, "UNSUPPORTED_SPEC_REVISION",
              "the %s declares $schema %r; this tool implements %r"
              % (label, got, expected))


def check_against_schema(doc, schema_path, label):
    """Validate one document against its Draft 2020-12 schema, from disk.

    Returns a list of (json_path, message) pairs, empty when the document is
    well formed. Raising rather than returning on a missing or unreadable
    schema is deliberate: --schema was asked for explicitly, and a layer that
    quietly did nothing when it could not find its schema would report a clean
    run on a document nobody had checked.

    The pairs carry no numeric code. The codes elsewhere in this tool are the
    remains of the rejection code table the specification withdrew at revision
    7, and a schema violation never had one; printing these findings without a
    code is the honest rendering, and the output marks the column accordingly.
    """
    import jsonschema

    with open(schema_path, encoding="utf-8") as fh:
        schema = json.load(fh)
    jsonschema.Draft202012Validator.check_schema(schema)

    out = []
    for err in sorted(jsonschema.Draft202012Validator(schema).iter_errors(doc),
                      key=lambda e: list(e.absolute_path)):
        path = "$"
        for part in err.absolute_path:
            path += "[%d]" % part if isinstance(part, int) else "." + str(part)
        out.append((path, err.message))
    return out


def schema_layer(scdd_doc, scda_doc, scdd_schema, scda_schema):
    """Run the schema layer over whichever documents were supplied."""
    rows = []
    for doc, schema_path, label in (
            (scdd_doc, scdd_schema, "Definition"),
            (scda_doc, scda_schema, "Assignment")):
        if doc is None:
            continue
        for path, message in check_against_schema(doc, schema_path, label):
            rows.append((label, path, message))
    return rows


def validate(scdd_doc, scda_doc, cid_doc, profiles):
    f = Findings()

    scdd = scdd_doc.get("oac_scdd") if isinstance(scdd_doc, dict) else None
    if not isinstance(scdd, dict):
        f.add(0x02, "WRONG_ROOT_KEY", "Definition root key 'oac_scdd' is absent")
        return f

    check_schema_key(scdd_doc, SCDD_SCHEMA_URI, "Definition", f)
    find_nulls(scdd, f, "oac_scdd", 0x0B, "NULL_VALUE")
    check_size(scdd_doc, "Definition", "13.1", f)
    declared = check_scdd(scdd, f)

    if cid_doc is not None:
        cid = cid_doc.get("oac_cid")
        if not isinstance(cid, dict):
            f.add(0x01, "MALFORMED_JSON", "CID root key 'oac_cid' is absent")
        else:
            check_bindings(declared, cid, profiles, f)

    if scda_doc is not None:
        scda = scda_doc.get("oac_scda") if isinstance(scda_doc, dict) else None
        if not isinstance(scda, dict):
            f.add(0x02, "WRONG_ROOT_KEY", "Assignment root key 'oac_scda' is absent")
        else:
            check_schema_key(scda_doc, SCDA_SCHEMA_URI, "Assignment", f)
            check_size(scda_doc, "Assignment", "13.2", f)
            check_scda(scda, declared, scdd, f)

    return f


# ---------------------------------------------------------------------------

def defaulted_required_fields(scdd_doc, scda_doc):
    """Field ids the Definition marks `required` that the Assignment omits.

    These are the fields that make the difference between State Set 15 state 1
    and state 4 per Specification Section 11.4. A `required` field whose
    applies_when predicate is not satisfied by the Assignment is not counted:
    it is not in effect, so defaulting it deprives the OAC of nothing.
    """
    scdd = (scdd_doc or {}).get("oac_scdd")
    scda = (scda_doc or {}).get("oac_scda")
    if not isinstance(scdd, dict) or not isinstance(scda, dict):
        return []
    assignments = scda.get("assignments")
    if not isinstance(assignments, dict):
        return []

    missing = []
    for d in scdd.get("fields") or []:
        if not isinstance(d, dict) or d.get("response") != "required":
            continue
        fid = d.get("id")
        if not isinstance(fid, str) or fid in assignments:
            continue
        aw = d.get("applies_when")
        if isinstance(aw, dict) and "field" in aw and "equals" in aw:
            governing = aw["field"]
            in_force = assignments.get(governing, _declared_default(scdd, governing))
            # Strict comparison: a bare == would make True equal 1 and False
            # equal 0, opening or shutting the gate on a type mismatch that
            # Section 7.5 forbids. check_descriptor reports the mismatch; here
            # the predicate simply does not match, so the field is not in effect.
            if type(in_force) is not type(aw["equals"]) or in_force != aw["equals"]:
                continue
        missing.append(fid)
    return missing


def _declared_default(scdd, fid):
    for d in scdd.get("fields") or []:
        if isinstance(d, dict) and d.get("id") == fid:
            return d.get("default")
    return None


def _load(path, dup_aware=False):
    with open(path) as fh:
        if dup_aware:
            return json.load(fh, object_pairs_hook=_dup_key_hook)
        return json.load(fh)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scdd", required=True, help="SCD Definition JSON document")
    ap.add_argument("--scda", default=None, help="SCD Assignment JSON document")
    ap.add_argument("--cid", default=None, help="path to the CID JSON document")
    ap.add_argument("--profiles", default=None,
                    help="directory of OCP-ratified OAC-PROF-*.json connector profiles")
    ap.add_argument("--schema", action="store_true",
                    help="additionally validate each document against its "
                         "Draft 2020-12 JSON Schema, loaded from disk. Off by "
                         "default; the semantic checks are unchanged either way.")
    ap.add_argument("--scdd-schema", default=SCDD_SCHEMA_PATH,
                    help="SCD Definition schema used by --schema "
                         "(default: %s)" % os.path.basename(SCDD_SCHEMA_PATH))
    ap.add_argument("--scda-schema", default=SCDA_SCHEMA_PATH,
                    help="SCD Assignment schema used by --schema "
                         "(default: %s)" % os.path.basename(SCDA_SCHEMA_PATH))
    args = ap.parse_args()

    try:
        scdd_doc = _load(args.scdd, dup_aware=True)
        scda_doc = _load(args.scda, dup_aware=True) if args.scda else None
        cid_doc = _load(args.cid) if args.cid else None
    except (OSError, ValueError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2

    # The schema layer runs first so that a structural defect is reported even
    # when it also trips a semantic check, and so that a document too malformed
    # for the semantic checks to say anything useful about still gets a precise
    # diagnosis. A missing dependency or unreadable schema exits 2, the usage
    # and environment code -- not 3, which this tool already spends on
    # Acceptance State 4.
    schema_rows = []
    if args.schema:
        try:
            schema_rows = schema_layer(scdd_doc, scda_doc,
                                       args.scdd_schema, args.scda_schema)
        except ImportError:
            print("error: --schema requires the 'jsonschema' package. Install "
                  "it with: python -m pip install jsonschema", file=sys.stderr)
            return 2
        except (OSError, ValueError) as exc:
            print("error: --schema could not load a schema: %s" % exc,
                  file=sys.stderr)
            return 2

    findings = validate(scdd_doc, scda_doc, cid_doc, load_profiles(args.profiles))
    label = os.path.basename(args.scda or args.scdd)

    if findings or schema_rows:
        print("REJECTED        %s" % label)
        for doc_label, path, message in schema_rows:
            print("  ----  %-32s %s: %s"
                  % ("SCHEMA (" + doc_label + ")", path, message))
        for code, name, detail in findings.items:
            print("  0x%02X  %-32s %s" % (code, name, detail))
        print("  SCDA Acceptance State: 2 (Invalid Configuration)")
        return 1

    print("ACCEPTED  0x00  %s" % label)
    if scda_doc is None:
        return 0

    missing = defaulted_required_fields(scdd_doc, scda_doc)
    if not missing:
        print("  SCDA Acceptance State: 1 (Valid Configuration) "
              "-- OAC_PWR_EN may be asserted")
        return 0

    print("  SCDA Acceptance State: 4 (Missing Configuration) "
          "-- OAC_PWR_EN shall NOT be asserted")
    for fid in missing:
        print("        required, defaulted: %s" % fid)
    print("  Specification Section 11.1 step 6: supply these fields and write a "
          "replacement Assignment while the OAC is still in O3.")
    return 3


if __name__ == "__main__":
    sys.exit(main())
