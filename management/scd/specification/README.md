# OAC Slot Configuration Data (SCD) Specification

**Version:** 0.9 (Draft)  
**Workstream:** Open Compute Project (OCP) — Open Adapter Card (OAC)  
**Normative References:** OCP Open Adapter Card Base Specification v0.9; OAC Connector Interface Definition v0.9

---

## Document

[OAC-SCD-Specification-v0.9.md](OAC-SCD-Specification-v0.9.md)

---

## Description

This specification defines the Slot Configuration Data exchanged between an OAC and its upstream management controller: what slot the OAC occupies, how each subdividable protocol group should be partitioned, and what power envelope the OAC should operate within.

The SCD is the counterpart to the CID. The CID settles whether the platform and the OAC are electrically and mechanically compatible, and the SCD settles everything after that. Compatibility is a precondition of energizing the slot and not by itself a licence to do so: the SCDA Acceptance State Sensor shall also report a valid configuration before `OAC_PWR_EN` is asserted. Both gates shall pass.

SCD is two documents. The **SCD Definition** is published by the OAC as a PLDM file and declares every field the OAC will accept, complete with type, bounds, response class, and a mandatory default. The **SCD Assignment** is written back by the controller as a sparse PLDM file keyed by field identifier. The OAC describes its own configurable surface rather than leaving the controller to infer it from the CID, which is what makes a generic controller and an unfamiliar OAC able to interoperate: an unrecognized field is omitted, and its default still fully determines behavior.

Both documents are transferred using PLDM for File Transfer (DSP0242) over MCTP on the OAC Management USB 2.0 interface — the Definition read, the Assignment written. Neither is FRU data, neither is classified `FRUDataFile`, and neither is placed in a FRU Files Record; an inventory record and a negotiation template are not the same class of content, and the CID remains FRU data precisely because it is the former. The controller writes and the OAC validates while the OAC is in Operational State O3 (Management Initialized), before `OAC_PWR_EN` is asserted; the accepted configuration latches on the O3 → O4 transition and shall not be stored in non-volatile memory.

## Specification Coverage

| Section | Content |
|---------|---------|
| 1. Scope | What the SCD covers and what is deliberately excluded |
| 2. Normative References | DSP0236, DSP0240, DSP0241, DSP0242, DSP0248, DSP0249, DSP0251, DSP0257, ECMA-404, OAC-CID-SPEC v0.9, OCP OAC v0.9 |
| 3. Terms and Definitions | Definition, Assignment, field descriptor, response class, sentinel default, protocol group, link subdivision mode, OPL, latch |
| 4. Symbols and Abbreviated Terms | SCD, SCDD, SCDA, CID, OPL, PLDM, MCTP, PEN |
| 5. SCD Overview | The two artifacts and where they sit on the power enablement path; the relationship to the CID — what SCD carries, what remains in the CID, and how vendor extension works |
| 6. SCD Definition as a PLDM File | DSP0242 file transfer access and why the Definition is not FRU data, `FileName` `OAC_SCDD.json`, persistent storage, the File Descriptor PDR with `FileClassification` `OtherFile`, and its two mandatory sensors |
| 7. SCD Definition Document Structure | `metadata` and `fields`; the field descriptor in full — type, response class, defaults, sentinel semantics, `cid_binding`, `applies_when` |
| 8. SCD Assignment as a PLDM File | DSP0242 alignment, `FileName` `OAC_SCDA.json`, volatile-only retention bounded by +12V Aux, `DfOpen` / `DfWrite` / `DfClose` sequence, one write session delimiting one complete Assignment |
| 9. SCD Assignment Document Structure | `metadata` and `assignments`; sparseness, the informational revision echo, prohibition on nulls and sentinels |
| 10. OCP-Defined Field Registry | The `ocp.` namespace, the `pen.` vendor namespace, the five registry fields, and subdivision identifier construction |
| 11. Delivery, Validation, and Acceptance | Transfer sequence, OAC validation checks, atomic application, rejection reporting as a vendor matter, the SCDA Acceptance State Sensor and what each of its four states means, the disposition of each state at step 6 and the bound on retrying it, latch and replacement, re-apply versus re-negotiate, cache survival |
| 12. Runtime Power Control | Post-latch power changes via PLDM effecters per DSP0248 |
| 13. Size Limits | 64 KB for both documents, measured on the minified form as transferred |
| 14. Compliance | OAC and controller compliance requirement tables |
| Annex A | Informative paired CID + Definition + Assignment walkthrough |
| Annex B | Informative algorithm — how a controller composes an Assignment from a Definition |
| Annex C | Pointer to the OAC PDR Reference at `management/pdr/` (informative) |

Items left open for OCP OAC workstream resolution are flagged in place as **Work in progress** notes at the section they belong to, rather than gathered into an annex.

## Key Normative Points

