#!/usr/bin/env python3
"""
Self-test for validate-cid.py.

Four parts.

The positive part asserts that every published CID, template and connector
profile is accepted with no ERROR and no WARNING. A validator that rejects the
reference material is wrong about the specification, not about the material.
As of 2026-12-17 that holds for the whole tree: the two signal-naming
disagreements that used to live in the x4x4x4x4 profile and the
mixed-definition example were fixed by hand and nothing has replaced them.

The negative part mutates those documents in memory, one defect at a time, and
asserts the expected finding comes back. A validator that accepts everything is
worth nothing, so this part is the load-bearing one. Two of its cases --
ACTIVE_LOW_WITHOUT_SUFFIX and ACTIVE_HIGH_WITH_SUFFIX -- reconstruct the exact
defects that were just fixed, so the checks that found them stay honest after
the material stopped exercising them.

The third part asserts what must *not* be reported. The specification is read
narrowly on purpose in several places and the expected implementation error is
over-enforcement, so these cases exist to fail loudly if anyone tightens them.
The one that matters most is MINIMUM_LANES_ABSENT_IS_SILENT: Table 7.4.3-1
states that a group omitting minimum_lanes operates at whatever the host
negotiates down to the protocol minimum, which makes absence conformant and
complete. Warning on it would train authors to add a field they do not need.

The fourth part tests the Section 7.3.2 excursion envelope arithmetic directly,
at and around both breakpoints. The envelope is piecewise and the single
likeliest implementation error -- evaluating the logarithmic branch across the
whole domain -- is wrong in the permissive direction below 100 us, which is
precisely where it would let a non-conformant card through.

Findings are asserted by name. validate-cid.py deliberately has no numeric code
vocabulary; see its module docstring for why.

Usage:
    python3 tools/test-validate-cid.py
Exit status is 0 when every case behaves as expected, 1 otherwise.
"""

import copy
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXAMPLES = os.path.join(ROOT, "examples", "v0.9")
TEMPLATES = os.path.join(ROOT, "templates", "v0.9")
PROFILES = os.path.join(ROOT, "profiles")

_spec = importlib.util.spec_from_file_location(
    "validate_cid", os.path.join(HERE, "validate-cid.py"))
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)

SCHEMAS = {
    "cid": json.load(open(os.path.join(ROOT, "OAC-CID-v0.9.schema.json"),
                          encoding="utf-8")),
    "profile": json.load(open(os.path.join(ROOT,
                                           "OAC-ConnectorProfile-v0.9.schema.json"),
                              encoding="utf-8")),
}
PROFILE_INDEX = V.load_profiles(PROFILES)


def run(doc, profiles=PROFILE_INDEX, schema=True):
    findings, _ = V.validate_document("<memory>", doc, SCHEMAS, profiles, schema)
    return findings


def names(findings, severity=None):
    return sorted({n for s, n, _, _ in findings.items
                   if severity is None or s == severity})


def jsons(directory):
    return [os.path.join(directory, fn) for fn in sorted(os.listdir(directory))
            if fn.endswith(".json")]


def example(stem):
    for path in jsons(EXAMPLES):
        if stem in os.path.basename(path):
            return V.load_document(path)
    raise SystemExit("no example matching %r" % stem)


def template():
    """The mutation base for the structural cases.

    OAC-CID-TEMPLATE.json is used rather than one of the examples because it is
    the only published CID that carries all three at once: an excursion table,
    three connectors, and a connector_profile reference. Most of the examples
    declare CONN0 alone, which leaves the connector-ordering and duplicate-id
    cases nothing to reorder.
    """
    return V.load_document(os.path.join(TEMPLATES, "OAC-CID-TEMPLATE.json"))


def profile(stem):
    for path in jsons(PROFILES):
        base = os.path.basename(path)
        if stem in base and "minified" not in base:
            return V.load_document(path)
    raise SystemExit("no profile matching %r" % stem)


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

    def expect_clean(self, name, findings):
        bad = names(findings, V.ERROR) + names(findings, V.WARNING)
        self.check(name, not bad, "expected no ERROR or WARNING, got %s" % bad)

    def expect(self, name, findings, finding, severity=V.ERROR):
        got = names(findings, severity)
        self.check(name, finding in got,
                   "expected %s %s, got %s" % (severity, finding, got or "nothing"))

    def expect_absent(self, name, findings, finding):
        got = names(findings)
        self.check(name, finding not in got,
                   "%s was reported and should not have been: %s"
                   % (finding, [d for _, n, _, d in findings.items
                                if n == finding]))


