# Reference Example

**OAC Metadata Specification Version:** 0.9

One reference document, validating cleanly against [`../OAC-Metadata-v0.9.schema.json`](../OAC-Metadata-v0.9.schema.json) and [`../tools/validate-metadata.py`](../tools/). It is pretty-printed for readability; a production metadata file is minified.

| File | Exercises |
|------|-----------|
| [OAC-METADATA-0.9-ExampleA-Minimal.json](OAC-METADATA-0.9-ExampleA-Minimal.json) | The conformant document — all three roles |

There is one example because there is one legal shape. All three roles are mandatory and the role set is closed, so the only thing that differs between one card's metadata file and another's is the three `file_identifier` values. Two earlier examples, a vendor-role document and a CID-only document, were withdrawn in revision 2 along with the rules that permitted them; see [`../CHANGELOG.md`](../CHANGELOG.md).

---

## Example A

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/metadata-v0.9/management/metadata/OAC-Metadata-v0.9.schema.json",
  "oac_metadata": {
    "oac_metadata_spec_revision": "0.9",
    "oac_base_spec_revision": "0.9",
    "files": {
      "cid":  { "file_identifier": 3, "file_name": "OAC_CID.json"  },
      "scdd": { "file_identifier": 4, "file_name": "OAC_SCDD.json" },
      "scda": { "file_identifier": 5, "file_name": "OAC_SCDA.json" }
    }
  }
}
```

What every conformant OAC publishes. There is no metadata entry for the metadata file itself; it is located by the reserved `FileName` `OAC_METADATA.json`, and an entry describing it would describe a file that is already open.

The two revisions both read `0.9` here, and that coincidence is the one thing in this example most likely to mislead. `oac_metadata_spec_revision` says which revision of the metadata specification this *document* conforms to; `oac_base_spec_revision` says which revision of the OAC Base Specification the *card* was designed against, and is the same value the card's CID carries. They are equal in every document in this repository only because both specifications currently sit at 0.9. Specification Section 5.3 states they move independently, and the self-test has a `SPEC_REVISION_INDEPENDENT` case asserting a document in which they differ is accepted.

The three identifiers are `3`, `4` and `5` because those are the values the [OAC PDR Reference](../../pdr/) carries on the File Descriptor PDRs it writes out for these same files, and the two documents are easier to read side by side when they agree. They are consecutive here for that reason and for no other. Nothing in the model gives the management files adjacent numbering: they are drawn from an OAC's own PDR repository alongside whatever other device files it publishes, and the metadata file's own identifier — `6` in the Reference — does not even appear in this document. A controller that assumes `cid + 1` is the Definition will work against this example and fail against a card.

What they must be is **distinct**. Setting `scdd` to `3` here would produce a document that passes every structural check and sends the controller to the CID when it asked for the Definition. See the `DUPLICATE_IDENTIFIER` case in [`../tools/test-validate-metadata.py`](../tools/).

---

## What a conformant document may not do

Four mutations of the document above are rejected, and each has a case in the negative half of the self-test. They are listed here because the example cannot show them and because two of them were permitted at initial publication.

**It may not omit `scdd` and `scda`.** A card that implements no Slot Configuration Data is no longer a conformant OAC. This was permitted in the published revision — it was Example C, and it was described there as the conformance case — and it is now the `CID_ONLY_REJECTED` case instead. An OAC with little to configure publishes a small Definition and receives an Assignment accepting its defaults; Specification Section 7.3 gives the reasoning. The exchange is mandatory, not the complexity.

**It may not declare one SCD role without the other.** Unchanged, and now a consequence of both being required rather than a rule of its own. The two are halves of one exchange: a Definition the controller cannot answer leaves the fields it describes unset with no way to set them, and an Assignment with no Definition gives the controller no field descriptors to compose one from.

**It may not add a role of its own.** The role set is closed. The `pen.<IANA PEN>.<name>` vendor namespace was withdrawn in revision 2, and a document carrying such a key is now rejected by the schema — the `PEN_ROLE_REJECTED` case. An OAC with files of its own to expose publishes them by means outside the OAC management model.

**It may not name the metadata file.** `OAC_METADATA.json` is reserved, and an entry carrying it would describe a file that is already open.

A controller, as distinct from a validator, still ignores a role it does not recognize rather than rejecting the document (Specification Section 5.2). That rule survives the closing of the role set and is aimed at a different moment: a later revision may define a fourth role, and a controller written today should pass over it rather than refuse the card.

---

## What the example cannot show

The structural rules are all visible above. Three requirements are not, because they concern the card rather than the document.

**Every `file_identifier` must correspond to a File Descriptor PDR that actually exists.** Specification Section 8.2 requires the controller to verify this as it resolves each role, and classifies a dangling identifier as a *malformed metadata document* rather than a missing file — the card said the file was there, and it was not. No amount of validating this JSON detects it.

**Every `file_name` must match the `FileName` in that same PDR.** The validator checks all three roles against Table 7.4-2, which catches a typo in the document. It cannot catch a PDR that disagrees with a document that is correct.

**`oac_base_spec_revision` must match the value the card declares in its CID.** The metadata validator checks the field's presence and syntax, which is all Specification Section 8.2 asks of it, and it never opens the CID. A card declaring `0.9` here and `0.8` there produces two documents that each validate cleanly and that cannot both be true. Section 5.3 names the CID as governing so a controller meeting the pair has a defined answer, but the disagreement is a defect in the card and should be caught before it ships.

All three are checked on hardware, or against a staged firmware image with `--resolve`.
