#!/usr/bin/env python3
"""
Self-test for validate-scd.py.

Three parts. The positive part asserts that every published example in
examples/ is accepted -- a validator that rejects the reference material is
wrong about the specification, not about the material. The negative part
mutates those examples in memory, one defect at a time, and asserts the
expected finding code comes back. A validator that accepts everything is
worth nothing, so the negative part is the load-bearing one.

The codes asserted below are validate-scd.py's own diagnostic vocabulary, not
the specification's. The specification carried a rejection code table until the
workstream withdrew it at revision 7 and left rejection reporting to the OAC
vendor; see validate-scd.py's module docstring. A failing assertion here means
the tool changed behavior, never that an OAC would report differently.

The third part covers the gap the first two cannot reach: an Assignment that
omits a field the Definition marks `required` is *not rejected*, so no finding
reports it, and it is nonetheless not a valid configuration and
not one the upstream management controller may energize the slot on. Those cases assert the SCDA
Acceptance State of Specification Section 11.4 rather than a finding code.

The case that matters most is NAME_REUSE_OK. Protocol group names are unique
within a connector, not across the document, so Example C declares a group
named pcie_primary on both CONN0 and CONN2. That is conformant. Under
per-connector scoping the expected implementation error is over-enforcement,
which means this case exists to fail loudly if anyone reintroduces a
document-wide uniqueness check.

Usage:
    python3 tools/test-validate-scd.py
Exit status is 0 when every case behaves as expected, 1 otherwise.
"""

import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EX = os.path.join(ROOT, "examples")

sys.path.insert(0, HERE)
import importlib.util

_spec = importlib.util.spec_from_file_location(
    "validate_scd", os.path.join(HERE, "validate-scd.py"))
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)


def load(path):
    with open(path) as fh:
        return json.load(fh)


def triple(letter):
    """Return the (cid, scdd, scda) documents for one example letter."""
    out = []
    for prefix in ("OAC-CID-0.9-Triple", "OAC-SCDD-0.9-Triple", "OAC-SCDA-0.9-Triple"):
        matches = [fn for fn in sorted(os.listdir(EX))
                   if fn.startswith(prefix + letter)]
        if len(matches) != 1:
            raise SystemExit("expected exactly one %s%s* file, found %s"
                             % (prefix, letter, matches))
        out.append(load(os.path.join(EX, matches[0])))
    return out


def codes(findings):
    return sorted({c for c, _, _ in findings.items})


class Report:
    def __init__(self):
        self.failures = 0
        self.total = 0

    def check(self, name, ok, detail=""):
        self.total += 1
        if ok:
            print("  pass  %s" % name)
        else:
            self.failures += 1
            print("  FAIL  %s%s" % (name, ("  -- " + detail) if detail else ""))

    def expect_accept(self, name, findings):
        self.check(name, not findings,
                   "expected acceptance, got %s"
                   % ["0x%02X %s" % (c, n) for c, n, _ in findings.items])

    def expect_code(self, name, findings, code):
        got = codes(findings)
        self.check(name, code in got,
                   "expected 0x%02X, got %s" % (code, ["0x%02X" % c for c in got]))

    def expect_not_code(self, name, findings, code):
        got = codes(findings)
        self.check(name, code not in got,
                   "0x%02X was reported and should not have been: %s"
                   % (code, [d for c, _, d in findings.items if c == code]))


def run_positive(rep):
    print("published examples")
    for letter in "ABC":
        cid, scdd, scda = triple(letter)
        rep.expect_accept("Triple %s, full" % letter,
                          V.validate(scdd, scda, cid, {}))
        rep.expect_accept("Triple %s, Definition alone" % letter,
                          V.validate(scdd, None, None, {}))


def field(scdd, fid):
    for d in scdd["oac_scdd"]["fields"]:
        if d["id"] == fid:
            return d
    raise KeyError(fid)