# ---------------------------------------------------------------------------

def run_positive(rep):
    print("published documents")
    for path in jsons(EXAMPLES) + jsons(TEMPLATES) + jsons(PROFILES):
        rep.expect_clean(os.path.basename(path), run(V.load_document(path)))

    print("\nembedded profile fragments")
    emulator = os.path.join(os.path.dirname(ROOT), "tools", "interactive",
                            "oac-insertion-discovery-initialization-emulator",
                            "baseboards")
    found = 0
    for dirpath, _, filenames in os.walk(emulator):
        for fn in filenames:
            if not fn.endswith(".json"):
                continue
            doc = V.load_document(os.path.join(dirpath, fn))
            for frag in collect_fragments(doc):
                found += 1
                f = run({"oac_connector_profile": frag})
                rep.expect_clean("%s :: %s" % (fn, frag.get("profile_id")), f)
                rep.expect("  and is read as a fragment, not a bad document",
                           f, "EMBEDDED_FRAGMENT", V.NOTE)
    rep.check("all 8 embedded copies were located and checked", found == 8,
              "found %d" % found)


def collect_fragments(node):
    """Find every embedded oac_connector_profile, wherever it is nested.

    Walked rather than addressed by path: the profile_library location is an
    emulator convention, not a specification one, and hard-coding it is how the
    embedded copies drifted unnoticed twice before.
    """
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "oac_connector_profile" and isinstance(v, dict):
                out.append(v)
            else:
                out.extend(collect_fragments(v))
    elif isinstance(node, list):
        for v in node:
            out.extend(collect_fragments(v))
    return out


# ---------------------------------------------------------------------------

