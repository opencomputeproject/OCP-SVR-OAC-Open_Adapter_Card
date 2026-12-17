#!/usr/bin/env python3
"""
OAC CID validator.

Validates an OAC Connector Interface Definition, or an OAC connector profile,
against the OAC CID Specification v0.9. Two layers run in sequence:

  1. Draft 2020-12 JSON Schema validation against OAC-CID-v0.9.schema.json or
     OAC-ConnectorProfile-v0.9.schema.json, loaded from disk beside the
     artifact. Nothing is fetched. A schema URI named in a document's $schema
     member is compared as a string and never dereferenced, so this tool
     behaves the same on a build machine and on a bench.

  2. The rules of the specification that JSON Schema cannot express:
     cross-field comparisons, array ordering, uniqueness, key order, the
     Section 7.3.2 excursion envelope, and the resolution of connector_profile
     references against a directory of ratified profiles.

A document that passes layer 1 is well formed. Only a document that passes
both is conformant, and even then only as far as a file can be: six of the
specification's checks compare the CID against the slot it was inserted into
and cannot be performed without that hardware. Those are listed in the README
rather than silently skipped.

Usage:
    validate-cid.py <document> [<document> ...] [--profiles DIR]
                    [--schema PATH] [--profile-schema PATH]
                    [--no-schema] [--strict] [--quiet]

The document kind is detected from the root member, so CIDs and profiles may
be mixed in one invocation. A profile carrying only "oac_connector_profile",
with no "$schema", is read as an embedded fragment of the kind Section 8.4
describes and the schema layer is skipped for it; that is what a profile
copied into a baseboard capability declaration looks like, and it is correct.

Findings carry three severities:

    ERROR    a "shall" the document breaks. The document is rejected.
    WARNING  a "should", or a "shall" the specification states ambiguously
             enough that this tool declines to fail a document on its reading.
             Each one names the section and, where relevant, the ambiguity.
    NOTE     reported, not judged. Section 9.3 Table 9.3-1 check 6 requires
             exactly this for implied peak current, and the same treatment is
             given to a handful of advisory limits.

Unlike validate-scd.py, findings here carry no numeric codes. The SCD tool's
codes are the remains of a rejection code table the SCD specification used to
define and withdrew at revision 7, kept there because a diagnostic tool needs
a stable way to name a finding. The CID specification never defined such a
table, and inventing one
here would imply a vocabulary a conformant OAC is expected to report. Findings
are named instead.

Exit codes:
    0  every document accepted
    1  at least one document has an ERROR finding (or, with --strict, a WARNING)
    2  a usage, I/O, or JSON parse error
    3  the jsonschema dependency is missing
"""

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_CID_SCHEMA = HERE.parent / "OAC-CID-v0.9.schema.json"
DEFAULT_PROFILE_SCHEMA = HERE.parent / "OAC-ConnectorProfile-v0.9.schema.json"

ERROR, WARNING, NOTE = "ERROR", "WARNING", "NOTE"

# Table 8.3-1. Protocol name to identifier abbreviation. Used to build the
# profile identifier grammar of Section 8.3 and to check that an identifier's
# protocol segments agree with the groups the profile actually declares.
PROTOCOL_ABBREV = {
    "PCIe Gen4": "PCIeGen4",
    "PCIe Gen5": "PCIeGen5",
    "PCIe Gen6": "PCIeGen6",
    "PCIe Gen7": "PCIeGen7",
    "UALink 1.0": "UALink1",
    "UALink 2.0": "UALink2",
    "UALink 3.0": "UALink3",
    "UALoE 200G": "UALoE200G",
    "CXL 1.1/2.0/3.0": "CXL3",
    "CXL 4.0": "CXL4",
    "NVLINK 6.0": "NVLink6",
    "NVLink 4.0": "NVLink4",
    "NVLink 5.0": "NVLink5",
    "Ethernet 200G": "Eth200G",
    "Ethernet 400G": "Eth400G",
    "Ethernet 800G": "Eth800G",
    "USB 2.0": "USB2",
    "USB 3.2 Gen1": "USB3Gen1",
    "USB 3.2 Gen2": "USB3Gen2",
    "USB4 Gen2": "USB4Gen2",
    "USB4 Gen3": "USB4Gen3",
}

_ABBR_ALT = "|".join(sorted((re.escape(a) for a in PROTOCOL_ABBREV.values()),
                            key=len, reverse=True))

# Section 8.3 states the grammar with at most two protocol groups:
#
#   OAC-PROF-<conn>-<proto1>-x<lanes1>-<dir1>[-<proto2>-x<lanes2>-<dir2>]-v<n>
#
# Section 7.4.3 permits eight. A ratified four-group profile is published in
# this repository, so the two-group cap cannot be the operative rule; the
# grammar below admits one through eight and the discrepancy is recorded in
# the README as an open question for the workstream. Enforcing the written
# cap would reject reference material the workstream itself published.
PROFILE_ID_RE = re.compile(
    r"^OAC-PROF-(?P<conn>CONN0|CONN[1-6]|CONN|CABLE)-"
    r"(?P<groups>(?:(?:" + _ABBR_ALT + r")-x[0-9]+-(?:IN|OUT)-){1,8})"
    r"v(?P<version>[0-9]+)(?P<minified>-minified)?$"
)
PROFILE_GROUP_RE = re.compile(
    r"(?P<proto>" + _ABBR_ALT + r")-x(?P<lanes>[0-9]+)-(?P<dir>IN|OUT)-"
)