def dup_key(doc, opener, key):
    """Return doc re-parsed with key appearing twice in the object that opener
    introduces. A duplicate cannot be built by mutating a dict, so the document
    is serialized, the key injected textually, and the result parsed back
    through the validator's own object_pairs_hook -- the same path the CLI
    takes. The injected copy comes first, so the original value is the one that
    survives and DUPLICATE_KEY is the only defect present."""
    text = json.dumps(doc)
    if opener not in text:
        raise SystemExit("dup_key: %r not found in the serialized document" % opener)
    text = text.replace(opener, opener + json.dumps(key) + ": 0, ", 1)
    return json.loads(text, object_pairs_hook=V._dup_key_hook)


def run_negative(rep):
    print("negative cases")
    cidA, scddA, scdaA = triple("A")
    cidB, scddB, scdaB = triple("B")
    cidC, scddC, scdaC = triple("C")

    SUB0 = "ocp.link_subdivision.conn0.pcie_primary"

    # The case this suite exists for.
    rep.expect_not_code("NAME_REUSE_OK: cross-connector pcie_primary accepted",
                        V.validate(scddC, scdaC, cidC, {}), 0x10)

    # ... and the case it must still catch: the same name twice on one connector.
    cid = copy.deepcopy(cidC)
    for conn in cid["oac_cid"]["connectors"]:
        if conn.get("id") == "CONN0":
            groups = conn["high_speed_lanes"]
            groups = groups if isinstance(groups, list) else [groups]
            groups[1]["name"] = groups[0]["name"]
            conn["high_speed_lanes"] = groups
    rep.expect_code("within-connector duplicate group name",
                    V.validate(scddC, scdaC, cid, {}), 0x10)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.slot_id"] = 255
    rep.expect_code("assigning the sentinel",
                    V.validate(scddB, scda, cidB, {}), 0x0A)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.max_power_w"] = 9000
    rep.expect_code("assignment above declared max",
                    V.validate(scddB, scda, cidB, {}), 0x07)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.nonexistent_field"] = 1
    rep.expect_code("assignment to an undeclared field",
                    V.validate(scddB, scda, cidB, {}), 0x04)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.max_power_w"] = None
    rep.expect_code("null assignment",
                    V.validate(scddB, scda, cidB, {}), 0x0B)

    # Duplicate JSON keys, both documents. These two cases are re-parsed through
    # the validator's own object_pairs_hook rather than mutated in place, because
    # that is the only way to have a duplicate at all: json.load collapses them
    # silently, which is precisely the resolution Section 9.5 refuses to pick.
    rep.expect_code("duplicate key in the Assignment",
                    V.validate(scddB, dup_key(scdaB, '"assignments": {',
                                              next(iter(scdaB["oac_scda"]["assignments"]))),
                               cidB, {}), 0x05)

    rep.expect_code("duplicate key in the Definition metadata",
                    V.validate(dup_key(scddB, '"metadata": {', "oac_scd_spec_revision"),
                               None, None, {}), 0x05)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.max_power_w"] = "2000"
    rep.expect_code("string where an integer is declared",
                    V.validate(scddB, scda, cidB, {}), 0x06)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"][SUB0] = "x4x4x4x4x4"
    rep.expect_code("subdivision mode not in the enumeration",
                    V.validate(scddB, scda, cidB, {}), 0x09)

    # The echo is informational and a differing value is not a rejection, so
    # this case exists to fail loudly if the comparison is ever reintroduced.
    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["metadata"]["definition_revision"] = 99
    rep.expect_accept("ECHO_NOT_CHECKED: a differing definition_revision accepted",
                      V.validate(scddB, scda, cidB, {}))

    scda = copy.deepcopy(scdaB)
    del scda["oac_scda"]["metadata"]["definition_revision"]
    rep.expect_accept("Assignment omitting definition_revision entirely",
                      V.validate(scddB, scda, cidB, {}))

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["metadata"]["iana_pen"] = 32473
    rep.expect_code("Assignment metadata key outside Table 9.2-1",
                    V.validate(scddB, scda, cidB, {}), 0x04)

    # Cross-field power feasibility, Section 11.3.1 check 8. Both values below
    # sit inside their own declared min/max, so only the relation between them
    # is defective -- which is exactly what 0x10 is for.
    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.initial_power_max_w"] = 2200
    rep.expect_code("power set point above the assigned budget",
                    V.validate(scddB, scda, cidB, {}), 0x10)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["assignments"]["ocp.initial_power_min_w"] = 2000
    rep.expect_code("power floor above the power ceiling",
                    V.validate(scddB, scda, cidB, {}), 0x10)

    # ... and the defaulting case Section 10.4 calls out explicitly: the
    # Assignment names only the floor, and the ceiling it is compared against
    # is the one the omitted field fell back to.
    scda = copy.deepcopy(scdaB)
    del scda["oac_scda"]["assignments"]["ocp.initial_power_max_w"]
    scda["oac_scda"]["assignments"]["ocp.initial_power_min_w"] = 1500
    rep.expect_code("power floor above a defaulted ceiling",
                    V.validate(scddB, scda, cidB, {}), 0x10)

    scda = copy.deepcopy(scdaB)
    scda["oac_scda"]["metadata"]["oac_scd_spec_revision"] = "0.7"
    rep.expect_code("Assignment declares an unsupported oac_scd_spec_revision",
                    V.validate(scddB, scda, cidB, {}), 0x0C)

    scda = copy.deepcopy(scdaB)
    scda["oac_scd"] = scda.pop("oac_scda")
    rep.expect_code("Assignment with the wrong root key",
                    V.validate(scddB, scda, cidB, {}), 0x02)

    # Definition-side defects.
    scdd = copy.deepcopy(scddB)
    del field(scdd, "ocp.max_power_w")["default"]
    rep.expect_code("field descriptor with no default",
                    V.validate(scdd, None, None, {}), 0x03)

    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.slot_id")["sentinel_default"] = False
    rep.expect_code("out-of-range default not flagged as a sentinel",
                    V.validate(scdd, None, None, {}), 0x07)

    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.slot_id")["default"] = 7
    rep.expect_code("sentinel_default with an in-range default",
                    V.validate(scdd, None, None, {}), 0x07)

    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.slot_id")["response"] = "optional"
    rep.expect_code("sentinel_default on a field classified optional",
                    V.validate(scdd, None, None, {}), 0x07)

    scdd = copy.deepcopy(scddB)
    del field(scdd, "ocp.slot_id")["response"]
    rep.expect_code("sentinel_default on a field declaring no response",
                    V.validate(scdd, None, None, {}), 0x07)

    # The rule-3 check is conditioned on the sentinel flag, not on the response
    # class alone. initial_power_min_w is legitimately optional; flagging it
    # would mean the check had been widened into every optional field.
    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.initial_power_min_w")["sentinel_default"] = False
    rep.expect_not_code("an optional field explicitly not sentinel-defaulted",
                        V.validate(scdd, None, None, {}), 0x07)

    scdd = copy.deepcopy(scddB)
    scdd["oac_scdd"]["fields"].append(copy.deepcopy(field(scdd, "ocp.slot_id")))
    rep.expect_code("the same field id declared twice",
                    V.validate(scdd, None, None, {}), 0x05)

    scdd = copy.deepcopy(scddB)
    field(scdd, SUB0)["id"] = "ocp.link_subdivision.conn3.pcie_primary"
    rep.expect_code("subdivision id whose connector segment contradicts its binding",
                    V.validate(scdd, None, None, {}), 0x04)

    scdd = copy.deepcopy(scddB)
    del field(scdd, SUB0)["cid_binding"]["cid_group_name"]
    rep.expect_code("protocol_group binding missing cid_group_name",
                    V.validate(scdd, None, None, {}), 0x03)

    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.max_power_w")["cid_binding"]["cid_connector"] = "CONN0"
    rep.expect_code("power.primary binding carrying a connector",
                    V.validate(scdd, None, None, {}), 0x10)

    scdd = copy.deepcopy(scddB)
    field(scdd, "pen.32473.boot_source")["id"] = "acme.boot_source"
    rep.expect_code("field id outside the ocp. and pen. namespaces",
                    V.validate(scdd, None, None, {}), 0x04)

    # Section 7.4 reserves the ocp. prefix for fields Section 10 defines, so
    # an ocp. identifier outside that registry is undefined -- which covers the
    # identifiers withdrawn drafts used without needing a list of them.
    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.slot_id")["id"] = "ocp.slot_label"
    rep.expect_code("an ocp. identifier outside the Section 10 registry",
                    V.validate(scdd, None, None, {}), 0x04)

    scdd = copy.deepcopy(scddB)
    scdd["oac_scdd"]["metadata"]["iana_pen"] = 32473
    rep.expect_code("Definition metadata key outside Table 7.2-1",
                    V.validate(scdd, None, None, {}), 0x04)

    # The string type and the max_length key it bounded were retired together.
    scdd = copy.deepcopy(scddB)
    field(scdd, "pen.32473.boot_source")["type"] = "string"
    rep.expect_code("a descriptor declaring the retired string type",
                    V.validate(scdd, None, None, {}), 0x06)

    scdd = copy.deepcopy(scddB)
    field(scdd, "pen.32473.boot_source")["max_length"] = 32
    rep.expect_code("a descriptor declaring the retired max_length key",
                    V.validate(scdd, None, None, {}), 0x06)

    # Section 13.1. Padded with well-formed filler descriptors, so size is the
    # only thing wrong with the document.
    scdd = copy.deepcopy(scddB)
    filler = copy.deepcopy(field(scdd, "pen.32473.boot_source"))
    filler["description"] = "x" * 1000
    for i in range(100):
        one = copy.deepcopy(filler)
        one["id"] = "pen.32473.filler_%d" % i
        scdd["oac_scdd"]["fields"].append(one)
    rep.expect_code("a Definition exceeding the transferred size limit",
                    V.validate(scdd, None, None, {}), 0x0E)

    scdd = copy.deepcopy(scddB)
    field(scdd, "ocp.max_power_w")["min"] = 1
    rep.expect_code("declared min contradicting CID opl_emg_w",
                    V.validate(scdd, None, cidB, {}), 0x07)

    scdd = copy.deepcopy(scddB)
    field(scdd, SUB0)["values"].append(
        {"value": "x4x4x4", "description": "twelve lanes into a sixteen lane group"})
    rep.expect_code("subdivision mode whose lanes do not sum to total_lanes",
                    V.validate(scdd, None, cidB, {}), 0x10)

    scdd = copy.deepcopy(scddB)
    field(scdd, SUB0)["cid_binding"]["cid_group_name"] = "no_such_group"
    rep.expect_code("binding to a group the CID does not declare",
                    V.validate(scdd, None, cidB, {}), 0x04)

    scdd = copy.deepcopy(scddC)
    field(scdd, "pen.32473.stream_image_slot")["applies_when"]["field"] = "ocp.ghost"
    rep.expect_code("applies_when referencing an undeclared field",
                    V.validate(scdd, None, None, {}), 0x04)

    # A governing field may not itself be gated. Without this rule the value a
    # predicate is evaluated against would depend on a second predicate, which
    # is the expression language Section 7.9 was written to avoid, and it admits
    # cycles no evaluation order resolves. The same check catches a field gated
    # on itself.
    scdd = copy.deepcopy(scddC)
    field(scdd, "pen.32473.boot_source")["applies_when"] = {
        "field": "ocp.slot_id", "equals": 5}
    rep.expect_code("applies_when naming a field that is itself gated",
                    V.validate(scdd, None, None, {}), 0x07)

    # The predicate is subject to Section 7.5's prohibition on coercion exactly
    # as an assigned value is. Left unchecked, Python's == makes True equal 1,
    # so a boolean predicate against an integer governing field would silently
    # open or shut the gate and flip the reported acceptance state.
    scdd = copy.deepcopy(scddC)
    field(scdd, "pen.32473.stream_image_slot")["applies_when"] = {
        "field": "ocp.slot_id", "equals": True}
    rep.expect_code("applies_when.equals of the wrong type for its governing field",
                    V.validate(scdd, None, None, {}), 0x06)

    # Bounds that are not integers are reported rather than compared; a bare
    # comparison against a string bound raises instead of reporting.
    scdd = copy.deepcopy(scddA)
    field(scdd, "ocp.max_power_w")["min"] = "625"
    rep.expect_code("a descriptor declaring a non-integer bound",
                    V.validate(scdd, None, None, {}), 0x06)

    # An empty range. Every assignment is rejected and omission holds the field
    # at its default forever, so no controller could satisfy the Definition.
    # The mutation is applied to the sentinel-defaulted field on purpose: on any
    # other field an inverted range also puts the default outside it, so the
    # out-of-range-default check fires and this case would prove nothing about
    # the bounds check itself. A sentinel default is legitimately outside its
    # range, which leaves the min/max relation as the only remaining defect.
    scdd = copy.deepcopy(scddA)
    slot = field(scdd, "ocp.slot_id")
    slot["min"], slot["max"] = slot["max"], slot["min"]
    rep.expect_code("a descriptor declaring min above max",
                    V.validate(scdd, None, None, {}), 0x07)

    scdd = copy.deepcopy(scddA)
    scdd["oac_scdd"]["metadata"]["oac_scd_spec_revision"] = "0.7"
    rep.expect_code("Definition declaring an unsupported oac_scd_spec_revision",
                    V.validate(scdd, None, None, {}), 0x0C)

    # 2026-12-16 revision. The root $schema key is required in every instance, and
    # its value is pinned to a release tag. The three cases below are the ones
    # that matter: absent, naming the Draft 2020-12 dialect rather than the OAC
    # schema, and pointing at mutable main rather than the tag. The last is the
    # subtle one -- it reads as a correct URI and names a document that can
    # change under a card already in the field.
    scdd = copy.deepcopy(scddA)
    del scdd["$schema"]
    rep.expect_code("Definition carrying no root $schema",
                    V.validate(scdd, None, None, {}), 0x03)

    scdd = copy.deepcopy(scddA)
    scdd["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    rep.expect_code("Definition whose $schema names the dialect, not the schema",
                    V.validate(scdd, None, None, {}), 0x0C)

    scdd = copy.deepcopy(scddA)
    scdd["$schema"] = V.SCDD_SCHEMA_URI.replace("refs/tags/scd-v0.9", "main")
    rep.expect_code("Definition whose $schema points at mutable main",
                    V.validate(scdd, None, None, {}), 0x0C)

    scda = copy.deepcopy(scdaB)
    scda["$schema"] = V.SCDD_SCHEMA_URI
    rep.expect_code("Assignment declaring the Definition's schema",
                    V.validate(scddB, scda, cidB, {}), 0x0C)

    # 2026-12-16 rename. schema_version became oac_scd_spec_revision and
    # oac_spec_revision became oac_base_spec_revision. A document still
    # carrying an old name trips two rules at once, and the assertion below
    # names the one under test -- the key is not in Table 7.2-1 any more.
    scdd = copy.deepcopy(scddA)
    scdd["oac_scdd"]["metadata"]["schema_version"] = \
        scdd["oac_scdd"]["metadata"].pop("oac_scd_spec_revision")
    rep.expect_code("Definition carrying the retired schema_version key",
                    V.validate(scdd, None, None, {}), 0x04)

    scdd = copy.deepcopy(scddA)
    scdd["oac_scdd"]["metadata"]["oac_spec_revision"] = \
        scdd["oac_scdd"]["metadata"].pop("oac_base_spec_revision")
    rep.expect_code("Definition carrying the retired oac_spec_revision key",
                    V.validate(scdd, None, None, {}), 0x04)