def run_negative(rep):
    print("\nstructure and key order")

    doc = template()
    cid = doc["oac_cid"]
    reordered = {k: cid[k] for k in ("power", "metadata", "connectors")}
    rep.expect("the three sections out of order",
               run({"$schema": doc["$schema"], "oac_cid": reordered}),
               "SECTION_ORDER")

    d = copy.deepcopy(doc)
    p = d["oac_cid"]["power"]
    d["oac_cid"]["power"] = {k: p[k] for k in reversed(list(p.keys()))}
    rep.expect("excursion before primary", run(d), "POWER_KEY_ORDER")

    d = copy.deepcopy(doc)
    c = d["oac_cid"]["connectors"][0]
    d["oac_cid"]["connectors"][0] = {k: c[k] for k in reversed(list(c.keys()))}
    rep.expect("connector fields out of order", run(d), "CONNECTOR_KEY_ORDER")

    d = copy.deepcopy(doc)
    e = d["oac_cid"]["power"]["excursion"][0]
    d["oac_cid"]["power"]["excursion"][0] = {"ratio_max": e["ratio_max"],
                                             "interval_us": e["interval_us"]}
    rep.expect("ratio_max before interval_us", run(d), "EXCURSION_KEY_ORDER")

    print("\nCONN0 and connector identity")

    d = copy.deepcopy(doc)
    d["oac_cid"]["connectors"] = d["oac_cid"]["connectors"][1:]
    rep.expect("CONN0 absent", run(d), "CONN0_ABSENT")

    d = copy.deepcopy(doc)
    d["oac_cid"]["connectors"][0]["populated"] = False
    rep.expect("CONN0 unpopulated", run(d), "CONN0_NOT_POPULATED")

    d = copy.deepcopy(doc)
    conns = d["oac_cid"]["connectors"]
    conns[0], conns[1] = conns[1], conns[0]
    rep.expect("CONN0 is not the first element", run(d), "CONN0_NOT_FIRST")

    d = copy.deepcopy(doc)
    d["oac_cid"]["connectors"][2]["id"] = d["oac_cid"]["connectors"][1]["id"]
    rep.expect("two connectors share an id", run(d), "CONNECTOR_ID_DUPLICATE")

    d = copy.deepcopy(doc)
    conns = d["oac_cid"]["connectors"]
    if len(conns) > 2:
        conns[1], conns[2] = conns[2], conns[1]
        rep.expect("connectors after CONN0 out of ascending order", run(d),
                   "CONNECTOR_ORDER", V.WARNING)

    print("\npower")

    d = copy.deepcopy(doc)
    primary = d["oac_cid"]["power"]["primary"]
    primary["opl_red_w"] = primary["opl_max_w"] + 1
    rep.expect("opl_red_w above opl_max_w", run(d), "OPL_ORDER")

    d = copy.deepcopy(doc)
    d["oac_cid"]["power"]["primary"]["opl_set_min_w"] = \
        d["oac_cid"]["power"]["primary"]["opl_max_w"] + 1
    rep.expect("opl_set_min_w above opl_max_w", run(d), "OPL_SET_MIN_ABOVE_MAX")

    d = copy.deepcopy(doc)
    d["oac_cid"]["power"]["primary"]["opl_set_min_w"] = 1
    rep.expect("opl_set_min_w below opl_emg_w", run(d), "OPL_SET_MIN_BELOW_EMG")

    d = copy.deepcopy(doc)
    d["oac_cid"]["power"]["primary"]["opl_max_w"] = 9000
    rep.expect("opl_max_w above the derived connector capacity", run(d),
               "OPL_MAX_ABOVE_CAPACITY", V.WARNING)

    print("\nexcursion envelope")

    d = copy.deepcopy(doc)
    d["oac_cid"]["power"]["excursion"][0]["ratio_max"] = 3.5
    rep.expect("ratio_max above the envelope at 10 us", run(d),
               "EXCURSION_ABOVE_ENVELOPE")

    d = copy.deepcopy(doc)
    exc = d["oac_cid"]["power"]["excursion"]
    exc[1]["interval_us"] = exc[0]["interval_us"]
    rep.expect("interval_us repeats", run(d), "EXCURSION_NOT_ASCENDING")

    d = copy.deepcopy(doc)
    exc = d["oac_cid"]["power"]["excursion"]
    exc[1]["ratio_max"] = exc[0]["ratio_max"] + 0.1
    rep.expect("ratio_max rises with interval_us", run(d),
               "EXCURSION_NOT_MONOTONIC")

    print("\nlanes, clocking and discrete signals")

    mixed = example("MixedDefinition")
    conn0 = mixed["oac_cid"]["connectors"][0]

    d = copy.deepcopy(mixed)
    groups = V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])
    g = copy.deepcopy(groups[0])
    d["oac_cid"]["connectors"][0]["high_speed_lanes"] = [groups[0], g]
    rep.expect("two protocol groups share a name", run(d),
               "GROUP_NAME_DUPLICATE")

    d = copy.deepcopy(mixed)
    g = V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])[0]
    g["minimum_lanes"] = g["total_lanes"] + 1
    rep.expect("minimum_lanes above total_lanes", run(d),
               "MINIMUM_LANES_EXCEEDS_TOTAL")

    d = copy.deepcopy(mixed)
    g = V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])[0]
    g["lanes"][0]["lane_index"] = g["total_lanes"] + 5
    rep.expect("lane_index beyond total_lanes-1", run(d),
               "LANE_INDEX_OUT_OF_RANGE")

    d = copy.deepcopy(mixed)
    g = V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])[0]
    g["lanes"].reverse()
    f = run(d)
    rep.check("lanes reversed reports an ordering defect",
              "LANE_ORDER_RX_AFTER_TX" in names(f, V.ERROR)
              or "LANE_ORDER_NOT_ASCENDING" in names(f, V.ERROR),
              "got %s" % names(f, V.ERROR))

    d = copy.deepcopy(mixed)
    g = V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])[0]
    g["lanes"].append(copy.deepcopy(g["lanes"][0]))
    rep.expect("a lane position is declared twice", run(d),
               "LANE_POSITION_DUPLICATE", V.WARNING)

    d = copy.deepcopy(mixed)
    clocking = d["oac_cid"]["connectors"][0].get("clocking")
    if clocking:
        clocking.append(copy.deepcopy(clocking[0]))
        rep.expect("two clocks share a clock_id", run(d), "CLOCK_ID_DUPLICATE")

        d = copy.deepcopy(mixed)
        d["oac_cid"]["connectors"][0]["clocking"][0]["associated_lanes"] = [99]
        rep.expect("associated_lanes names an undeclared lane", run(d),
                   "ASSOCIATED_LANE_UNKNOWN", V.WARNING)

    # The two defects fixed by hand in commit 472885c, rebuilt here so the
    # checks that caught them keep being exercised after the published
    # material stopped exercising them.
    d = copy.deepcopy(mixed)
    sig = d["oac_cid"]["connectors"][0]["discrete_signals"][0]
    sig["signal_name"] = sig["signal_name"].rstrip("#")
    rep.expect("ACTIVE_LOW without the '#' suffix (the old CLKREQ3 defect)",
               run(d), "ACTIVE_LOW_WITHOUT_SUFFIX")

    d = copy.deepcopy(mixed)
    for s in d["oac_cid"]["connectors"][0]["discrete_signals"]:
        if s["signal_name"] == "PERST#":
            s["active_level"] = "ACTIVE_HIGH"
    rep.expect("ACTIVE_HIGH on a '#'-suffixed name (the old PERST# defect)",
               run(d), "ACTIVE_HIGH_WITH_SUFFIX", V.WARNING)

    print("\nconnector profiles")

    prof = profile("Eth200G")

    d = copy.deepcopy(prof)
    d["oac_connector_profile"]["applicable_conns"] = ["CONN0", "CONN2"]
    rep.expect("applicable_conns mixes geometry classes", run(d),
               "APPLICABLE_CONNS_MIXED_GEOMETRY")

    d = copy.deepcopy(prof)
    d["oac_connector_profile"]["applicable_conns"] = ["CONN1-6", "CONN2"]
    rep.expect("the CONN1-6 shorthand combined with an individual token",
               run(d), "APPLICABLE_CONNS_SHORTHAND_COMBINED")

    d = copy.deepcopy(prof)
    d["oac_connector_profile"]["profile_id"] = "OAC-PROF-NOPE-v1"
    rep.expect("profile_id does not match the Section 8.3 grammar", run(d),
               "PROFILE_ID_GRAMMAR")

    d = copy.deepcopy(prof)
    d["oac_connector_profile"]["applicable_conns"] = ["CONN0"]
    rep.expect("the identifier's connector segment contradicts applicable_conns",
               run(d), "PROFILE_ID_CONN_MISMATCH")

    d = copy.deepcopy(prof)
    V.normalize_groups(d["oac_connector_profile"]["high_speed_lanes"])[0] \
        ["total_lanes"] = 8
    rep.expect("the identifier's lane count contradicts the declared group",
               run(d), "PROFILE_ID_GROUPS_DISAGREE", V.WARNING)

    print("\nprofile references from a CID")

    d = copy.deepcopy(doc)
    for conn in d["oac_cid"]["connectors"]:
        if "connector_profile" in conn:
            conn["connector_profile"] = "OAC-PROF-CONN0-PCIeGen7-x16-IN-v9"
            break
    rep.expect("a reference to a profile not in the directory", run(d),
               "PROFILE_UNRESOLVED")

    rep.expect_absent("and the same CID is silent when no directory is supplied",
                      run(d, profiles=None), "PROFILE_UNRESOLVED")

    d = copy.deepcopy(doc)
    conn1_6 = next((p for p in PROFILE_INDEX
                    if "CONN1-6" in PROFILE_INDEX[p][1].get("applicable_conns", [])
                    or PROFILE_INDEX[p][1].get("applicable_conns") == ["CONN2"]),
                   None)
    if conn1_6:
        d["oac_cid"]["connectors"][0]["connector_profile"] = conn1_6
        f = run(d)
        rep.expect("a CONN1-6 profile applied to CONN0", f,
                   "PROFILE_NOT_APPLICABLE")
        rep.expect("  and the Section 8.5 WORK IN PROGRESS prohibition is named",
                   f, "PROFILE_CONN1_6_ON_CONN0")

    d = copy.deepcopy(doc)
    d["oac_cid"]["metadata"]["oac_cid_spec_revision"] = "0.8"
    rep.expect("the CID and profile declare different spec revisions", run(d),
               "PROFILE_REVISION_MISMATCH", V.WARNING)

    print("\nencoding, nulls and the schema layer")

    d = copy.deepcopy(doc)
    d["oac_cid"]["power"]["primary"]["vendor_acme_note"] = None
    rep.expect("a null value", run(d), "NULL_VALUE")

    d = copy.deepcopy(doc)
    del d["$schema"]
    rep.expect("the root $schema is missing", run(d), "SCHEMA")

    d = copy.deepcopy(doc)
    d["oac_cid"]["metadata"]["schema_version"] = "0.9"
    rep.expect("the superseded key schema_version", run(d), "SCHEMA")

    d = copy.deepcopy(doc)
    d["oac_cid"]["metadata"]["oac_spec_revision"] = "0.9"
    rep.expect("the superseded key oac_spec_revision", run(d), "SCHEMA")

    d = copy.deepcopy(doc)
    d["oac_cid"]["connectors"][0]["is_conn0"] = True
    rep.expect("the superseded key is_conn0", run(d), "SCHEMA")

    d = copy.deepcopy(doc)
    d["oac_cid"]["vendor_ACME_thing"] = 1
    rep.expect("a vendor key whose name is not lowercase", run(d), "SCHEMA")

    rep.check("a duplicate key is refused at parse time",
              refuses_duplicate(doc), "the duplicate was silently resolved")

    rep.check("a UTF-8 BOM is refused at parse time", refuses_bom(),
              "the BOM was accepted")


