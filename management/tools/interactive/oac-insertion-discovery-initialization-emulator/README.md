# OAC Insertion, Discovery and Initialization Emulator

**File:** `OAC-Insertion-Discovery-Initialization-Emulator.html`
**Type:** Interactive simulation — no external dependencies, no network access
**Artifact schema versions:** Metadata 0.9 · CID 0.9 · SCD 0.9
**Sequencing model:** OAC Base Specification **v1.0-Draft** §10.2.6 and §10.2.7
**Location:** `management/tools/` — cross-artifact tooling, filed above the artifact folders rather than inside any one of them

## Purpose

An animated simulation of seating an OAC into a baseboard slot and running the full
initialization sequence, from mechanical seating in an unpowered slot through to Operational
State O5. Configure the virtual baseboard, load the OAC Metadata file, the OAC CID and the OAC SCD
Definition, then start the sequence and watch it run with a timestamped event log. The PDR
repository the controller walks is shown alongside, filling in as the walk reaches each record. The
Assignment the controller composes is shown and can be exported.

The tool is a teaching aid, not a conformance tester. It models what an upstream management
controller does and what the OAC does in response, so that the ordering constraints are visible
rather than inferred.

### A note on the name, and on where this folder sits

This tool was the *CID* Insertion Emulator until 2026-12-15. It was renamed because the name had
stopped describing it: the v1.0-Draft rework added SCD Definition conformance, Assignment
composition, Assignment validation, and the SCDA Acceptance State Sensor, and all of those are
evaluated before `OAC_PWR_EN` is modelled. The CID is now one of four things checked, not the whole
of what the tool does.

It moved out of `management/cid/tools/interactive/` on the same date, for the same reason the name
changed. The tool reads an OAC Metadata document, a CID and an SCD Definition, composes an SCD
Assignment, and walks the PDR repository of the [OAC PDR Reference](../../../pdr/). Exactly one of
those is the CID, so filing the tool under the CID artifact had become a statement the tool no
longer supported. It now sits in `management/tools/`, one level above the artifact folders, and
reaches each of them symmetrically.

The CID Editor and the Compliance Logic diagram did **not** move. Both are CID-only — one edits
CIDs, the other draws the twelve CID compatibility checks — and both remain in
[`../../../cid/tools/interactive/`](../../../cid/tools/interactive/).

The folder was renamed once more on 2026-12-16, to match the HTML filename and the title the tool
displays. Folder, file and display name had drifted apart across two earlier changes and now agree.
Keeping *Insertion* in the name became the clearly right call on the same day, because mechanical
keying arrived and made insertion a gate that can fail — a wrongly keyed OAC never seats at all,
and that is now the first thing the tool can show you.

Three paths are therefore stale and none of them exists:

| Stale path | Retired |
|---|---|
| `management/cid/tools/interactive/oac-cid-insertion-emulator/` | 2026-12-15, renamed |
| `management/cid/tools/interactive/oac-insertion-emulator/` | 2026-12-15, moved |
| `management/tools/interactive/oac-insertion-emulator/` | 2026-12-16, renamed |

The current path is `management/tools/interactive/oac-insertion-discovery-initialization-emulator/`,
and "Insertion Emulator" remains the short form used in surrounding documents.

---

## Two Gates, Not One

This is the single most important thing the emulator exists to show. Base Specification
v1.0-Draft §10.2.6.2 requires **both** of the following before the slot is energized:

1. CID-based compatibility validation succeeds, and
2. the SCDA Acceptance State Sensor reports **state 1, Valid Configuration**.

A v0.9-era mental model jumps from "the CID checks passed" straight to asserting `OAC_PWR_EN`.
That model is wrong under v1.0-Draft: an entire mandatory configuration phase sits between those
two events, and a card whose CID is perfectly compatible will still sit unpowered if its
Assignment is rejected or incomplete.

These are the two gates the title means, and they are requirements on the platform. The word turns
up once more below, for the order in which the loaders open — the slot before the metadata file,
the metadata file before the CID and the Definition. That is a teaching device in the user
interface, built to mirror the order in which a controller comes by its inputs. It is not a third
energization gate, and the two should not be read together.

---

## How to Use

1. **Configure Baseboard…** — define the slot, or **Load Config** to start from a worked example
   in [`baseboards/`](baseboards/). This is a prerequisite; every OAC loader stays shut until it is
   done.
2. **Load OAC Metadata (`oac_metadata`)** — the role list. This is the first file the controller
   reads off the card and the only one it finds by name, so it is the first slot that opens and the
   two below it stay shut behind it.
3. **Load OAC CID (`oac_cid`)** — what the OAC requires.
4. **Load OAC SCDD (`oac_scdd`)** — the configuration template the OAC publishes.
5. Optionally adjust the **Platform Policy** panel (see below), which appears once the SCDD loads.
6. **Seat OAC and Start Sequence**.
7. Watch the animation, the event log, the PDR repository panel, and the SCDA Acceptance State
   Sensor card.
