# Templates

**OAC Metadata Specification Version:** 0.9  
**OAC CID Specification Reference:** v0.9  
**OAC SCD Specification Reference:** v0.9

## Contents

| File | Authored by | Description |
|------|-------------|-------------|
| [OAC-METADATA-TEMPLATE.json](OAC-METADATA-TEMPLATE.json) | OAC vendor | Annotated template for the OAC Metadata file |

There is one template because there is one document, and only the OAC authors it. The upstream management controller never composes a metadata file and never writes one — unlike the SCD, where the Assignment travels back the other way.

The template carries `$comment` keys for authoring guidance. **Every `$comment` key must be deleted before transfer.** ECMA-404 permits no comment syntax, and `$comment` is a convention of this repository rather than part of the schema. The schema does permit the key — at every level, so the template can annotate itself — but a production metadata file is minified and carries none.

## Authoring a metadata file

1. Copy `OAC-METADATA-TEMPLATE.json`.

2. **Leave the root `$schema` as shipped, and set `oac_metadata_spec_revision` to the revision of the specification you built against**, currently `0.9`. A controller matches on the major component and ignores roles it does not recognize, so a later minor revision remains readable by an older controller. That tolerance does not extend to redefining an existing field; see Specification Section 5.2.

3. **Set `oac_base_spec_revision` to the OAC Base Specification revision your card was designed against**, and make it the same string you put in your CID's `metadata.oac_base_spec_revision`. This is not `oac_metadata_spec_revision` under another name: one describes this document, the other describes the card, and the template ships both as `0.9` only because that is where both specifications currently stand. If your card is built to a Base Specification revision whose metadata schema has not moved, these two values differ, and that is conformant.

   Where this value and the CID's disagree, the CID governs (Specification Section 5.3) — but publish a card that disagrees with itself and you have shipped a defect no validator in this repository can see, because the metadata validator never opens your CID.

4. **Fill in `file_identifier` for each role from your own PDR repository.** These are the `FileIdentifier` values you assigned in each file's DSP0251 File Descriptor PDR. The template ships `1`, `2`, `3` as obvious placeholders — they are valid, they are almost certainly not yours, and shipping them unchanged is the most likely way to get this file wrong in a way that still validates.

   The values must be **distinct across roles**. `FileIdentifier` is unique relative to the PLDM Terminus ID, so two roles sharing one describe the same file. This is the failure the metadata file exists to prevent and the one with the worst consequences: a controller handed a duplicate opens a file successfully, parses it successfully, and acts on the wrong content. Nothing in the transport reports an error. The validator catches it; JSON Schema cannot.

5. **Leave `file_name` alone.** `OAC_CID.json`, `OAC_SCDD.json`, and `OAC_SCDA.json` are fixed by Table 7.4-2 and must match the `FileName` strings in the corresponding PDRs. If your PDR carries a different string, change the PDR, not this file.

6. **Delete nothing.** All three roles are mandatory as of revision 2. A document omitting `cid` describes a card that cannot be evaluated for energization at all; a document omitting either SCD role describes a card whose configuration the controller has no defined way to establish. If your OAC has little to configure, that is expressed in the Definition — a small one, with defaults the controller can accept — and not by withholding the file. Specification Section 7.3 gives the full reasoning.

   This is the step most likely to catch out anyone working from the published v0.9 material, where `scdd` and `scda` were conditional and a CID-only document was a shipped example. That document is now rejected.

7. **Add nothing.** The role set is closed: `cid`, `scdd`, `scda`, and no fourth key. The `pen.<IANA PEN>.<name>` vendor namespace was withdrawn in revision 2, and the validator rejects a document using it. If your OAC exposes files of its own, publish them by some means outside the OAC management model; this file is not the place.

8. **Do not add an entry for the metadata file itself.** `OAC_METADATA.json` is reserved for it, and an entry carrying that name would describe a file that is already open. The validator rejects it.

9. **Do not add a file-type key.** The root key `oac_metadata` already identifies the document. A second type declaration admits the case where the two disagree, and then something has to arbitrate.

10. Delete every `$comment`, validate with [`tools/validate-metadata.py`](../tools/), minify, and publish as a Device File classified `MetaDataFile`, read over PLDM for File Transfer (DSP0242), whose File Descriptor PDR carries the `FileName` `OAC_METADATA.json`, with `FcWritesPermitted` and `ExWriteOpen` both zero.

## Checking your work against the PDR repository

The validator can check names against a directory with `--resolve`:

```
python3 ../tools/validate-metadata.py OAC-METADATA-TEMPLATE.json --resolve /path/to/staged/image
```

That is useful against a staged firmware image, where the files sit under their `FileName` values. It is meaningless against this repository, where the artifacts carry repository names like `OAC-CID-0.9-TripleA-PCIeGen6-x16-Profile.json`.

What the tool cannot check from here is the part most worth checking: that each `file_identifier` you declared corresponds to a File Descriptor PDR that actually exists on the card. Specification Section 8.2 requires a controller to verify this as it resolves each role, and treats a dangling identifier as a malformed metadata document rather than a missing file. Verify it on the card.

## Schema structure

```json
{
  "$schema": "https://raw.githubusercontent.com/opencomputeproject/OCP-SVR-OAC-Open_Adapter_Card/refs/tags/metadata-v0.9/management/metadata/OAC-Metadata-v0.9.schema.json",
  "oac_metadata": {
    "oac_metadata_spec_revision": "0.9",
    "oac_base_spec_revision": "0.9",
    "files": {
      "<role>": {
        "file_identifier": 0,
        "file_name": "..."
      }
    }
  }
}
```

| Key | Type | Required | Notes |
|-----|------|----------|-------|
| `$schema` | string | Yes | Root member, outside `oac_metadata`. URI of `OAC-Metadata-v0.9.schema.json`, pinned to a release tag. The upstream management controller ignores it |
| `oac_metadata_spec_revision` | string | Yes | `major.minor`, multiple digits permitted in each. A property of this document |
| `oac_base_spec_revision` | string | Yes | `major.minor`. A property of the card; the same value the CID carries. Need not equal `oac_metadata_spec_revision` |
| `files` | object | Yes | Exactly `cid`, `scdd`, and `scda`; all three mandatory, no others permitted |
| `files.<role>.file_identifier` | integer | Yes | 0–65535; distinct across roles; what `DfOpen` takes |
| `files.<role>.file_name` | string | Yes | Fixed per Table 7.4-2; distinct across roles |
| `$comment` | string | No | Permitted at any level; ignored; delete before shipping |

The full structural rules are in the [schema](../OAC-Metadata-v0.9.schema.json); the rules the schema cannot express are in [`tools/validate-metadata.py`](../tools/).