| Topic | Requirement |
|-------|-------------|
| Transport and classification | Both documents are Device Files described by a DSP0251 File Descriptor PDR, classified `OtherFile`, located through the OAC Metadata file, opened by `FileIdentifier`, and transferred per DSP0242. Neither is FRU data. No alternative access path is defined, and an OAC shall not require one |
| Mandatory defaults | Every field descriptor shall carry a `default`. This is what makes a sparse Assignment safe, and there is no exemption |
| Sparse assignment | The Assignment carries only the fields the controller wishes to change. Omission means the default applies and is a valid, complete outcome |
| Response classes | `response` classifies the *value*, not the document, and binds the two parties differently. The OAC shall not refuse an Assignment that omits a `required` field: it applies the declared default and, where the field is in effect per Section 7.9, reports State Set 15 state 4, which is not a valid configuration; the upstream management controller shall not assert `OAC_PWR_EN` on that reading, and instead supplies the field and writes a replacement while the OAC is still in O3. `optional` is the only other class |
| Field namespacing | `ocp.` is reserved for the registry in Section 10. A vendor uses `pen.<IANA PEN>.<field_name>` and needs no OCP registration |
| Group name scoping | Protocol group names are unique **within a connector**, not across the document. The binding key is the pair `(cid_connector, cid_group_name)`. Cross-connector reuse is conformant, and Section 14.2 makes accepting it a mandatory controller requirement |
| Subdivision identifiers | `ocp.link_subdivision.<connector lowercased>.<group name>`. Both segments are required; drop the connector segment and two reused group names collide, and field identifiers are the Assignment's keys |
| Sentinel defaults | A default deliberately outside `[min, max]` shall be flagged `sentinel_default`, and such a descriptor shall declare `response: "required"` — a sentinel means *not assigned*, so omitting the field is never costless. A controller shall not assign the sentinel value; it is a state the OAC may hold, not a value the controller may choose. An OAC shall not report State Set 15 state 1 while holding a sentinel on a field in effect, whatever response class the Definition gave it |
| Fields in effect | A field is *in effect* when it carries no `applies_when` or its predicate is satisfied. A field that is not in effect is not part of the configuration: its response class is not evaluated, a sentinel held on it does not prevent state 1, and an assigned value for it is ignored without error |
| Cross-field power relations | `ocp.initial_power_max_w` shall not exceed `ocp.max_power_w`, and `ocp.initial_power_min_w` shall not exceed `ocp.initial_power_max_w`. Either violation is a cross-field failure under Section 11.3.1 and the whole Assignment is rejected; the OAC does not silently reconcile a contradictory pair |
| Definition revision | `definition_revision` is optional and informational in both documents, and an echo is not validated. Currency of a cached Definition is established by `OAC_MC_RDY` deassertion per Section 6.4 |
| Duplicate keys | Rejected rather than resolved. ECMA-404 leaves duplicate-key resolution undefined, so first-wins and last-wins are both wrong answers |
| Nulls | Rejected. Absence and `null` are not equivalent |
| Application | Validation and application are atomic — accepted whole or rejected whole, never partially |
| Default acceptance state | State Set 15 state 3, Not Configured, is the sensor's default. An OAC reports it from management controller reset onward and until an Assignment has been accepted or rejected, so the state covers both "nothing written yet" and "written, still validating" and does not distinguish them. It is the condition Section 11.5.1 names `unassigned`. One reset is exempt: a management controller that restores a valid shadow record under Section 11.5.5 reports the state of the configuration it restored and not state 3 |
| Bounded retry | Where Table 11.1-1 directs a retry — the state 3 re-read and recompose, and the recoverable state 4 rewrite — the retry is the correct action and is also a loop, so the upstream management controller shall bound it with an attempt limit, a sequence timeout, or both, and on exhausting the bound shall terminate without asserting `OAC_PWR_EN`. The specification fixes no value, because it depends on the platform's boot budget. The two terminal dispositions, state 2 and the state 4 route taken when the Definition violated rule 3 of Section 7.6, are not retries and shall not be converted into one |
| Timing | Written and accepted in O3, before `OAC_PWR_EN`. Replaceable while still in O3; latched on O3 → O4 |
| Cache persistence | The accepted configuration **shall not** be stored in non-volatile memory |
| Size | 64 KB for both documents, measured as transferred. An Assignment composed against a Definition cannot exceed it |
| Runtime changes | Post-latch power changes use PLDM effecters per DSP0248, not an Assignment rewrite |

## Related Resources

- [CHANGELOG.md](../CHANGELOG.md) — revision history and porting notes
- [Templates](../templates/) — annotated Definition and Assignment templates
- [Examples](../examples/) — matched CID + Definition + Assignment triples
- [Validation Tool](../tools/) — `validate-scd.py`
- [OAC CID Specification](../../cid/specification/) — the capability declaration this specification works alongside
- [Connector Profiles](../../cid/profiles/) — pinouts that a `cid_binding` may have to resolve through; none are OCP-ratified yet