8. **Export SCDA** writes the composed Assignment to a `.json` file; **Export** or **Copy** in the
   Event Log header keeps the whole run as a `.txt` file or on the clipboard; **Export Config**
   writes the baseboard back out.
9. **Reset Simulation** clears the run. The configuration and the loaded files are kept.

The numbered order above is the order the work is done in, which is not the order the panels appear
in. **Simulation sits at the top of the left column**, above the Virtual Baseboard and the file
loaders it depends on, and stays pinned there as the column scrolls. The three controls are what a
reader comes back to between runs, and the panels below them grow: Platform Policy adds a row per
field the loaded Definition declares, so with a large SCDD the Start button would otherwise be
pushed out of view by the very file that was loaded in order to press it. The button being disabled
at the top of the page is not a dead control — it is the statement that the slot is not configured
yet.

All four inputs are required. There is no branch in which the sequence proceeds on the CID alone
and still reaches `OAC_PWR_EN`, so the Start button stays disabled until all four are present. The
loaders reject a file loaded into the wrong slot — an SCD Definition dropped into the CID slot is
refused by name rather than silently misparsed, and so is a metadata file dropped into either.

The metadata slot is not a convenience. The CID and the Definition are opened with a
`FileIdentifier`, and the only place an upstream management controller obtains one is the metadata
file's role list; locating the CID by a predefined file name is prohibited by v1.0-Draft
§10.2.7.1.5. Opening the CID slot before a metadata document had been read would model a controller
that had already guessed. The loaded document is read, not just counted: its three identifiers are
the values the PDR panel shows on the File Descriptor records and the values the event log quotes
in every `DfOpen`. Load a different metadata file and the whole walk renumbers.

The metadata document is validated as it loads, against Specification Section 7.4 — root key, the
three mandatory roles, the fixed file names, and identifiers that are present, `uint16` and
**distinct**. A document whose `scdd` and `cid` share an identifier is refused at the slot rather
than narrated as a run outcome, because that is an authoring error rather than a card that failed.
A role the tool does not recognize is passed over and counted in the slot line, which is what
Section 5.2 asks of a controller and what lets a later revision add a fourth role without stranding
one written today. Absent is malformed; unrecognized is not.

Reconfiguring the baseboard after a run clears the screen. Results produced against a slot that no
longer exists would otherwise sit there reading as current.

### Reading the event log

The on-screen log runs **newest first**. It is read while the sequence is still playing, so the line
that just arrived is the one worth having under the eye, and the timestamps carry the true order
either way. The exported `.txt` runs the other way, chronologically oldest first, because a log read
afterwards as a document wants to run forward in time. The export header states its order.

### Keeping the event log

The Event Log panel header carries **Copy** and **Export** controls, and the Simulation panel keeps
its **Export Event Log** button. The duplication is deliberate: the Simulation panel is on the
opposite side of the window from the log, and a reader who has just watched a sequence and wants to
keep the record is looking at the log, not at the run controls.

**Export** writes a `.txt` — a header block giving the export time and the order, then one line per
event as `[seconds]  [TYPE]  message`. **Copy** puts the identical text on the clipboard, which is
the shorter path when the destination is a ticket or a message rather than a file. Both are built
from one function, so a pasted log and a saved log cannot disagree about what the run said.

The two header controls are disabled until there is something to keep. The Simulation panel's button
stays enabled and says so if the log is empty, because it sits among the run controls where an empty
log may simply not have been noticed yet.

Copying from a page opened directly off the filesystem does not go through `navigator.clipboard`: a
`file://` page is not a secure context, so that API is usually absent rather than merely failing.
The control falls back to a hidden selection, and if the browser refuses that too it says
**Press Ctrl+C** rather than reporting a copy that did not happen.

---

## The Virtual Baseboard

The slot is **configured**, not loaded from a card-shaped file. A management controller knows its
own platform long before any card arrives, so the emulator asks you to establish the slot first and
keeps all three OAC loaders shut until you have. Clicking any of them before then says why.

The reason is not sequencing theatre. The CID is *evaluated against* the slot, and the Assignment
is *composed from* platform values the slot supplies. Neither operation has an input until the
configuration exists.

Earlier builds asked for a baseboard JSON in `oac_cid` form. That worked arithmetically and misled
conceptually: a CID is a Capability and Identification Document an OAC publishes about itself, and
a baseboard publishes no such thing. The configuration is now written in the baseboard's own
vocabulary — platform identity, slot budget, connector wiring, controller capability — and
projected into a CID-comparable shape only at the point the compatibility engine needs one. That
projection is one function, and it is the only place the two shapes meet. Every compatibility
check, profile resolution, and `cid_binding` resolution reads the projection and never sees the
configuration format at all.

The practical gain is that the configuration carries facts a CID has nowhere to put. `ocp.slot_id`
is the clearest: it is a property of the slot, set once, and it flows into every Assignment
composed for that slot.

**Configure Baseboard…** opens the editor. **Load Config** and **Export Config** read and write the
`oac_baseboard_config` format. The format, its validation rules, and three worked examples are
documented in [`baseboards/`](baseboards/).

