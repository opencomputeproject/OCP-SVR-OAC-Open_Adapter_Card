# CID Reference Examples — v0.9

**JSON Schema:** Draft 2020-12 — [`../../OAC-CID-v0.9.schema.json`](../../OAC-CID-v0.9.schema.json)
**Specification Reference:** [OAC-CID-Specification-v0.9.md](../../specification/OAC-CID-Specification-v0.9.md)

Reference OAC Connector Interface Definition documents for CID specification revision 0.9. All are shown in
expanded form for readability. A production OAC may publish either form; the minified equivalent is recommended, and is the same document with optional whitespace removed.

The first two illustrate the two ways a connector's signal assignment may be expressed. The three
excursion examples illustrate `power.excursion`, and are deliberately plain on the connector side so
that the power declaration is the only thing varying between them.

Every `connector_profile` reference below names a profile that is still **under review** for OCP
ratification. The references show the mechanism, and assume the profiles are ratified as proposed;
they are not a claim that ratification has happened. See [`../../profiles/`](../../profiles/) for
current status.

| File | Rail | Connector | OPLs | Form Factor | Connectors |
|------|------|-----------|------|-------------|-----------|
| [OAC-CID-0.9-50V-125A-2500W-ProfileRef.json](OAC-CID-0.9-50V-125A-2500W-ProfileRef.json) | **+50V** | 125A (BK125) | 2500 W MAX, 625 W EMG, excursion declared | Double-wide offset | CONN0 only, by profile reference |
| [OAC-CID-0.9-50V-100A-2500W-MixedDefinition.json](OAC-CID-0.9-50V-100A-2500W-MixedDefinition.json) | **+50V** | 100A (BK100) | 2500 W MAX, 625 W EMG, OPL-SET floor 625 W | Single-wide | CONN0 explicit + CONN1–CONN6 by profile reference |
| [OAC-CID-0.9-50V-125A-4800W-Excursion-Conservative.json](OAC-CID-0.9-50V-125A-4800W-Excursion-Conservative.json) | **+50V** | 125A (BK125) | 4800 W MAX, 1200 W EMG, OPL-SET floor 1200 W | Double-wide | CONN0 only, by profile reference |
| [OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json](OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json) | **+12V** | 100A (BK100) | 600 W MAX, 200 W EMG, OPL-SET floor 200 W | Single-wide | CONN0 only, by profile reference |
| [OAC-CID-0.9-50V-100A-3000W-Excursion-PulseCurrent.json](OAC-CID-0.9-50V-100A-3000W-Excursion-PulseCurrent.json) | **+50V** | 100A (BK100) | 3000 W MAX, 750 W EMG, OPL-SET floor 750 W | Single-wide | CONN0 + CONN1, both by profile reference |

**One of these is a `+12V` card and the other four are `+50V`.** That is the single most consequential
difference between them, because it decides the voltage-class mechanical key and therefore whether a
card will seat in a given slot at all. It is called out here, and carried in the filename, because
for a time it was visible in neither.

---

## What Each Example Shows

### Profile reference — the short form

CONN0 is declared entirely by `connector_profile`, referencing
`OAC-PROF-CONN0-PCIeGen6-x16-IN-v1`. No `high_speed_lanes`, `clocking`, or `discrete_signals` appear
on that connector, because a profile reference and explicit declarations are mutually exclusive.

This is the shortest conformant CID shape. Where a ratified profile matches the card's pinout, the
per-lane pin map need not be repeated — the controller already has built-in knowledge of every
profile ratified at or before the declared `oac_cid_spec_revision`, so there is no runtime fetch.

It also declares `power.excursion` on the recommended interval grid, peaking at 2.00 at 10 µs. That
peak implies exactly 100 A at the +50V input, which is the BK125 connector's derated continuous
rating, and the coincidence is deliberate: this example is the one most often loaded first, and
keeping its peak at the derate keeps it clear of the open pulse-current question that the
pulse-current example exists to raise. Every point sits inside the piecewise Section 10.1.4
envelope with room to spare.

