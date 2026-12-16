# Example Baseboard Configurations

**Format:** `oac_baseboard_config` schema version **0.9**
**Consumed by:** [OAC Insertion, Discovery and Initialization Emulator](../README.md)

Three worked virtual baseboards. Each describes a slot an OAC can be seated into — what the slot
supplies, what its connectors are wired for, and what the upstream management controller knows.
Load one with **Load Config** before loading any OAC file. The OAC Metadata file follows the
configuration, and the CID and the SCD Definition follow that.

## Why a baseboard needs its own format

A slot is not a card. The emulator previously asked for a CID-shaped file standing in for the
baseboard, which worked arithmetically and misled conceptually: a CID is a Capability and
Identification Document *an OAC publishes about itself*, and a baseboard publishes no such thing.
The configuration here is written in the baseboard's own vocabulary — platform identity, slot
budget, connector wiring, controller capability — and the emulator projects it into a comparable
shape only at the moment the compatibility engine needs one.

The practical consequence is that the configuration carries facts a CID has no place to put. The
slot identifier is the clearest case: `ocp.slot_id` is a platform fact, so it is set here once and
flows automatically into every Assignment the controller composes for that slot.

---

## The Three Examples

### `OAC-BASEBOARD-0.9-Example1-MultiConnector-2500W-100A.json`

A general-purpose three-connector slot: +50V, 100A connector class, 2500 W budget, 625 W emergency
reserve, slot 1. CONN0 and CONN2 are wired pin by pin; CONN1 is declared by profile reference. The
controller carries the complete published profile library, so a card arriving at this slot may
declare its connectors either way.

Pair it with the Triple C CID and SCD Definition. The run reaches Operational State O5, and the
Assignment carries `ocp.slot_id = 1` together with per-connector link subdivision for the two
PCIe groups that share the name `pcie_primary` across different connectors.

### `OAC-BASEBOARD-0.9-Example2-HighPower-5000W-125A.json`

A high-power single-connector accelerator slot: +50V, 125A connector class, 5000 W budget, 1250 W
emergency reserve, slot 0. It declares a transient envelope of its own rather than relying on the
Specification §10.1.4 default, and CONN0 is declared by profile reference instead of pin by pin,
which is the path the profile library exists to serve.

Its controller recognises both `ocp` and `pen.32473`, so a vendor-namespace field in a Definition
is answered here rather than skipped. Pair it with either the Triple A CID (profile-declared) or
the Triple B CID (explicitly declared); both fit inside the budget. Triple B is the pairing that
shows the vendor field being assigned.

Note what the budget does in the Assignment: the slot offers 5000 W but both cards declare an
OPL-MAX of 2500 W, and `ocp.max_power_w` is composed at 2500 W. The lower of the two figures
governs, and the Platform Policy row says which side supplied it.

### `OAC-BASEBOARD-0.9-Example3-NoProfileLibrary-2500W-125A.json`

A controller holding **no profile library at all**: +50V, 125A, 2500 W, slot 5, CONN0 wired pin by
pin. Its namespace list is `ocp` only.

This is the instructive one. Paired with the Triple B CID, which declares its connector
explicitly, it reaches O5 normally and composes `ocp.slot_id = 5`, with the vendor field skipped
because the controller does not recognise `pen.32473`. Paired with the Triple A CID, which
declares `connector_profile: "OAC-PROF-CONN0-PCIeGen6-x16-IN-v1"` and therefore carries no pin map
of its own, the controller has no way to resolve the identifier: the sequence stops at CID check 6,
the SCD Definition is never retrieved, no Assignment is composed, and the acceptance sensor stays
at state 3, Not Configured.

An empty library is a legitimate platform, not a broken file. It is the fastest way to see that a
profile reference is a dependency on controller firmware and not a self-contained declaration.

---

## Pairings at a Glance

| Baseboard | CID / Definition | Outcome |
|-----------|------------------|---------|
| Example 1 | Triple C | O5 · state 1 · `slot_id` 1 · two subdivision fields |
| Example 2 | Triple A | O5 · state 1 · `slot_id` 0 · budget capped at 2500 W |
| Example 2 | Triple B | O5 · state 1 · `slot_id` 0 · `pen.32473` field assigned |
| Example 3 | Triple B | O5 · state 1 · `slot_id` 5 · `pen.32473` field skipped |
| Example 3 | Triple A | Stops at CID check 6 · state 3 · no Assignment |
| Any of the three | `OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json` | **Not inserted** · keying mismatch · a `+12V` card against a `+50V` slot |

**Example 1–3** are the baseboards in this folder. **Triple A–C** are the matched CID, Definition
and Assignment sets in [`../../../../scd/examples/`](../../../../scd/examples/), which that folder's
README names the same way. The two series were both called Example A, B and C until 2026-12-16, and
the last row above is the reason that mattered: the keying demonstration needs a `+12V` card, and
the only one in the repository was reading as a sibling of the `+50V` set it has nothing to do with.