---

## The Controller Profile Library

The library lives inside the baseboard configuration, in `controller.profile_library`. It holds
the connector profiles this platform's upstream management controller firmware recognises, and it
is what a CID's `connector_profile` reference is resolved against.

This matters because a profile reference and an explicit signal declaration are **mutually
exclusive** per Specification Section 8.2 — a profile is not a set of defaults to be partially
overridden. A connector declared by profile therefore carries no `high_speed_lanes`, `clocking`, or
`discrete_signals` of its own. If the controller cannot resolve the identifier, it has no pin map to
check and no basis for a power decision, and the sequence stops at step 1.

Committing an empty library is a legitimate configuration and the quickest way to see that failure.
Profiles are added in the configuration dialog from [`../../../cid/profiles/`](../../../cid/profiles/);
the expanded and the `-minified` form both parse. A baseboard connector may itself be declared by
profile reference rather than pin by pin, and the same library serves both sides.

Two identifier classes behave differently in the real world, and the log distinguishes them:

- **`OAC-PROF-`** names an OCP profile the controller is expected to know from firmware. Nothing is
  fetched at runtime.
- **`VENDOR-`** names a profile the OAC publishes as a FRU File, which a real controller retrieves
  over the management interface. The emulator has no OAC to query, so those are loaded here too and
  the log says where a real controller would have got them instead.

A profile whose `applicable_conns` does not cover the connector referencing it produces a WARN
rather than a failure. The range form is understood: `CONN1-6` covers `CONN1` through `CONN6`, and
the bare `CONN` token covers any connector.

---

## The Platform Policy Panel

The SCDD is a *template*: it declares which fields exist, their types, their bounds, and what they
bind to in the CID. It does not contain values. The values come from the platform, and the Platform
Policy panel is where you play the platform.

One row appears per field the Definition declares. Rows come in two kinds.

**Rows the baseboard configuration already answers** are pre-filled, locked, and marked with their
provenance instead of an omit checkbox. These are platform facts, not policy choices, and letting
you contradict the configuration you just committed would only produce an Assignment no real
controller would compose. Two rows are in this class: `ocp.slot_id` from `identity.slot_id`, and
`ocp.max_power_w` from `slot.opl_max_w` capped at what the OAC declares — the marker says which
side supplied the figure when the two differ.

**Every other row** has a value control and an **omit** checkbox:

- **Omit** models SCD Specification Annex B **step 3d** — the controller encounters a field
  identifier it does not recognise and skips it. Whether a row starts omitted now follows the
  configuration's `controller.recognized_namespaces`: a field in `pen.32473` starts omitted unless
  that namespace is in the list. Configure a controller that knows the vendor's PEN and the field
  is answered; leave it out and it is skipped. This is the fastest way to produce a state 4 result.
- The initial power set points that you have not touched are **reseeded** from the CID and the slot
  each time the inputs change: `ocp.initial_power_max_w` from the lower of the budget and the CID's
  `opl_red_w`, `ocp.initial_power_min_w` from `opl_set_min_w`. These stay editable on purpose —
  they are a decision about how to bring a particular card up, not a property of the slot. Once you
  edit a row, it is yours and the tool stops touching it.

Omitting a field the Definition marks `required` does **not** cause a rejection. Per SCD
Specification §7.7 the OAC applies its default and reports state 4, Missing Configuration. The
emulator says so explicitly, because "required" reads like "mandatory or reject" and it is not.

---

## What the Sequence Shows

### Mechanical seating — slot unpowered

The OAC does not support hot insertion or hot removal. The animation is **mechanical seating into
an unpowered slot**, not a hot-plug event. Nothing in the O-state sequence happens until the
platform applies +12V_AUX.

Two things sit beneath the drawing. **About this drawing** is a collapsed disclosure holding the
full account of the geometry, of which parts are read from your documents, and of the voltage-class
key; it is closed by default, so the drawing keeps the panel, and it opens in place when you click
it. A disclosure is used rather than a hover tooltip deliberately — this text is meant to be read
*alongside* the drawing, sometimes for a while, and hover text cannot be selected, cannot be copied,
is unreachable on a touch screen, and vanishes the moment you look back at the thing it describes.
Directly below it is the **status banner**, which is where a run's verdict appears.

The drawing is a side elevation whose geometry is taken from the Base Specification mechanical
figures rather than invented. Reading west to east: the **bulkhead bracket** stands at the west
edge carrying the three status LEDs and its two mounting tabs; the **power connector** sits on the
busbar centerline, 122 mm east of the board's west edge, drawn as the specification draws it — two
blades in one housing, the west blade +12V or +50V and the east blade GND, with the key at the
bottom centre; the **high-speed connector field** follows, seven positions labelled CONN0 through
CONN6 running west to east at the published placement pitch, with **CONN0 at four pair by eleven
columns and CONN1 through CONN6 at four pair by eight**; and the **MQD manifold** fills the
cutout at the east end, its west face on the cutout wall at 336 mm and its top tucked under the
cutout ceiling, spanning 96 mm to 122 mm in height, fed by two hoses off the cold plate, with its
two quick disconnects hanging from its underside into the void the cutout leaves. The board
outline itself is the stepped profile of the mechanical drawing, 400 mm by 178 mm: steps in the
top edge at 8 mm, 32 mm, 363 mm and 386 mm, and the **MQD cutout** removing the lower east
corner, where the right edge steps in to 336 mm below a height of 125 mm. Nothing on the card
extends past the east edge.