def refuses_duplicate(doc):
    text = json.dumps(doc)
    opener = '"oac_cid": {'
    if opener not in text:
        raise SystemExit("refuses_duplicate: opener not found")
    text = text.replace(opener, opener + '"metadata": 0, ', 1)
    try:
        json.loads(text, object_pairs_hook=V._pairs_hook)
    except V.DuplicateKey:
        return True
    return False


def refuses_bom():
    import tempfile
    fd, path = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(b'\xef\xbb\xbf{"oac_cid": {}}')
        try:
            V.load_document(path)
        except ValueError as exc:
            return "byte order mark" in str(exc)
        return False
    finally:
        os.unlink(path)


# ---------------------------------------------------------------------------

def run_must_not_fire(rep):
    print("\nchecks that must stay silent")

    mixed = example("MixedDefinition")

    d = copy.deepcopy(mixed)
    for g in V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"]):
        g.pop("minimum_lanes", None)
    f = run(d)
    rep.check("MINIMUM_LANES_ABSENT_IS_SILENT -- Table 7.4.3-1 makes absence "
              "conformant and complete",
              not [n for n in names(f) if "MINIMUM_LANES" in n],
              "got %s" % names(f))
    rep.expect_clean("  and the document is otherwise still clean", f)

    # Section 7.6 item 3 orders RX before TX and says nothing about BI, which a
    # half-duplex group uses throughout. Assigning BI a position the
    # specification does not give it would reject a conformant USB 2.0 group.
    d = copy.deepcopy(mixed)
    g = V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])[0]
    g["lanes"] = [{"lane_index": i, "direction": "BI"} for i in (0, 1)]
    rep.expect_absent("BI lanes are not held to the RX-before-TX rule", run(d),
                      "LANE_ORDER_RX_AFTER_TX")

    # Table 7.4.3-1 permits total_lanes up to 32 and names 16 as the
    # per-connector maximum. A value between the two is reported as a NOTE and
    # must never fail the document.
    d = copy.deepcopy(mixed)
    V.normalize_groups(d["oac_cid"]["connectors"][0]["high_speed_lanes"])[0] \
        ["total_lanes"] = 32
    f = run(d, schema=False)
    rep.check("total_lanes of 32 is a NOTE, never an ERROR",
              "TOTAL_LANES_ABOVE_16" in names(f, V.NOTE)
              and "TOTAL_LANES_ABOVE_16" not in names(f, V.ERROR),
              "got %s" % f.items)

    # Section 7.4.3: one group object is equivalent to a one-element array.
    # Asserted as an equivalence rather than as acceptance, so the case still
    # means something if the group it picks ever acquires a defect of its own.
    first = copy.deepcopy(
        V.normalize_groups(mixed["oac_cid"]["connectors"][0]["high_speed_lanes"])[0])

    wrapped = copy.deepcopy(mixed)
    wrapped["oac_cid"]["connectors"][0]["high_speed_lanes"] = [copy.deepcopy(first)]
    bare = copy.deepcopy(mixed)
    bare["oac_cid"]["connectors"][0]["high_speed_lanes"] = copy.deepcopy(first)

    rep.check("a single group object is equivalent to a one-element array",
              names(run(bare, schema=False)) == names(run(wrapped, schema=False)),
              "bare %s vs wrapped %s"
              % (names(run(bare, schema=False)), names(run(wrapped, schema=False))))

    # The shorthand standing alone derives the "CONN" segment, not "CONN1-6".
    rep.check("CONN1-6 alone derives the CONN identifier segment",
              V.derive_conn_segment(["CONN1-6"]) == "CONN",
              "got %r" % V.derive_conn_segment(["CONN1-6"]))
    rep.check("a single numbered position derives itself",
              V.derive_conn_segment(["CONN2"]) == "CONN2",
              "got %r" % V.derive_conn_segment(["CONN2"]))
    rep.check("two numbered positions derive CONN",
              V.derive_conn_segment(["CONN2", "CONN3"]) == "CONN",
              "got %r" % V.derive_conn_segment(["CONN2", "CONN3"]))

    # The published four-group profile is the reason the Section 8.3 grammar is
    # generalized past the two groups it literally permits.
    four = ("OAC-PROF-CONN0-PCIeGen6-x4-IN-PCIeGen6-x4-IN-"
            "PCIeGen6-x4-IN-PCIeGen6-x4-IN-v1")
    rep.check("the published four-group identifier parses",
              V.PROFILE_ID_RE.match(four) is not None,
              "the Section 8.3 two-group cap was reintroduced")
    rep.check("and so does its minified twin",
              V.PROFILE_ID_RE.match(four + "-minified") is not None)