DIR_SUFFIX = {"INBOUND": "IN", "OUTBOUND": "OUT"}

# Table 7.3.1-1 and the Section 7.3.1 connector variant table. The derated
# continuous current of each variant times the nominal input voltage.
#
# Section 9.3 check 8 cites "OCP OAC v0.9 Section 9.3, Table 8" for the
# authoritative capacity, and that table is not reproduced in the CID
# specification. These figures are derived from the variant table that is --
# 100A keyed connector derated to 80 A, 125A to 100 A -- and they reproduce
# the "4KW" and "5KW" labels the same table applies at +50V. Because the
# derivation is this tool's reading rather than a quotation, exceeding a
# figure here is reported as a WARNING and never fails a document.
OPL_CAPACITY_W = {
    ("+12V", "100A"): 960.0,
    ("+12V", "125A"): 1200.0,
    ("+50V", "100A"): 4000.0,
    ("+50V", "125A"): 5000.0,
}

NOMINAL_VOLTS = {"+12V": 12.0, "+50V": 50.0}

# Floating point tolerance for envelope and OPL comparisons. The envelope is
# evaluated, not tabulated, and Section 7.3.2 is explicit that a conformant
# declaration may sit between a rounded table value and the true one -- so the
# comparison has to admit the last bits of a double without admitting a real
# overage. 1e-9 is far below any ratio a card would declare.
EPS = 1e-9


class Findings:
    """Ordered findings for one document."""

    def __init__(self):
        self.items = []

    def add(self, severity, name, path, detail):
        self.items.append((severity, name, path, detail))

    def error(self, name, path, detail):
        self.add(ERROR, name, path, detail)

    def warn(self, name, path, detail):
        self.add(WARNING, name, path, detail)

    def note(self, name, path, detail):
        self.add(NOTE, name, path, detail)

    @property
    def errors(self):
        return [i for i in self.items if i[0] == ERROR]

    @property
    def warnings(self):
        return [i for i in self.items if i[0] == WARNING]


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------

class DuplicateKey(ValueError):
    pass


def _pairs_hook(pairs):
    """Preserve key order and refuse duplicates.

    Section 7.6 imposes key order at four places, so the parse has to keep it;
    Python dicts have since 3.7. Duplicate keys are not addressed by the
    specification at all, but ECMA-404 leaves the outcome to the parser and
    json would silently keep the last -- which means a CID could carry two
    opl_max_w values and validate against whichever the reader happened to
    implement. That is refused here rather than resolved.
    """
    seen = set()
    for key, _ in pairs:
        if key in seen:
            raise DuplicateKey("duplicate key %r in the same object" % key)
        seen.add(key)
    return dict(pairs)


def load_document(path):
    """Read a document, checking the encoding rules of Section 6.2 first."""
    raw = Path(path).read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raise ValueError(
            "%s: begins with a UTF-8 byte order mark; Section 6.2 states that "
            "no byte order mark shall be present" % path)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError(
            "%s: not valid UTF-8, which Section 6.2 requires: %s" % (path, exc))
    try:
        return json.loads(text, object_pairs_hook=_pairs_hook)
    except DuplicateKey as exc:
        raise ValueError("%s: %s" % (path, exc))
    except json.JSONDecodeError as exc:
        raise ValueError(
            "%s: invalid JSON at line %d column %d: %s"
            % (path, exc.lineno, exc.colno, exc.msg))


def jpath(*parts):
    out = "$"
    for p in parts:
        if isinstance(p, int):
            out += "[%d]" % p
        elif str(p).isidentifier():
            out += "." + str(p)
        else:
            out += "[%s]" % json.dumps(str(p))
    return out