**Both connector fields are drawn from the documents in hand.** The receptacles are the positions
the committed baseboard configuration wires, and the card's connectors are the positions the
loaded CID declares. Positions keep their true pitch, so an omitted one leaves its gap rather than
closing it up — a CID declaring CONN0 and CONN3 draws the space where CONN1 and CONN2 would be. A
position a document declares but marks `populated: false` is drawn as an empty housing with no
contacts, because giving it contacts would claim signals the document does not declare.

Reading the two together is the point. A card connector sitting over bare baseboard is a connector
the slot does not wire; a receptacle with no connector above it is slot capacity the card does not
use. Both are visible at a glance, and both are states the compatibility checks go on to report in
words.

Until a slot is configured and a CID is loaded, both fields show all seven positions. That is not
a claim about any particular card — before either document arrives the form factor is the only
thing known.

The drawing is hand-authored inline SVG — no raster images, no external files, and no content
copied out of the specification document. It scales with the panel, so the card, the bracket and
the receptacles hold their positions relative to the board edges at any width.

### Voltage-class mechanical keying

Two **D-shaped alignment pins** stand on the baseboard flanking the high-speed field, and the card
carries the two mating sockets. The west pin sits on assembly DATUM-D, immediately west of CONN0;
the east pin is 132.60 mm east of it, immediately east of CONN6. They are drawn taller than the
power connector for a reason §7.8 states directly: *"The alignment pin interfaces shall achieve
initial engagement before either the OAC MQDB-04 connectors contact the manifold or the OAC power
connector contacts the busbar receptacle."* Everything below follows from that ordering.

Note that **two** mating events are being ordered against the pins, not one. The MQDB-04 connectors
are the blind-mate quick disconnects that carry coolant into the manifold on a direct-liquid-cooled
card (§7.7.3, Table 6) — they are not a power interface, and an air-cooled OAC carries none at all.
Power crosses separately, at the OAC power connector and the busbar. The pins reach initial
engagement ahead of **both**, which is what lets the keying gate act before any coolant or
electrical connection is made.

> **If you are reading v0.9 Final,** page 74 carries this sentence without the commas that separate
> its two clauses, so it reads as though *"MQDB-04 power connectors"* mated with *"busbar
> receptacles"* — one interface, under the wrong name. §7.9.3 had the same ambiguity. The
> workstream corrected both in the **v1.0 draft on 2026-12-16**; the requirement itself is
> unchanged. This tool follows the corrected wording.

**Those two positions never move.** The connectors beside them are data-driven in this drawing —
the receptacles are the ones the baseboard wires, the card's are the ones the CID declares — but
the pins are deliberately not, because §7.9.3 forbids it: the pin locations *"are fixed and shall
be implemented at the specified coordinates on all compliant adapters and chassis designs"*, they
*"shall not vary based on adapter function, connector population, or I/O configuration"*, and
*"alignment pin positions shall not be relocated to improve proximity to, or alignment with, a
reduced connector population."* Load a document that declares only CONN0 and the east pin still
stands out at full width, with bare board between. That gap is the point.

Each pin is a cylinder with a flat ground on one side, and §7.9.3.1 makes the angular orientation
of that flat — its clocking — the thing that differentiates voltage class. In this side elevation
the flat reads as a chamfer on one top corner, west for 12V and east for 50V. A **square pin marked
with a dash means no voltage class is known yet**; an orientation has not been established and
drawing one would be a claim.

**The specification names these two things twice, and the tool uses both names.** §7.9.3.1 names
the *configurations* — **12V OAC Configuration** and **50V OAC Configuration** — and then sends you
onward: *"Alignment pin and socket part numbers are specified in OAC Compatible Connector Part
Numbers and Placement."* That is Table 3, the Connector Callout Table, which names the *parts*, and
that is where the letters live:

| Table 3 row | Keying | Amphenol header | Amphenol receptacle |
|---|---|---|---|
| Alignment Pins – 50V | **"A" Keying** | 10203047-101LFC | 10203046-101LFC |
| Alignment Pins – 12V | **"E" Keying** | 10203047-105LFC | 10203046-105LFC |

So **50V is the "A" key and 12V is the "E" key**, and they are different part numbers rather than
different settings of one part. Figure 44 shows the letter cast into the guide-module body, which
is how the two are told apart on a bench, so the drawing puts that letter outboard of each pin and
the panels and log read, for example, *50V OAC Configuration ("A" Keying)*. Internally the tool
still works in `12V` and `50V`, because the voltage is the fact and the letter is the marking.