Profiles live in [`../../../../cid/profiles/`](../../../../cid/profiles/).

---

## Document Structure

The root key is `oac_baseboard_config`. Under it:

`metadata` carries `schema_version` (the configuration format, 0.9), `oac_spec_revision` (the Base
Specification revision the slot is built to, which CID check 12 compares against), an integer
`config_revision`, and a free-text `description`.

`identity` carries `platform_name`, an integer `slot_id`, and a `slot_label`. The slot identifier
is the value assigned to `ocp.slot_id`; changing it changes every Assignment composed for the slot.

`slot` carries `voltage`, `connector_type`, `opl_max_w`, `opl_emg_w`, and an optional
`excursion` array of `{ interval_us, ratio_max }` points. Omitting `excursion` means the slot
supports the full §10.1.4 envelope, which is what a conformant slot is required to tolerate — it
does not mean the slot supports no transients. Ratios are normalized against this document's own
`opl_max_w`, so they are never directly comparable to a CID's ratios; the emulator converts both
sides to watts before comparing.

`voltage` now carries a second consequence. It also fixes the slot's **voltage-class mechanical
key** — the clocking of the D-shaped alignment pins, which Base Specification Section 7.9.3.1
defines as either the *12V OAC Configuration* or the *50V OAC Configuration*, and which Table 3,
the Connector Callout Table, calls the *"E" Keying* and *"A" Keying* parts respectively. The two
are separate Amphenol part numbers, not two settings of one part, and Figure 44 shows the letter
cast into the guide-module body. There is no keying field in this format and there is no keying
control in the dialog, because the key is a property of the part and `voltage` already states the
fact it encodes. A settable key would let a configuration describe a slot that cannot be built: a
connector cut for one class with pins clocked for the other. **All three examples below are `+50V`
slots** — so all three are "A" keyed — and pairing any of them with a `+12V` card,
`OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json` being the one in the repository, demonstrates the keying
refusal.

The pins themselves are not configurable in any sense. §7.9.3 fixes their coordinates: one on
assembly DATUM-D immediately west of CONN0, one 132.60 mm east of it immediately east of CONN6, and
those locations *"shall not vary based on adapter function, connector population, or I/O
configuration."* Setting `connectors` to fewer than seven changes which receptacles the emulator
draws; it never moves a pin.

The rail is named `voltage` here and `input_voltage` in a CID, and the asymmetry is deliberate. The
slot supplies that rail; it does not consume it, so calling it an input on the baseboard side names
it from the wrong end of the connector. For an OAC it genuinely is an input, so the CID keeps
`power.primary.input_voltage` unchanged. The emulator reconciles the two vocabularies at the single
point where the configuration is projected into its CID-comparable capability view, which is also
the only place either name needs to be known.

`connectors` is an array. Each entry carries an `id` from `CONN0`–`CONN6` or `CABLE`, a `populated`
flag, and an `impedance_ohm` figure. A populated connector then declares **either** a
`connector_profile` naming a profile in the library, **or** its own `high_speed_lanes`, `clocking`,
and `discrete_signals` — never both. This mirrors Specification Section 8.2, which makes the two
mutually exclusive on the card side for the same reason: a profile is not a set of defaults to be
partially overridden.

`controller` carries `recognized_namespaces`, the list of identifier namespaces this controller's
firmware understands, and `profile_library`, an array of `{ "oac_connector_profile": { … } }`
entries. A field whose identifier falls outside the recognised namespaces is skipped during
composition under SCD Specification Annex B step 3d. `ocp` must be present — a controller that does
not recognise it can supply no OCP-defined field at all.

## What the Emulator Refuses to Commit

The configuration dialog validates before applying, and these are rejected outright: a negative or
non-integer slot identifier; a budget of zero or less; an emergency reserve above the budget; a
slot with no connectors; a connector identifier used twice; a populated connector declaring neither
a profile nor a protocol group; a profile reference naming something absent from the library; a
protocol group with no name or no lanes; a transient envelope switched on with no intervals in it;
and a namespace list that has dropped `ocp`.

---

## Editing and Round-Tripping

**Configure Baseboard…** opens the full editor. **Export Config** writes the running configuration
back out in this same format, so the intended workflow is to load one of these, adjust it in the
dialog, and export the result under a new name. A load-export cycle preserves content and key
order exactly — the profile library is written sorted by identifier, and nothing is reordered on
import. Whole-numbered ratios are the one cosmetic exception: these files follow the repository's
two-decimal convention and `3.00` re-exports as `3`, which is the same number.

Changing the configuration after a run clears the screen. Results produced against a slot that no
longer exists would otherwise sit there reading as current.

---

## Status

These are **illustrative examples**, not ratified reference platforms. The configuration format
itself is a tool input, not a specification artifact — it carries no OCP standing and is not
referenced by the OAC Base Specification. The CID and SCD artifact schemas it pairs against are
v0.9; the insertion sequencing the emulator animates tracks v1.0-Draft and is unratified.