def find_nulls(node, f, path=("$",)):
    """Section 7.6 item 4: a null is not absence, it is malformed.

    The schema's type keywords catch a null in any field it knows about. This
    catches one in a vendor extension or anywhere else the schema is open,
    where the distinction between 'absent' and 'present and null' is exactly
    the ambiguity item 4 exists to remove.
    """
    if node is None:
        f.error("NULL_VALUE", "".join(path),
                "null is not equivalent to field absence and shall be treated "
                "as malformed (Section 7.6 item 4)")
    elif isinstance(node, dict):
        for k, v in node.items():
            find_nulls(v, f, path + ("." + k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            find_nulls(v, f, path + ("[%d]" % i,))


# ---------------------------------------------------------------------------
# Shared signal-section rules (Sections 7.4.3, 7.4.4, 7.4.5)
#
# These apply identically to a connector object in a CID and to a profile
# document, because Section 8.4 imports Tables 7.4.3-1, 7.4.3-2, 7.4.4-1 and
# 7.4.5-1 wholesale. Only the presence rules differ, and those live with the
# callers.
# ---------------------------------------------------------------------------

def normalize_groups(hsl):
    """Section 7.4.3: a single group object is equivalent to a one-element array."""
    if isinstance(hsl, dict):
        return [hsl]
    if isinstance(hsl, list):
        return hsl
    return []


def check_high_speed_lanes(hsl, f, base):
    groups = normalize_groups(hsl)
    if not groups:
        return

    names = {}
    lane_total = 0
    for gi, g in enumerate(groups):
        if not isinstance(g, dict):
            continue
        gpath = base + (gi,) if isinstance(hsl, list) else base

        name = g.get("name")
        if isinstance(name, str):
            if name in names:
                f.error("GROUP_NAME_DUPLICATE", jpath(*gpath, "name"),
                        "group name %r already used by element %d; Table 7.4.3-1 "
                        "requires group names to be unique within a connector's "
                        "high_speed_lanes array" % (name, names[name]))
            else:
                names[name] = gi

        total = g.get("total_lanes")
        minimum = g.get("minimum_lanes")
        if isinstance(total, int):
            lane_total += total
            if total > 16:
                f.note("TOTAL_LANES_ABOVE_16", jpath(*gpath, "total_lanes"),
                       "declares %d lanes; Table 7.4.3-1 permits up to 32 but "
                       "states that each OAC connector supports a maximum of 16, "
                       "a value above 16 being reserved for future multi-connector "
                       "aggregation. Reported, not judged." % total)
        # Absence of minimum_lanes is not a finding of any kind. Table 7.4.3-1
        # is explicit that the OAC then operates with any lane count the host
        # negotiates down to the protocol minimum, so there is nothing to warn
        # about and warning would train authors to add a field they do not need.
        if isinstance(minimum, int) and isinstance(total, int) and minimum > total:
            f.error("MINIMUM_LANES_EXCEEDS_TOTAL", jpath(*gpath, "minimum_lanes"),
                    "minimum_lanes %d exceeds total_lanes %d; Table 7.4.3-1 bounds "
                    "it at 1 through total_lanes" % (minimum, total))

        check_lanes(g.get("lanes"), total, f, gpath)

    if lane_total > 16:
        f.note("LANE_SUM_ABOVE_16", jpath(*base),
               "the sum of total_lanes across %d protocol groups is %d. Section "
               "7.4.3 says this sum should not exceed the connector's physical "
               "lane capacity, but the specification never states that capacity; "
               "16 is the per-connector maximum named in Table 7.4.3-1. Reported, "
               "not judged." % (len(groups), lane_total))


def check_lanes(lanes, total, f, gpath):
    if not isinstance(lanes, list):
        return

    seen = {}
    order = []
    for li, lane in enumerate(lanes):
        if not isinstance(lane, dict):
            continue
        lpath = gpath + ("lanes", li)
        idx = lane.get("lane_index")
        direction = lane.get("direction")

        if isinstance(idx, int) and isinstance(total, int) and idx >= total:
            f.error("LANE_INDEX_OUT_OF_RANGE", jpath(*lpath, "lane_index"),
                    "lane_index %d is outside 0 through total_lanes-1 (%d); "
                    "Table 7.4.3-2 bounds it there" % (idx, total - 1))

        if isinstance(idx, int) and isinstance(direction, str):
            key = (idx, direction)
            if key in seen:
                # Table 7.4.3-2 says indices restart at 0 for each direction,
                # which makes (lane_index, direction) the identifying pair. The
                # specification never says that pair is unique, so this is a
                # warning: two lane objects claiming the same position is
                # plainly a defect, but failing a document on an unstated rule
                # is not this tool's call to make.
                f.warn("LANE_POSITION_DUPLICATE", jpath(*lpath),
                       "lane_index %d direction %s already declared by element "
                       "%d. Table 7.4.3-2 states that indices restart at 0 for "
                       "each direction, which makes this pair the lane's "
                       "identity, but the specification does not state that it "
                       "shall be unique." % (idx, direction, seen[key]))
            else:
                seen[key] = li
            order.append((direction, idx, li))

    # Section 7.6 item 3: all RX entries, ascending, precede all TX entries,
    # ascending. The item says nothing about BI, which a half-duplex group such
    # as USB 2.0 uses throughout, so BI entries are excluded from the check
    # rather than assigned a position the specification does not give them.
    rx_tx = [(d, i, li) for d, i, li in order if d in ("RX", "TX")]
    if rx_tx:
        seen_tx = False
        for d, i, li in rx_tx:
            if d == "TX":
                seen_tx = True
            elif seen_tx:
                f.error("LANE_ORDER_RX_AFTER_TX", jpath(*gpath, "lanes", li),
                        "an RX entry follows a TX entry; Section 7.6 item 3 "
                        "requires all RX entries, in ascending lane_index order, "
                        "to precede all TX entries")
                break
        for grp in ("RX", "TX"):
            idxs = [(i, li) for d, i, li in rx_tx if d == grp]
            for (a, _), (b, lb) in zip(idxs, idxs[1:]):
                if b < a:
                    f.error("LANE_ORDER_NOT_ASCENDING",
                            jpath(*gpath, "lanes", lb),
                            "%s lane_index %d follows %d; Section 7.6 item 3 "
                            "requires ascending lane_index order within each "
                            "direction" % (grp, b, a))
                    break


def check_clocking(clocking, hsl, f, base):
    if not isinstance(clocking, list):
        return

    valid_indices = set()
    for g in normalize_groups(hsl):
        if isinstance(g, dict) and isinstance(g.get("lanes"), list):
            for lane in g["lanes"]:
                if isinstance(lane, dict) and isinstance(lane.get("lane_index"), int):
                    valid_indices.add(lane["lane_index"])

    seen = {}
    for ci, clock in enumerate(clocking):
        if not isinstance(clock, dict):
            continue
        cpath = base + (ci,)
        cid = clock.get("clock_id")
        if isinstance(cid, str):
            if cid in seen:
                f.error("CLOCK_ID_DUPLICATE", jpath(*cpath, "clock_id"),
                        "clock_id %r already used by element %d; Table 7.4.4-1 "
                        "requires it to be unique within the connector"
                        % (cid, seen[cid]))
            else:
                seen[cid] = ci

        assoc = clock.get("associated_lanes")
        if isinstance(assoc, list) and assoc and valid_indices:
            unknown = [a for a in assoc
                       if isinstance(a, int) and a not in valid_indices]
            if unknown:
                # Table 7.4.4-1 says only "valid lane indices" and does not say
                # which group's index space applies when a connector declares
                # several, nor whether a clock may span groups. Warning, not
                # error, for that reason.
                f.warn("ASSOCIATED_LANE_UNKNOWN", jpath(*cpath, "associated_lanes"),
                       "lane index %s is not declared by any protocol group on "
                       "this connector. Table 7.4.4-1 requires valid lane indices "
                       "but does not say which group's index space applies when "
                       "more than one is declared."
                       % ", ".join(str(u) for u in unknown))


def check_discrete_signals(signals, f, base):
    if not isinstance(signals, list):
        return

    for si, sig in enumerate(signals):
        if not isinstance(sig, dict):
            continue
        spath = base + (si,)
        name = sig.get("signal_name")
        level = sig.get("active_level")
        if not isinstance(name, str) or not isinstance(level, str):
            continue

        if level == "ACTIVE_LOW" and not name.endswith("#"):
            f.error("ACTIVE_LOW_WITHOUT_SUFFIX", jpath(*spath, "signal_name"),
                    "%r is ACTIVE_LOW but carries no '#' suffix; Section 7.4.5 "
                    "states that active-low signals shall use the suffix '#' in "
                    "the signal name" % name)
        elif level == "ACTIVE_HIGH" and name.endswith("#"):
            # Section 7.4.5 states the rule in one direction only. A name
            # ending in '#' that is declared ACTIVE_HIGH is very probably a
            # defect, and this tool says so, but the specification does not
            # make it one.
            f.warn("ACTIVE_HIGH_WITH_SUFFIX", jpath(*spath, "signal_name"),
                   "%r ends with '#', the suffix Section 7.4.5 reserves for "
                   "active-low signals, but declares active_level ACTIVE_HIGH. "
                   "The specification states the rule only in the active-low "
                   "direction, so this is reported rather than failed; confirm "
                   "against the baseboard which of the two is right." % name)


# ---------------------------------------------------------------------------
# Key order (Section 7.6)
# ---------------------------------------------------------------------------

def check_key_order(keys, expected, f, path, name, citation):
    """Assert that the members of `expected` present in `keys` appear in order."""
    present = [k for k in keys if k in expected]
    ordered = [k for k in expected if k in present]
    if present != ordered:
        f.error(name, path,
                "key order is %s; %s requires %s"
                % (", ".join(present), citation, ", ".join(ordered)))


CONNECTOR_FIELD_ORDER = ["id", "populated", "impedance_ohm", "mpesti_capable",
                         "connector_profile", "high_speed_lanes", "clocking",
                         "discrete_signals"]


# ---------------------------------------------------------------------------
# Power (Section 7.3)
# ---------------------------------------------------------------------------

def envelope(interval_us):
    """Section 7.3.2, citing Base Specification Section 10.1.4 Table 29.

    Piecewise, and all three branches are normative:

        R = 3                      for T <= 100
        R = 4 - 0.2171 * ln(T)     for 100 < T < 1000000
        R = 1                      for T >= 1000000

    Evaluating the logarithmic branch outside its interval is wrong in the
    permissive direction at short intervals and the restrictive direction at
    long ones: at T = 10 it yields 3.50 where the envelope is 3, and at
    T = 1000000 it yields 1.0009 where the envelope is 1.
    """
    if interval_us <= 100:
        return 3.0
    if interval_us >= 1_000_000:
        return 1.0
    return 4.0 - 0.2171 * math.log(interval_us)


def check_power(power, f):
    if not isinstance(power, dict):
        return

    check_key_order(list(power.keys()), ["primary", "excursion"], f,
                    jpath("oac_cid", "power"), "POWER_KEY_ORDER",
                    "Section 7.6 item 6")

    primary = power.get("primary")
    if isinstance(primary, dict):
        check_opls(primary, f)

    excursion = power.get("excursion")
    if isinstance(excursion, list):
        check_excursion(excursion, primary, f)


def check_opls(primary, f):
    base = jpath("oac_cid", "power", "primary")
    opl = {k: primary.get(k) for k in
           ("opl_max_w", "opl_eff_w", "opl_red_w", "opl_emg_w", "opl_set_min_w")}
    num = {k: v for k, v in opl.items() if isinstance(v, (int, float))}

    # Section 7.3.1: opl_max_w >= opl_eff_w >= opl_red_w >= opl_emg_w, with the
    # constraint applying only to those OPLs that are present.
    chain = [k for k in ("opl_max_w", "opl_eff_w", "opl_red_w", "opl_emg_w")
             if k in num]
    for upper, lower in zip(chain, chain[1:]):
        if num[lower] > num[upper] + EPS:
            f.error("OPL_ORDER", jpath("oac_cid", "power", "primary", lower),
                    "%s %g exceeds %s %g; Section 7.3.1 requires "
                    "opl_max_w >= opl_eff_w >= opl_red_w >= opl_emg_w over the "
                    "OPLs that are present"
                    % (lower, num[lower], upper, num[upper]))

    if "opl_set_min_w" in num:
        sm = num["opl_set_min_w"]
        if "opl_emg_w" in num and sm < num["opl_emg_w"] - EPS:
            f.error("OPL_SET_MIN_BELOW_EMG",
                    jpath("oac_cid", "power", "primary", "opl_set_min_w"),
                    "opl_set_min_w %g is below opl_emg_w %g; Table 7.3.1-1 bounds "
                    "it at opl_emg_w through opl_max_w" % (sm, num["opl_emg_w"]))
        if "opl_max_w" in num and sm > num["opl_max_w"] + EPS:
            f.error("OPL_SET_MIN_ABOVE_MAX",
                    jpath("oac_cid", "power", "primary", "opl_set_min_w"),
                    "opl_set_min_w %g exceeds opl_max_w %g; Table 7.3.1-1 bounds "
                    "it at opl_emg_w through opl_max_w" % (sm, num["opl_max_w"]))

    voltage = primary.get("input_voltage")
    variant = primary.get("connector_type")
    cap = OPL_CAPACITY_W.get((voltage, variant))
    if cap is not None and "opl_max_w" in num and num["opl_max_w"] > cap + EPS:
        f.warn("OPL_MAX_ABOVE_CAPACITY",
               jpath("oac_cid", "power", "primary", "opl_max_w"),
               "opl_max_w %g W exceeds %g W, the continuous capacity this tool "
               "derives for a %s connector at %s from the Section 7.3.1 variant "
               "table. Section 9.3 check 8 cites Base Specification Section 9.3 "
               "Table 8 for the authoritative figure and the CID specification "
               "does not reproduce it, so this is reported rather than failed."
               % (num["opl_max_w"], cap, variant, voltage))


def check_excursion(excursion, primary, f):
    base = ("oac_cid", "power", "excursion")
    previous_interval = None
    previous_ratio = None

    opl_max = primary.get("opl_max_w") if isinstance(primary, dict) else None
    volts = NOMINAL_VOLTS.get(primary.get("input_voltage")) \
        if isinstance(primary, dict) else None

    for i, entry in enumerate(excursion):
        if not isinstance(entry, dict):
            continue
        epath = base + (i,)

        check_key_order(list(entry.keys()), ["interval_us", "ratio_max"], f,
                        jpath(*epath), "EXCURSION_KEY_ORDER",
                        "Section 7.6 item 6")

        interval = entry.get("interval_us")
        ratio = entry.get("ratio_max")
        if not isinstance(interval, int) or not isinstance(ratio, (int, float)):
            continue

        if previous_interval is not None and interval <= previous_interval:
            f.error("EXCURSION_NOT_ASCENDING", jpath(*epath, "interval_us"),
                    "interval_us %d does not exceed the preceding %d; Table "
                    "7.3.2-1 requires strictly ascending values with no "
                    "duplicates" % (interval, previous_interval))

        if previous_ratio is not None and ratio > previous_ratio + EPS:
            f.error("EXCURSION_NOT_MONOTONIC", jpath(*epath, "ratio_max"),
                    "ratio_max %g exceeds the preceding %g; Section 10.1 requires "
                    "ratio_max to be monotonically non-increasing as interval_us "
                    "increases" % (ratio, previous_ratio))

        ceiling = envelope(interval)
        if ratio > ceiling + EPS:
            f.error("EXCURSION_ABOVE_ENVELOPE", jpath(*epath, "ratio_max"),
                    "ratio_max %g exceeds the envelope %.4f at T = %d us; the "
                    "Section 7.3.2 envelope is piecewise (3 below 100 us, "
                    "4 - 0.2171*ln(T) between, 1 at and above 1000000 us) and is "
                    "evaluated, not read from Table 7.3.2-2"
                    % (ratio, ceiling, interval))

        # Table 9.3-1 check 6: reported, not judged.
        if isinstance(opl_max, (int, float)) and volts:
            f.note("EXCURSION_IMPLIED_PEAK", jpath(*epath),
                   "T = %d us, ratio_max %g implies %.1f W peak and %.1f A at "
                   "%s nominal. Table 9.3-1 check 6 requires this to be reported, "
                   "not judged."
                   % (interval, ratio, ratio * opl_max,
                      ratio * opl_max / volts, primary.get("input_voltage")))

        previous_interval = interval
        previous_ratio = ratio


# ---------------------------------------------------------------------------
# CID document
# ---------------------------------------------------------------------------

SIGNAL_SECTIONS = ("high_speed_lanes", "clocking", "discrete_signals")


def check_cid(doc, f, profiles=None):
    cid = doc.get("oac_cid")
    if not isinstance(cid, dict):
        return

    check_key_order(list(cid.keys()), ["metadata", "power", "connectors"], f,
                    jpath("oac_cid"), "SECTION_ORDER",
                    "Section 7.1, restated as Section 7.6 item 1")

    check_power(cid.get("power"), f)

    connectors = cid.get("connectors")
    if not isinstance(connectors, list):
        return

    ids = {}
    conn0 = None
    for i, conn in enumerate(connectors):
        if not isinstance(conn, dict):
            continue
        cpath = ("oac_cid", "connectors", i)
        cid_id = conn.get("id")

        if isinstance(cid_id, str):
            if cid_id in ids:
                f.error("CONNECTOR_ID_DUPLICATE", jpath(*cpath, "id"),
                        "connector id %r already used by element %d; Table "
                        "7.4.1-1 requires each value to be unique within the "
                        "connectors array" % (cid_id, ids[cid_id]))
            else:
                ids[cid_id] = i
            if cid_id == "CONN0" and conn0 is None:
                conn0 = (i, conn)

        check_key_order(list(conn.keys()), CONNECTOR_FIELD_ORDER, f,
                        jpath(*cpath), "CONNECTOR_KEY_ORDER",
                        "Section 7.6 item 7")

        populated = conn.get("populated")
        if populated is False:
            carried = [s for s in SIGNAL_SECTIONS if s in conn]
            if carried:
                # Section 7.4 and Table 7.4.1-1 disagree about whether an
                # unpopulated element may appear at all; the table permits it
                # "for informational purposes" and requires that it convey no
                # signaling or power information, without listing which keys
                # count. Warning for that reason.
                f.warn("UNPOPULATED_CARRIES_SIGNALS", jpath(*cpath),
                       "%s declares %s while populated is false; Table 7.4.1-1 "
                       "says an unpopulated element shall convey no signaling or "
                       "power information, but does not enumerate which keys that "
                       "covers" % (cid_id or "this connector", ", ".join(carried)))

        hsl = conn.get("high_speed_lanes")
        check_high_speed_lanes(hsl, f, cpath + ("high_speed_lanes",))
        check_clocking(conn.get("clocking"), hsl, f, cpath + ("clocking",))
        check_discrete_signals(conn.get("discrete_signals"), f,
                               cpath + ("discrete_signals",))

        ref = conn.get("connector_profile")
        if isinstance(ref, str) and profiles is not None:
            resolve_profile_reference(ref, cid_id, cid, f, cpath, profiles)

    # Section 7.4 and Section 9.3 check 5.
    if conn0 is None:
        f.error("CONN0_ABSENT", jpath("oac_cid", "connectors"),
                "CONN0 is not present; Section 7.4 requires it to appear in the "
                "array with populated set to true, and Section 9.3 check 5 "
                "restates it")
    else:
        index, conn = conn0
        if conn.get("populated") is not True:
            f.error("CONN0_NOT_POPULATED",
                    jpath("oac_cid", "connectors", index, "populated"),
                    "CONN0 declares populated %r; Section 7.4 requires true"
                    % conn.get("populated"))
        if index != 0:
            f.error("CONN0_NOT_FIRST",
                    jpath("oac_cid", "connectors", index),
                    "CONN0 is element %d; Section 7.6 item 2 requires it to be "
                    "the first element of the connectors array" % index)

    # Section 7.6 item 2 states the rest of the order as a "should".
    order = [ids[k] for k in
             ("CONN1", "CONN2", "CONN3", "CONN4", "CONN5", "CONN6", "CABLE")
             if k in ids]
    if order != sorted(order):
        f.warn("CONNECTOR_ORDER", jpath("oac_cid", "connectors"),
               "connectors after CONN0 are not in ascending index order; "
               "Section 7.6 item 2 states this as a should, not a shall")


# ---------------------------------------------------------------------------
# Connector profile document
# ---------------------------------------------------------------------------

GEOMETRY_CLASS = {"CONN0": "CONN0", "CABLE": "CABLE"}
for _n in range(1, 7):
    GEOMETRY_CLASS["CONN%d" % _n] = "CONN1-6"
GEOMETRY_CLASS["CONN1-6"] = "CONN1-6"


def expand_conns(applicable):
    """Section 8.4: "CONN1-6" is exactly equivalent to naming all six."""
    out = set()
    for token in applicable:
        if token == "CONN1-6":
            out.update("CONN%d" % n for n in range(1, 7))
        else:
            out.add(token)
    return out


def derive_conn_segment(applicable):
    """Section 8.3: the identifier's connector segment is derived, not declared."""
    expanded = expand_conns(applicable)
    if expanded == {"CONN0"}:
        return "CONN0"
    if expanded == {"CABLE"}:
        return "CABLE"
    numbered = {c for c in expanded if c.startswith("CONN") and c != "CONN0"}
    if numbered and numbered == expanded:
        return next(iter(numbered)) if len(numbered) == 1 else "CONN"
    return None


def check_profile(profile, f, base=("oac_connector_profile",)):
    applicable = profile.get("applicable_conns")
    if isinstance(applicable, list) and applicable:
        classes = {GEOMETRY_CLASS.get(t) for t in applicable if isinstance(t, str)}
        classes.discard(None)
        if len(classes) > 1:
            f.error("APPLICABLE_CONNS_MIXED_GEOMETRY",
                    jpath(*base, "applicable_conns"),
                    "names positions from more than one geometry class (%s); "
                    "Section 8.5 states that such an array shall be treated as "
                    "unrecognized, because the assignable column count would be "
                    "undefined" % ", ".join(sorted(classes)))

        individually = [t for t in applicable if t in
                        ("CONN1", "CONN2", "CONN3", "CONN4", "CONN5", "CONN6")]
        if "CONN1-6" in applicable and individually:
            f.error("APPLICABLE_CONNS_SHORTHAND_COMBINED",
                    jpath(*base, "applicable_conns"),
                    "combines the CONN1-6 shorthand with %s; Table 8.4-1 states "
                    "that the shorthand shall not be combined with any individual "
                    "CONN1 through CONN6 token" % ", ".join(individually))

    profile_id = profile.get("profile_id")
    if isinstance(profile_id, str):
        check_profile_id(profile_id, profile, applicable, f, base)

    hsl = profile.get("high_speed_lanes")
    check_high_speed_lanes(hsl, f, base + ("high_speed_lanes",))
    check_clocking(profile.get("clocking"), hsl, f, base + ("clocking",))
    check_discrete_signals(profile.get("discrete_signals"), f,
                           base + ("discrete_signals",))


def check_profile_id(profile_id, profile, applicable, f, base):
    match = PROFILE_ID_RE.match(profile_id)
    if not match:
        f.error("PROFILE_ID_GRAMMAR", jpath(*base, "profile_id"),
                "%r does not match the Section 8.3 identifier grammar "
                "OAC-PROF-<conn>-<proto>-x<lanes>-<dir>[...]-v<n>[-minified], "
                "with protocol abbreviations drawn from Table 8.3-1"
                % profile_id)
        return

    if isinstance(applicable, list) and applicable:
        expected = derive_conn_segment(applicable)
        actual = match.group("conn")
        if expected is not None and expected != actual:
            f.error("PROFILE_ID_CONN_MISMATCH", jpath(*base, "profile_id"),
                    "the identifier's connector segment is %r but applicable_conns "
                    "%s derives %r; Section 8.3 states the segment is not "
                    "independent information and that a profile whose segment and "
                    "applicable_conns disagree shall be treated as unrecognized"
                    % (actual, json.dumps(applicable), expected))

    declared = [(m.group("proto"), int(m.group("lanes")), m.group("dir"))
                for m in PROFILE_GROUP_RE.finditer(match.group("groups"))]
    groups = normalize_groups(profile.get("high_speed_lanes"))
    actual = []
    for g in groups:
        if not isinstance(g, dict):
            continue
        actual.append((PROTOCOL_ABBREV.get(g.get("protocol")),
                       g.get("total_lanes"),
                       DIR_SUFFIX.get(g.get("link_direction"))))

    if groups and declared != actual:
        # Section 8.3 gives the grammar and Table 8.3-1 the abbreviations, but
        # never states that the identifier's segments shall agree with the
        # groups the profile declares. It is plainly the intent -- the segments
        # have no other source -- so a disagreement is reported, not failed.
        f.warn("PROFILE_ID_GROUPS_DISAGREE", jpath(*base, "profile_id"),
               "the identifier describes %s but the profile declares %s. "
               "Section 8.3 does not state that the two shall agree, so this is "
               "reported rather than failed."
               % (" then ".join("%s x%d %s" % d for d in declared),
                  " then ".join("%s x%s %s" % a for a in actual)))


def resolve_profile_reference(ref, conn_id, cid, f, cpath, profiles):
    """Sections 8.3 and 8.5, and Section 9.3 check 10."""
    entry = profiles.get(ref)
    if entry is None:
        f.error("PROFILE_UNRESOLVED", jpath(*cpath, "connector_profile"),
                "%r is not present in the profile directory supplied. Section 8.3 "
                "states that an identifier not present in the OCP-ratified "
                "registry shall be treated as unrecognized; Section 8.3 also "
                "classes that as a compatibility failure to be reported, not a "
                "parse failure" % ref)
        return

    _, profile = entry
    applicable = profile.get("applicable_conns")
    if not isinstance(applicable, list) or not isinstance(conn_id, str):
        return

    expanded = expand_conns(applicable)
    if conn_id not in expanded:
        f.error("PROFILE_NOT_APPLICABLE", jpath(*cpath, "connector_profile"),
                "%r is applicable to %s and is referenced by %s; Section 8.5 "
                "requires a profile to be referenced only by a connector whose id "
                "its applicable_conns names, and states that a CID violating this "
                "shall be treated as malformed"
                % (ref, ", ".join(sorted(expanded)), conn_id))
        if conn_id == "CONN0" and "CONN1-6" in applicable:
            f.error("PROFILE_CONN1_6_ON_CONN0", jpath(*cpath, "connector_profile"),
                    "a CONN1-6 profile is applied to CONN0. The Section 8.5 WORK "
                    "IN PROGRESS block rejects this outright today, because CONN0's "
                    "ninth assignable pin column would be undefined. The workstream "
                    "has this open; the current rule is to apply the prohibition "
                    "and no more")

    cid_rev = (cid.get("metadata") or {}).get("oac_cid_spec_revision")
    prof_rev = profile.get("oac_cid_spec_revision")
    if cid_rev and prof_rev and cid_rev != prof_rev:
        # Table 8.4-1 reads as strict equality; Section 8.3 and Table 10.2-1
        # require a controller to know every profile published "at or before"
        # the CID's revision, which anticipates older profiles being referenced
        # by newer CIDs. The two cannot both be right, so this is a warning.
        f.warn("PROFILE_REVISION_MISMATCH", jpath(*cpath, "connector_profile"),
               "the profile declares oac_cid_spec_revision %r and the CID %r. "
               "Table 8.4-1 says the profile's value shall match the referencing "
               "CID's, while Section 8.3 requires the controller to know profiles "
               "published at or before the CID's revision. The two rules disagree "
               "and the workstream has not reconciled them." % (prof_rev, cid_rev))


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

def load_profiles(directory):
    """Index a directory of profiles by profile_id.

    Section 8.3 defines no registry index, no manifest, and no mapping from
    identifier to filename, so the identifier is read out of each file. A
    minified twin carries the same profile_id as its expanded counterpart --
    Section 8.3 says the suffix identifies encoding only -- so the two collide
    here by design, and the collision is reported only when they disagree.
    """
    if directory is None:
        return None
    index = {}
    for path in sorted(Path(directory).glob("*.json")):
        try:
            doc = load_document(path)
        except ValueError:
            continue
        profile = doc.get("oac_connector_profile") if isinstance(doc, dict) else None
        if not isinstance(profile, dict):
            continue
        pid = profile.get("profile_id")
        if not isinstance(pid, str):
            continue
        if pid in index and index[pid][1] != profile:
            print("warning: %s and %s both declare profile_id %r and their "
                  "contents differ; the first is used"
                  % (index[pid][0], path, pid), file=sys.stderr)
            continue
        if pid not in index or "minified" in index[pid][0].name:
            index[pid] = (path, profile)
    return index


def validate_document(path, doc, schemas, profiles, use_schema):
    f = Findings()
    if not isinstance(doc, dict):
        f.error("NOT_AN_OBJECT", "$", "the document root is not a JSON object")
        return f, "unknown"

    if "oac_cid" in doc:
        kind = "CID"
        schema = schemas["cid"]
    elif "oac_connector_profile" in doc:
        kind = "profile" if "$schema" in doc else "profile fragment"
        schema = schemas["profile"]
    else:
        f.error("UNRECOGNIZED_DOCUMENT", "$",
                "the root declares neither oac_cid nor oac_connector_profile")
        return f, "unknown"

    find_nulls(doc, f)

    if use_schema and kind != "profile fragment":
        import jsonschema
        for err in sorted(jsonschema.Draft202012Validator(schema).iter_errors(doc),
                          key=lambda e: list(e.absolute_path)):
            f.error("SCHEMA", jpath(*err.absolute_path), err.message)
    elif kind == "profile fragment":
        f.note("EMBEDDED_FRAGMENT", "$",
               "read as an embedded profile fragment: the root carries "
               "oac_connector_profile with no $schema, which Section 8.4 "
               "describes and which is correct for a profile copied into "
               "another document. The schema layer is skipped; a $schema has no "
               "meaning on a fragment")

    if kind == "CID":
        check_cid(doc, f, profiles)
    else:
        profile = doc.get("oac_connector_profile")
        if isinstance(profile, dict):
            check_profile(profile, f)

    return f, kind


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("documents", nargs="+", type=Path,
                        help="CID or connector profile documents to validate")
    parser.add_argument("--profiles", type=Path, default=None, metavar="DIR",
                        help="directory of ratified OAC-PROF-*.json profiles, "
                             "against which connector_profile references are "
                             "resolved. Without it, references are not checked.")
    parser.add_argument("--schema", type=Path, default=DEFAULT_CID_SCHEMA,
                        help="CID schema (default: %s)" % DEFAULT_CID_SCHEMA.name)
    parser.add_argument("--profile-schema", type=Path,
                        default=DEFAULT_PROFILE_SCHEMA,
                        help="connector profile schema (default: %s)"
                             % DEFAULT_PROFILE_SCHEMA.name)
    parser.add_argument("--no-schema", action="store_true",
                        help="skip the JSON Schema layer and run only the "
                             "semantic checks")
    parser.add_argument("--strict", action="store_true",
                        help="treat warnings as failures")
    parser.add_argument("--quiet", action="store_true",
                        help="suppress NOTE findings")
    args = parser.parse_args()

    schemas = {"cid": None, "profile": None}
    if not args.no_schema:
        try:
            import jsonschema
            from jsonschema.exceptions import SchemaError
        except ImportError:
            print("ERROR: Missing dependency 'jsonschema'. Install it with: "
                  "python -m pip install jsonschema", file=sys.stderr)
            return 3
        try:
            schemas["cid"] = json.loads(args.schema.read_text(encoding="utf-8"))
            schemas["profile"] = json.loads(
                args.profile_schema.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print("error: %s" % exc, file=sys.stderr)
            return 2
        for label, schema in schemas.items():
            try:
                jsonschema.Draft202012Validator.check_schema(schema)
            except SchemaError as exc:
                print("SCHEMA: INVALID (%s) %s" % (label, exc.message),
                      file=sys.stderr)
                return 2
        print("SCHEMA: VALID Draft 2020-12  (%s, %s)"
              % (args.schema.name, args.profile_schema.name))

    try:
        profiles = load_profiles(args.profiles)
    except OSError as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 2
    if profiles is not None:
        print("PROFILES: %d indexed from %s" % (len(profiles), args.profiles))

    failed = False
    for path in args.documents:
        try:
            doc = load_document(path)
        except (OSError, ValueError) as exc:
            print("MALFORMED  %s" % path.name)
            print("  ERROR    PARSE                          %s" % exc)
            failed = True
            continue

        f, kind = validate_document(path, doc, schemas, profiles,
                                    not args.no_schema)
        bad = bool(f.errors) or (args.strict and bool(f.warnings))
        failed = failed or bad
        print("%s  %s (%s)" % ("REJECTED" if bad else "ACCEPTED", path.name, kind))
        for severity, name, where, detail in f.items:
            if severity == NOTE and args.quiet:
                continue
            print("  %-8s %-30s %s" % (severity, name, where))
            print("           %s" % detail)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