Table 3 note 7 is worth reading alongside this, quoted as printed: *"OAC alignment pins server
\[sic] two purposes. (1) To aid in the alignment and proper seating of the multiple OAC interfaces
within a chassis. (2) To designate that a card is either 50V or 12V compatible."* Alignment first,
keying second — the same part doing both jobs is why the keying gate happens to be the first thing
that can fail.

**Neither document carries a keying field, and neither should.** The key is a property of a part,
and both sides already publish the fact it encodes: the baseboard configuration declares its slot
voltage, and the CID declares `power.primary.input_voltage`. So the emulator derives the key on
both sides rather than asking you to state it. There is one fact here, read twice — which is also
why a keying mismatch and a CHECK 1 voltage mismatch can never disagree in this tool.

Press **Seat OAC and Start Sequence** and the card descends to the position where the pins have
entered but neither the MQDB-04 connectors nor the power connector has made contact, and the keys
are compared there:

| Slot key against OAC key | What happens |
|---|---|
| Both the same class — `50V`/`50V` or `12V`/`12V` | The pins enter their sockets, seating continues, and the run proceeds to O0 → O1. |
| Opposite classes — `50V`/`12V` or `12V`/`50V` | The pin does not enter the socket. The card is **withdrawn to the unseated position** and the run ends immediately. |
| Either side undetermined | The gate cannot be evaluated. Seating continues with a warning, and the programmatic voltage check is the only safeguard left. |

On a mismatch the drawing turns the pins, the sockets and both labels red, the card animates back
to unseated, and the banner reads **NOT INSERTED — Mechanical Keying Mismatch**. Nothing else
happens: `OAC_PRSNT[0:6]#` is never grounded, no rail is energized, no MCTP endpoint appears, the
PDR walk never starts, and none of the twelve CID checks run. The log is ten lines long. That
brevity is the lesson — the physical gate acts ahead of every management transaction the rest of
this tool exists to show.

**Why the programmatic check still matters.** Because both keys are derived from voltage here, a
mismatch always fires before CHECK 1 and CHECK 1 is never reached. Do not read that as CHECK 1
being redundant. §7.9.3 deliberately pairs the mechanical safeguard with a programmatic one: *"If
mechanical keying mechanisms fail and the evaluation of the OAC Connector Interface Definition
determines that the slot cannot support the adapter's primary power requirements, the slot shall
not be energized."* Keying is what should stop a wrong card; CHECK 1 is what stops it when keying
has been defeated, damaged, or adapted around. An implementation that skipped the voltage check
because "the connector cannot physically mate" would be conformant right up until the day it was
not.

To see the mismatch path with the files already in this repository, configure any of the three
example baseboards — all three are `+50V` slots — and load
`OAC-CID-0.9-12V-100A-600W-Excursion-AtCeiling.json`, which is a `+12V` card.

### Management initialization, O0 to O3

`OAC_PRSNT[0:6]#` grounds on seating (O0 → O1). +12V_AUX is applied, standby rails come up, the OAC
answers `OAC_AUX_PWR_GD` (O2). `OAC_MC_RST#` deasserts, the management controller boots and enables
MCTP/PLDM, asserts `OAC_MC_RDY`, the baseboard enumerates the OAC Management USB 2.0 interface on
CONN0 and establishes MCTP/PLDM (O3).

Per v1.0-Draft §10.2.7.1.1, gating +12V_AUX on `OAC_PRSNT[0:6]#` is **optional** — a platform may
provide +12V_AUX continuously. The log says so, because reading the presence edge as a hot-plug
trigger is the most common way to misread this phase.

### Steps 0 through 6 — the management file exchange

The order is normative; v1.0-Draft §10.2.7.1 states the operations occur in the order given.

| Step | What happens | Failure behaviour |
|------|--------------|-------------------|
| 0 | Walk the **PDR repository**, match `FileName` to find the **Metadata file** — the only management file located by name — retrieve it, and resolve the `cid`, `scdd`, and `scda` roles to `FileIdentifier` values | Terminates |
| 1 | Retrieve and evaluate the **CID**: the 12 compatibility checks below | Terminates. The SCDD is never retrieved; the sensor stays at state 3 |
| 2 | Retrieve the **SCDD** and check its **Definition conformance** against the CID | Terminates at Annex B step 3a; sensor stays at state 3 |
| 3 | Resolve `cid_binding` objects and compose the **SCDA** | — |
| 4 | Write the SCDA — `DfOpen` (write, exclusive) / `DfWrite` / `DfClose` | — |
| 5 | The OAC **validates** the Assignment against §11.3.1 and updates the sensor | — |
| 6 | Read the **SCDA Acceptance State Sensor** back — the acceptance gate | Terminates unless state 1 |

Step 0 is partly functional. The emulator is handed files directly rather than transferring them,
so the `DfOpen`/`DfRead`/`DfClose` exchanges are narration — but the metadata file itself is loaded,
parsed and read, and the three `FileIdentifier` values the rest of the run quotes come out of it
rather than out of the tool. The step is shown in full because a reader who sees the CID appear
from nowhere will carry away the wrong model of how it was found. Bypassing Metadata discovery to
locate the CID by a predefined filename is prohibited by §10.2.7.1.5. See
[`../../../metadata/`](../../../metadata/).