def run_acceptance_state(rep):
    """Third half: the absence of a rejection is not a valid configuration.

    Finding codes cover what an OAC refuses. These cases cover what it does
    not refuse and still reports as State Set 15 state 4 -- the condition on
    which Section 11.1 step 6 forbids the controller to assert OAC_PWR_EN.
    Nothing here is a rejection, so run_negative cannot reach it.
    """
    print("\nSCDA acceptance state (Section 11.4)")
    cidC, scddC, scdaC = triple("C")

    for letter in "ABC":
        _, scdd, scda = triple(letter)
        rep.check("Triple %s reports state 1" % letter,
                  V.defaulted_required_fields(scdd, scda) == [],
                  "state 4 on %s" % V.defaulted_required_fields(scdd, scda))

    scda = copy.deepcopy(scdaC)
    dropped = scda["oac_scda"]["assignments"].pop(
        "ocp.link_subdivision.conn2.pcie_primary")
    rep.expect_accept("omitting a required field is still not rejected",
                      V.validate(scddC, scda, cidC, {}))
    rep.check("omitting a required field reports state 4",
              V.defaulted_required_fields(scddC, scda)
              == ["ocp.link_subdivision.conn2.pcie_primary"],
              "got %s" % V.defaulted_required_fields(scddC, scda))

    scda["oac_scda"]["assignments"]["ocp.link_subdivision.conn2.pcie_primary"] = dropped
    rep.check("restating the declared default satisfies the field",
              V.defaulted_required_fields(scddC, scda) == [],
              "got %s" % V.defaulted_required_fields(scddC, scda))

    scda = copy.deepcopy(scdaC)
    scda["oac_scda"]["assignments"] = {}
    rep.expect_accept("an empty Assignment is still not rejected",
                      V.validate(scddC, scda, cidC, {}))
    rep.check("an empty Assignment against required fields reports state 4",
              len(V.defaulted_required_fields(scddC, scda)) == 5,
              "got %s" % V.defaulted_required_fields(scddC, scda))

    # An inapplicable required field is not counted. stream_image_slot is
    # optional in the published Definition, so promote it for this case: while
    # boot_source is local_flash the predicate is unsatisfied and the field is
    # not in force, so defaulting it deprives the OAC of nothing.
    scdd = copy.deepcopy(scddC)
    field(scdd, "pen.32473.stream_image_slot")["response"] = "required"
    rep.check("a required field whose applies_when is unsatisfied is not counted",
              "pen.32473.stream_image_slot"
              not in V.defaulted_required_fields(scdd, scdaC),
              "got %s" % V.defaulted_required_fields(scdd, scdaC))

    scda = copy.deepcopy(scdaC)
    scda["oac_scda"]["assignments"]["pen.32473.boot_source"] = "stream"
    rep.check("the same field is counted once its predicate is satisfied",
              "pen.32473.stream_image_slot"
              in V.defaulted_required_fields(scdd, scda),
              "got %s" % V.defaulted_required_fields(scdd, scda))

    # Sentinels under a gate. Be clear about what these can and cannot prove:
    # `defaulted_required_fields` carries no sentinel logic at all, because
    # Section 7.6 rule 3 makes "holds a sentinel" and "is a defaulted `required`
    # field" the same condition, and a Definition that breaks that pairing is
    # rejected 0x07 before any state is computed. The tool therefore needs no
    # implementation of the Section 11.4 floor. These cases are non-regression
    # guards for that reasoning rather than tests of sentinel-specific code:
    # they fail if anyone later special-cases a sentinel in either direction.
    scdd = copy.deepcopy(scddC)
    gated = field(scdd, "pen.32473.stream_image_slot")
    gated["response"] = "required"
    gated["default"] = 255
    gated["sentinel_default"] = True

    # Reachability. Rule 4 forbids the controller to assign the sentinel, so if
    # a gated sentinel were counted while its predicate is unsatisfied, no
    # conformant Assignment could ever reach state 1 and the slot could never be
    # energized. Section 7.9 is what prevents that deadlock: the field is not in
    # effect, so it is counted toward neither state.
    rep.expect_accept("a gated sentinel-defaulted required field is conformant",
                      V.validate(scdd, scdaC, cidC, {}))
    rep.check("and a conformant Assignment still reaches state 1 under it",
              V.defaulted_required_fields(scdd, scdaC) == [],
              "got %s" % V.defaulted_required_fields(scdd, scdaC))

    # The other half. Once the predicate is satisfied the field is in effect and
    # a held sentinel is exactly what state 4 exists to report; being a sentinel
    # does not excuse the omission, it is what makes it serious.
    scda = copy.deepcopy(scdaC)
    scda["oac_scda"]["assignments"]["pen.32473.boot_source"] = "stream"
    rep.check("a held sentinel in effect is counted toward state 4",
              V.defaulted_required_fields(scdd, scda)
              == ["pen.32473.stream_image_slot"],
              "got %s" % V.defaulted_required_fields(scdd, scda))