The card declares only the two mandatory power fields, `opl_max_w` and `opl_emg_w`, and no
`opl_set_min_w`, so OPL-SET is not supported. A corresponding SCD Definition therefore has no settable power band, and offers neither
`ocp.initial_power_max_w` nor `ocp.initial_power_min_w`. For
that worked through end to end, see Triple A in [`../../../scd/examples/`](../../../scd/examples/).

### Mixed definition — both approaches in one document

CONN0 carries a full explicit per-lane pin map for PCIe Gen6 x16, while CONN1 through CONN6 each
reference `OAC-PROF-CONN-Eth200G-x16-OUT-v1` for 96 lanes of 200G Ethernet in aggregate.

This is the common real-world shape: a card's management and host connector is usually
vendor-specific enough to need explicit declaration, while its fabric connectors follow a ratified
standard pinout. The two approaches are exclusive *per connector*, not per document.

It also declares `opl_set_min_w` of 625 W, which makes the SCD power set points
`ocp.initial_power_max_w` and `ocp.initial_power_min_w` available to the SCD Definition. The
configurable range runs from that floor up to `opl_max_w`, 2500 W; the ceiling is not declared
separately.

### Declared power excursion — three positions against the same ceiling

The three `Excursion-*` files all declare `power.excursion` on the recommended interval grid of
Table 7.3.2-2, and the point of having three is that they sit in different places relative to the
Base Specification Section 10.1.4 envelope. Each is named for the position it takes.

**Conservative** (`...-50V-125A-4800W-Excursion-Conservative.json`) is the case the field was added
for. At 10 µs the specification permits 3.00 and the card declares 2.60; at 10 ms the specification
permits 2.0004 and the card declares 1.55. A platform budgeting eight of these slots against the
ceiling instead of the declaration provisions for transients that will never occur.

**At the ceiling** (`...-12V-100A-600W-Excursion-AtCeiling.json`) is the case the validation rules
have to keep legal. Every ratio sits at or just under the envelope — 3.00 at both 10 µs and
100 µs — so the declaration buys the platform nothing. It is still worth making: a declared ceiling
is a verified claim, and the absence of a declaration is not. A validator that treated "declares the
maximum" as suspicious would be wrong about the field.

**Pulse current** (`...-50V-100A-3000W-Excursion-PulseCurrent.json`) sits between them, and is the
one to read if only one is read. At `opl_max_w` of 3,000 W the declared 2.80 at 10 µs implies 168 A
at the +50V input, which is above the BK100 variant's 80 A derated continuous rating. That is not a
validation failure. The derated rating is a thermal limit on *sustained* current; 168 A is a 10 µs
average. Check 6 of Table 9.3-1 computes and reports this number precisely because no pulse-current
rating exists to judge it against — the question of whether the BK100 and BK125 connectors carry an
I²t limit or a current-versus-duration curve is open with the connector and mechanical subgroup. If an answer arrives, the check becomes
normative without the field changing.

All three declare a `ratio_max` of exactly 1.00 at 1,000,000 µs. At a one-second average an OAC is
not excursing, it is running; the final point is where the profile rejoins `opl_max_w`.

Note what none of the three declare: an absolute peak wattage, or a reference level. `ratio_max` is
normalized to `opl_max_w` and to nothing else, so the conservative card's 2.60 at 10 µs means
12,480 W whether the card is running at OPL-MAX or at OPL-EFF — the profile does not rescale
downward at the lower sustained level. At OPL-RED, OPL-EMG, and OPL-SET the effective ratio is 1
regardless of what the file says, per Section 7.3.2.

---

## Naming Convention

Every file in this folder is named to the same pattern, adopted **2026-12-16**:

```
OAC-CID-<cid spec revision>-<rail>-<connector class>-<OPL-MAX>-<what it demonstrates>.json
```