Steps 1 through 6 are **functional**. The CID checks, the Definition conformance checks, the
composition, the nine validation checks, and the resulting sensor state are all computed from the
files you load.

### The PDR repository panel

The panel below the status banner is the OAC's PDR repository as the
[OAC PDR Reference](../../../pdr/) lays it out: fifteen records — two Entity Association PDRs,
then a File Descriptor PDR and its sensors for each of the four management files. It is drawn in
full and dimmed before the run starts, because the repository is a property of the card rather than
of the run. The records exist whether or not a controller has read them, and showing an empty panel
until the sequence began would suggest the controller creates them. Rows light up as the walk
reaches them and the row being worked on is highlighted, so the panel reads as a traversal rather
than as a table that was filled in ahead of time.

Two of the values shown are not the Reference's to fix, and the panel takes both from live data.
Each file's `FileIdentifier` is read out of the metadata document you loaded — that is the whole
point of the metadata file — and each **File Size Monitoring Sensor** reads the real byte count of
the document in hand, the Assignment's included once it has been composed. Where no document has
been loaded for a record the panel falls back to the Reference's example size and marks it with
`~`; an identifier the metadata file did not supply is marked `*`, as the Reference marks every
implementation-chosen value. The metadata file's own identifier is always marked, because the
document does not describe itself and a controller never needs it as a value — it reads it off the
record it just matched.

**The walk has exactly one entry point, and it is a string.** The controller knows no identifier
when it starts. It matches `FileName` against the `PDRType` 30 records, finds `OAC_METADATA.json`,
opens the file that record identifies, and reads every remaining identifier out of its content.
That one row is shaded differently from the rest for this reason. Every step after it follows an
identifier the previous step produced, and a sensor is bound to its file by
`EntityInstanceNumber`, never by adjacency in the table.

Nothing in the walk reads a record handle to decide what a record is, and the note under the panel
says so. The Reference's Sections 3 and 4 are explicit: handles are neither normative nor required
to be contiguous or ordered, and an upstream management controller shall not infer a record's
content from its handle nor assume any ordering of the repository. The handles shown are the
Reference's worked example and their contiguity is a readability convenience, not a pattern to
copy. An emulator that quietly keyed on them would teach the opposite of what its own panel says.

The record types are colour-keyed — **EA** Entity Association (`PDRType` 15), **FD** File
Descriptor (30), **NS** Numeric Sensor (2), **SS** State Sensor (4) — and each row's detail line
carries the fields the Reference fixes for it. Worth noticing while reading it: all four File
Descriptor PDRs set `SuperiorDirectoryFileIdentifier` to `0xFFFF`, so neither association is a file
directory and the management files are a flat set; the Metadata, CID and Definition are **Fixed
Length Files**, whose `FileMaximumSize` is the exact transferred size rather than a bound; and the
Assignment alone is a **Regular File**, the only one whose record advertises write capability and
the only one with a fifteenth record behind it — the **SCDA Acceptance State Sensor**, which is the
energization gate rather than a file state.

The panel is informative throughout, as the Reference itself is. It describes nothing the emulator
enforces.

### Primary power enable, O3 to O5

The ordering here is drawn deliberately, because the natural wrong guess is to assert `OAC_PWR_EN`
first. The baseboard confirms both gates, **energizes the primary busbar at the CID-declared
voltage, confirms it present and in range, and only then** asserts `OAC_PWR_EN`. The OAC brings up
primary VRs and answers `OAC_PWR_GD`, which *is* O4. The accepted configuration **latches on the O3
to O4 transition**, and the latch is an OAC-side action. `OAC_PLT_RST#` deasserts, primary-domain
devices initialize, the baseboard enumerates them, and the slot reaches O5.

---

## SCDA Acceptance State Sensor

The sensor card mirrors DSP0249 State Set 15. Exactly one state is lit at any time.

| State | Name | Meaning in the emulator |
|-------|------|-------------------------|
| 1 | Valid Configuration | Assignment accepted, every required field supplied, no sentinel held in an in-effect field. The **only** state on which the controller may assert `OAC_PWR_EN` |
| 2 | Invalid Configuration | A §11.3.1 check failed. The Assignment is rejected **in whole** |
| 3 | Not Configured | No Assignment has been received. This is what you see when the sequence terminated at step 1 or step 2 |
| 4 | Missing Configuration | Accepted and applied, but one or more `required` fields were unsupplied and defaults were used |

State 2 says that a rejection occurred and **nothing about why**. The SCD Specification defines no
rejection vocabulary, and the emulator does not invent one — the diagnostic detail it prints
alongside is the emulator explaining itself, not a protocol field.

### The §11.4 floor rule