def run_schema_layer(rep):
    """The --schema layer, which is off by default.

    Two things need asserting. That it accepts the published examples, which is
    the same bar the semantic half is held to. And that it is complementary
    rather than redundant: the case that earns the flag its keep is a defect
    only one layer can see, in each direction. A structural defect the semantic
    checks are silent about proves the layer adds reach; a semantic defect the
    schema is silent about proves it is not a replacement.
    """
    print("\nJSON Schema layer (--schema)")

    try:
        import jsonschema  # noqa: F401
    except ImportError:
        rep.check("jsonschema is available", False,
                  "install it to exercise the --schema layer")
        return

    for name, path in (("Definition", V.SCDD_SCHEMA_PATH),
                       ("Assignment", V.SCDA_SCHEMA_PATH)):
        rep.check("the default %s schema path resolves" % name,
                  os.path.isfile(path), path)

    for letter in "ABC":
        cid, scdd, scda = triple(letter)
        rows = V.schema_layer(scdd, scda, V.SCDD_SCHEMA_PATH, V.SCDA_SCHEMA_PATH)
        rep.check("Triple %s validates against both schemas" % letter,
                  not rows, "got %s" % rows)

        rep.check("Triple %s Definition validates on its own" % letter,
                  not V.schema_layer(scdd, None, V.SCDD_SCHEMA_PATH,
                                     V.SCDA_SCHEMA_PATH))

    _, scdd, scda = triple("A")

    # Reach the semantic layer does not have. An unrecognized key at the root
    # of oac_scdd is closed off by unevaluatedProperties and is exactly the
    # misspelling a schema exists to catch; the semantic checks walk the keys
    # they know and never notice it.
    d = copy.deepcopy(scdd)
    d["oac_scdd"]["typpo_field"] = "oops"
    rep.check("an unrecognized root key is caught by the schema layer",
              bool(V.schema_layer(d, None, V.SCDD_SCHEMA_PATH,
                                  V.SCDA_SCHEMA_PATH)))
    rep.expect_accept("  and is invisible to the semantic layer, as expected",
                      V.validate(d, None, None, {}))

    # Reach the schema does not have. A sentinel assigned by the controller is
    # a well-formed integer in a well-formed object; only Section 7.9 rule 4
    # makes it a defect.
    d = copy.deepcopy(scda)
    semantic_only = None
    for fid, value in list(d["oac_scda"]["assignments"].items()):
        declared = V._declared_default(scdd["oac_scdd"], fid)
        if declared is not None:
            d["oac_scda"]["assignments"][fid] = declared
            semantic_only = fid
            break
    if semantic_only:
        rep.check("a defect only the semantic layer sees is invisible to the "
                  "schema",
                  not V.schema_layer(None, d, V.SCDD_SCHEMA_PATH,
                                     V.SCDA_SCHEMA_PATH))

    # Both layers speak to a missing $schema, and they should: the semantic
    # check names the revision it implements, the schema check names the
    # keyword. Neither is redundant with the other.
    d = copy.deepcopy(scdd)
    del d["$schema"]
    rep.expect_code("a missing $schema is reported by the semantic layer",
                    V.validate(d, None, None, {}), 0x03)
    rep.check("  and by the schema layer too",
              bool(V.schema_layer(d, None, V.SCDD_SCHEMA_PATH,
                                  V.SCDA_SCHEMA_PATH)))


def main():
    rep = Report()
    run_positive(rep)
    run_negative(rep)
    run_acceptance_state(rep)
    run_schema_layer(rep)
    print("\n%d/%d cases behaved as expected" % (rep.total - rep.failures, rep.total))
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