# ---------------------------------------------------------------------------

def run_envelope(rep):
    print("\nSection 7.3.2 envelope arithmetic")

    import math

    cases = [
        (1, 3.0, "far below the first breakpoint"),
        (10, 3.0, "where the logarithmic branch would wrongly give 3.50"),
        (100, 3.0, "at the first breakpoint, which belongs to the flat branch"),
        (1_000_000, 1.0, "at the second breakpoint, which belongs to the floor"),
        (10_000_000, 1.0, "far above the second breakpoint"),
    ]
    for interval, expected, why in cases:
        got = V.envelope(interval)
        rep.check("envelope(%d) == %g -- %s" % (interval, expected, why),
                  abs(got - expected) < 1e-12, "got %.6f" % got)

    for interval in (1000, 10_000, 100_000):
        got = V.envelope(interval)
        expected = 4.0 - 0.2171 * math.log(interval)
        rep.check("envelope(%d) uses the logarithmic branch" % interval,
                  abs(got - expected) < 1e-12, "got %.6f" % got)

    # The branch value at 1000 us is 2.5003, not 2.5000. Table 7.3.2-2 rounds
    # down, so a tool that read the table would reject a conformant 2.5003 and
    # a tool that rounded would accept a non-conformant one.
    rep.check("envelope(1000) is 2.5003, the evaluated value, not the "
              "tabulated 2.5",
              abs(V.envelope(1000) - 2.5003) < 5e-5,
              "got %.6f" % V.envelope(1000))

    # Continuity: the two branches disagree by about 0.0002 at 100 us, and the
    # flat branch wins there, so the step is in the restrictive direction.
    just_above = V.envelope(101)
    rep.check("the envelope steps down, never up, across the 100 us breakpoint",
              just_above < V.envelope(100),
              "envelope(101) = %.6f, envelope(100) = %.6f"
              % (just_above, V.envelope(100)))

    rep.check("the envelope is non-increasing across four decades",
              all(V.envelope(a) >= V.envelope(b) - 1e-12
                  for a, b in zip([1, 10, 100, 1000, 10_000, 100_000, 1_000_000],
                                  [10, 100, 1000, 10_000, 100_000, 1_000_000,
                                   10_000_000])))


def main():
    rep = Report()
    run_positive(rep)
    run_negative(rep)
    run_must_not_fire(rep)
    run_envelope(rep)
    print("\n%d/%d cases behaved as expected"
          % (rep.total - rep.failures, rep.total))
    return 1 if rep.failures else 0


if __name__ == "__main__":
    sys.exit(main())