An OAC shall not report state 1 while holding a sentinel value in any field that is in effect.
"In effect" is decided by `applies_when`, a single-field equality test; a governing field shall not
itself carry `applies_when`, so there are no chains. Note that per §7.9 the §11.3.1 checks apply to
**every** assigned value, whether or not its field is currently in effect.

---

## CID Compatibility Checks

Step 1 runs 12 checks, in order, and the order is not arbitrary:

1. Primary input voltage match
2. Connector type (100A/125A) compatibility
3. OPL-MAX power budget
4. OPL-EMG declaration
5. Declared power excursion profile
6. **Connector profile resolution**
7. Per-connector impedance match
8. High-speed lane protocol, direction, minimum lanes
9. Required lane pin assignments (derived from `minimum_lanes`)
10. Required reference clock parameters
11. Required discrete signal names and pins
12. OAC spec revision compatibility

Check 6 has to precede checks 8 through 11, because those compare pin-level sections that a
profile-declared connector does not carry until the reference has been expanded.

### Notes on check 6

Its outcomes follow the [Compliance Logic](../../../cid/tools/interactive/oac-cid-compliance-logic/) diagram:

- **FAIL** — an `OAC-PROF-` identifier the controller firmware does not recognise, with no explicit
  declaration on the connector to fall back to.
- **FAIL** — a `VENDOR-` profile FRU File not found, with no explicit declaration.
- **FAIL** — a populated connector declaring neither a `connector_profile` nor an explicit
  `high_speed_lanes` section (Specification Section 9.3).
- **FAIL** — a connector declaring **both**. Specification Section 8.2 makes them mutually exclusive.
- **PASS** — resolved, or the connector declares its sections explicitly instead.

Resolution applies to the baseboard's own connectors as well as the CID's — a slot may be wired by profile reference rather than pin by pin. It also feeds the SCD phase:
a protocol group declared inside a profile is a legitimate `cid_binding` target, so a Definition
binding into a profile-declared connector resolves when the controller holds the profile and fails
to resolve when it does not. That is the same behaviour `validate-scd.py` gets from `--profiles`.

### Notes on check 5

The excursion comparison is made in **absolute watts**, not ratio against ratio. Each document's
`ratio_max` values are normalized to its own `opl_max_w`, so two ratios drawn from documents with
different OPL-MAX figures are not comparable quantities. The emulator converts both sides to watts
at each interval before comparing.

A baseboard that declares no excursion profile is treated as supporting the full Base Specification
§10.1.4 envelope, because the Base Specification requires a conformant slot to tolerate any
conformant OAC. That envelope is **piecewise** — 3× up to 100 µs, falling logarithmically, 1× at
1 s — not a single formula.

A malformed OAC profile is **rejected, not budgeted against**. The intrinsic checks — entry count,
ascending intervals, ratios at or above 1.0 and at or below the piecewise §10.1.4 envelope,
monotonically non-increasing ratios — run first, and if any fails, the log records that the
transient budget was not evaluated rather than reporting a PASS the declaration did not earn.

The implied peak current is reported and not judged. The connectors' rated and derated figures are
*continuous* current, which is a thermal limit and is not comparable to a microsecond-scale average.

### Notes on checks 8 and 9 — protocol groups

`high_speed_lanes` is polymorphic: a single object, an array of objects, or absent. Both the CID
and the baseboard file may use any of those shapes, and the emulator normalizes all of them before
comparing.

Groups are paired **by name**, never by array position — an array index carries no meaning. Group
names are unique within a connector but not across the document, so the `(connector, name)` pair is
the key. The single-object form carries no `name` at all, and that is by design: names exist to
disambiguate groups *within an array*. It is still paired, but only when each side declares exactly
one group and so there is nothing to be ambiguous about, and it is logged under the bare connector
id — `CONN0`, not `CONN0.(unnamed)` — because printing a placeholder would report a field as
missing that the schema never asked for. Everything in checks 8 and 9 is reported per group, which
is why a connector carrying two protocol groups produces two sets of findings.

### Notes on checks 8 and 9 — `minimum_lanes`

`minimum_lanes` is **Optional**, and an OAC that omits it has not left information out.
Specification Section 7.4.3 reads: *"When absent, the OAC shall operate with any lane count the host
negotiates, down to the protocol minimum."* That is a complete statement of the card's tolerance, so
check 8 has no vendor floor to test and nothing it could use to block energization. The emulator
records a **PASS** — *"no vendor `minimum_lanes` floor declared — the OAC accepts any negotiated
lane count down to the protocol minimum"* — not a warning. Warning on it would drive every
conformant OAC that omits the field to a **DEGRADED** verdict for declaring exactly what the
specification allows.

Check 9 **derives** the required lanes rather than reading a flag. Lane objects carry no `required`
field; Section 7.4.3 states that the upstream management controller shall derive each lane's
required status from `minimum_lanes`. When the floor is *N*, lanes 0 through *N*−1 in **both**
directions form a contiguous required block, and every lane above it is a negotiated performance
lane whose pin assignment is not gated here. When no floor is declared, no lane is vendor-required
and check 9 has nothing to verify for that group.

---

## Terminal Outcomes