The three facts ahead of the descriptor are the ones that decide whether a card and a slot can be
put together at all, so they are the ones a reader should not have to open the file to learn. The
rail comes first because it is the only one with a mechanical consequence: it fixes the
voltage-class key, and a mismatch there means the card never seats.

The descriptor carries no letters. An earlier set was named `ExampleA`, `ExampleB` and `ExampleC`,
which collided with an unrelated `ExampleA/B/C` series in [`../../../scd/examples/`](../../../scd/examples/)
— so "the Example B CID" named two different cards at two different voltages, depending on which
folder the reader had in mind. That folder's sets are now **Triple A, B and C**, matching the term
its own README already used, and this folder uses no letters at all.

Form factor is deliberately **not** in the filename. It is not a CID field — it appears only in
free-text descriptions, and three of these five documents never state it — so putting it in the name
would assert something the document does not declare. It stays in the table above, where it is
plainly editorial.

Avoid parentheses, spaces, and `#` in any new example filename. The first two must be
percent-encoded in Markdown links; the last is a URL fragment delimiter and silently truncates
direct links.

---

## Known Issues

**None open.**

Every example in this folder validates against
[`../../OAC-CID-v0.9.schema.json`](../../OAC-CID-v0.9.schema.json), declares the metadata
Table 7.2-1 marks as required, and states nothing that contradicts its own data. All are accepted
by [`../../tools/validate-cid.py`](../../tools/validate-cid.py) with no error and no warning.

**Resolved on 2026-12-16** and recorded here so it is not re-reported. In
`OAC-CID-0.9-50V-100A-2500W-MixedDefinition.json`, `connectors[0].discrete_signals`, `PERST#`
declared `active_level` `ACTIVE_HIGH` while its name carried the active-low `#` suffix and it was
configured as an open-drain input with `default_state` `HIGH` and a 10 kΩ pull-up to 3.3 V — the
arrangement of an active-low reset. Nothing in the schema caught it: `signal_name` is free text and
`active_level` is an independent enumeration, so the file was structurally valid and said two
different things. The signal now declares `ACTIVE_LOW` with `default_state` `LOW`, which is what the
rest of its own description already implied. `validate-cid.py` reports this shape as a warning, so
it cannot return unnoticed.

**Resolved on 2026-12-16** and recorded here so it is not re-reported: `REFCLK1` in the
mixed-definition example was declared `REFCLK_DIFF` with neither `pin_positive` nor `pin_negative`,
which made it the one file in the folder the schema rejected. It now declares the pin pair `J9` /
`I9`, alongside `REFCLK0`'s `M9` / `L9`; no pin in the file is used twice.

The two original examples — the profile-reference and mixed-definition files — previously carried
two conformance defects against the v0.9 specification, both confined to the `metadata` object and
both **corrected on 2026-12-15**. Their `metadata` objects held only a `description`, with neither
of the two revision fields Table 7.2-1 marks as Required — at the time spelled `schema_version` and
`oac_spec_revision`, renamed in the 2026-12-16 revision to `oac_cid_spec_revision` and
`oac_base_spec_revision`; they now
declare `0.9` for each, which is the revision the rest of the folder is built to and the revision
CID check 12 compares a slot against. Their descriptions also read "645W OPL-EMG" while the declared
`opl_emg_w` was `625`; the free text now states 625, which is the value that always governed.

The structural content of both examples — connector declarations, pin maps, profile references, and
power envelopes — was correct throughout and was not touched by either correction.

---

## Related

- [Template](../../templates/v0.9/) — blank annotated starting point
- [Connector Profiles](../../profiles/) — the profiles referenced here, both still under review for ratification
- [CID Editor](../../tools/interactive/oac-cid-editor/) — load either file to inspect it visually
- [OAC Insertion, Discovery and Initialization Emulator](../../../tools/interactive/oac-insertion-discovery-initialization-emulator/) — run either file against a baseboard capability declaration and an SCD Definition. Load the profiles above into its Controller Profile Library first, or the profile references here will not resolve
- [SCD Examples](../../../scd/examples/) — matched CID + Definition + Assignment triples