| Outcome | Meaning |
|---------|---------|
| **NOT INSERTED** | Voltage-class mechanical keying prevented engagement. The card returns to unseated and the run ends before O0. No sensor state is reported, because no management transaction took place |
| Terminated at step 1 | CID-based compatibility validation failed. Sensor state 3 |
| Terminated at step 2 | The SCD Definition is non-conformant against the CID. Sensor state 3 |
| Terminated at step 6 | The acceptance gate was not satisfied — sensor state 2, 3, or 4. `OAC_PWR_EN` remains deasserted |
| **DEGRADED** | Both gates passed and the slot reached O5, but the CID evaluation raised warnings. The platform may permit only constrained operation |
| **NORMAL** | All CID checks passed and the Assignment was accepted. O5 at full declared capability |

In every terminating case `OAC_PWR_EN` remains deasserted and the slot is never energized.

---

## The Generated Assignment

Once the sequence composes an Assignment, it appears as a complete `oac_scda` document in the
center panel and **Export SCDA** writes it out. What it contains is a function of how you
configured the slot: set `slot_id` to 7 and the Assignment carries `"ocp.slot_id": 7`.

The document is written out **before** validation runs, so an Assignment that the OAC goes on to
reject is still exportable. That is deliberate — a rejected Assignment is exactly the one worth
looking at, and the SCD Specification defines no rejection vocabulary that would tell you what was
wrong with it. The metadata `description` records which slot composed it and how many of the
Definition's fields carry a value.

The result is a document `validate-scd.py` accepts as a real Assignment, so a run can be
cross-checked against the independent validator:

```
python3 tools/validate-scd.py \
  --scdd examples/OAC-SCDD-0.9-TripleB-Bifurcatable-VendorField.json \
  --scda <exported-file>.json \
  --cid  examples/OAC-CID-0.9-TripleB-PCIeGen6-x16-Bifurcatable.json \
  --profiles ../cid/profiles
```

The emulator and the validator should agree on the acceptance state. If they do not, one of them
is wrong and the disagreement is worth reporting.

---

## Baseboard Configuration Format

The slot is described by an `oac_baseboard_config` document, not by a CID. Its structure, the
validation rules the dialog enforces, and three worked examples are documented in
[`baseboards/`](baseboards/).

`link_role` is not part of the v0.9 CID schema — it was removed because link topology has no
bearing on the power decision — so a CID that still carries it is simply ignored, under the
unrecognized-key rule of specification Section 7.1.

**The format gained no keying field, and the dialog has no keying control.** The slot's
voltage-class key is derived from `slot.voltage`, exactly as the card's is derived from the CID,
for the reason given under [voltage-class mechanical
keying](#voltage-class-mechanical-keying): a key is a property of the part and the voltage it
encodes is already declared. A separate settable field would let a configuration describe a slot
that cannot exist — one whose connector is cut for 50V and whose alignment pins are clocked for
12V. Existing configurations therefore need no change, and the three shipped examples were not
regenerated.

---

## Example Files

Three worked baseboard configurations ship in [`baseboards/`](baseboards/), each with the CID and
Definition pairings it is built for and the outcome to expect. Start there; they already carry the
profile library each pairing needs.

The cards they run against are the published examples, used without modification:

- Metadata: [`../../../metadata/examples/`](../../../metadata/examples/)
- CID: [`../../../cid/examples/v0.9/`](../../../cid/examples/v0.9/)
- SCDD: [`../../../scd/examples/`](../../../scd/examples/)

There is one metadata example — `OAC-METADATA-0.9-ExampleA-Minimal.json` — and it is the one to
load for every pairing, because there is only one legal shape for the document. Its three
identifiers are `3`, `4` and `5`, which are the values the PDR Reference carries on the File
Descriptor PDRs for these same files; the two documents are easier to read side by side when they
agree, and that is the only reason they are consecutive. Editing them to anything else, so long as
the three stay distinct, changes nothing about the run except the numbers the panel and the log
quote — which is the point worth seeing.

The best starting point is baseboard Example 2 with the Triple B pair
(`OAC-CID-0.9-TripleB-PCIeGen6-x16-Bifurcatable.json` and
`OAC-SCDD-0.9-TripleB-Bifurcatable-VendorField.json`): six fields, a bifurcation enumeration, and
a vendor field in a namespace that configuration recognises. Switch to baseboard Example 3 and the
same pair runs with the vendor field skipped instead, because that controller has never heard of
the PEN. Baseboard Example 3 against CID A is the quickest way to see an unresolvable profile
reference, and pairing Definition B against CID A is the quickest way to see a step 2
Definition-conformance failure.

---

## Draft Status

The sequencing this tool animates tracks Base Specification **v1.0-Draft**, which is a working
draft under OCP OAC workstream review. It is not OAC Base Specification v1.0 and carries no OCP
ratification. The header carries a badge saying so. Do not remove it, and do not cite the emulator's
ordering as a ratified requirement.

The CID and SCD artifact schemas the tool reads are **v0.9**.

No internet connection required.
