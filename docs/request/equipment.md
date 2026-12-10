# equipment

The securing equipment and reusable container property sets. Each item is stored once, under an id you choose; cells refer to it by that id. Common to every class; the class pages say which values a class does not use.

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `lashingRods` | object: id → rod | yes | common | Lashing rod types. |
| `twistlocks` | object: id → fitting | yes | common | Base locks, twistlocks and midlocks. |
| `containerPropertyProfiles` | object: id → profile | no | common | Reusable container property sets. |

## Lashing rod

| Field | Type | Unit | Required | Default | Meaning |
|---|---|---|---|---|---|
| `diameter` | number > 0 | mm | yes | | Nominal rod diameter. |
| `elasticModulus` | number > 0 | N/mm2 | yes | | Overall modulus of the rod including the tensioning device and the eyes, for example 140000. |
| `sectionArea` | number > 0 or null | mm2 | no | from `diameter` | Cross-section area. |
| `axialRigidity` | number > 0 or null | kN | no | from modulus and area | Axial rigidity EA. Takes precedence over modulus and area. |
| `swl` | number ≥ 0 | kN | yes | | Safe working load. |
| `swlProvenance` | object | | no | | Basis of `swl` (below). |
| `propertyProvenance` | object | | no | | Source of diameter, modulus, area and rigidity (below). |

## Twistlock, base lock, midlock

| Field | Type | Unit | Required | Default | Meaning |
|---|---|---|---|---|---|
| `type` | string | | yes | | `baseLock` (under the bottom tier on deck), `twistlock`, or `midlock` (between the inner ends of two 20 ft containers in a 40 ft slot). |
| `height` | number ≥ 0 | mm | yes | | Fitting height. |
| `gapLateral` | number ≥ 0 | mm | yes | | Horizontal play. |
| `gapVertical` | number ≥ 0 or null | mm | no | | Vertical play. |
| `horizontalSwl` | number ≥ 0 | kN | yes | | Horizontal (shear) safe working load. |
| `verticalSwl` | number ≥ 0 | kN | yes | | Vertical safe working load in tension (lifting). |
| `verticalCompressionSwl` | number > 0 | kN | no | none | Compression safe working load of the device. A calculation that checks fitting compression per corner checks the vertical compression at a bottom placement against it, as well as against the container limits (check item `lockingDeviceVerticalCompressionSwl`). The calculations described on the class pages do not make this check. |
| `swlProvenance` | object | | no | | Basis of both safe working loads (below). |
| `strengthCertification` | object or null | kN | no | | Certified `verticalBreakingLoad`, `horizontalBreakingLoad`, `verticalProofLoad`, `horizontalProofLoad`, and their `provenance`. At least one value. Information only: never used in place of a safe working load. Accepts only these fields. |
| `stiffness` | object or null | kN/mm | no | | Contact stiffness: `longitudinalShear`, `transverseShear`, `verticalCompression` (each > 0) and `provenance`, all required. Accepts only these fields. |

Fittings are placed per bottom corner in `cell.twistlocks` ([Stacks](stacks.md#twistlocks)).

## swlProvenance

Accepts only these fields.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `basis` | string | yes | `certifiedProductSwl`: from the product certificate. `typicalTable2Swl`: a typical value from the rules, for screening only. |
| `reference` | string | yes | The certificate, or the rules table item. |

A check against a safe working load without `swlProvenance`, or with `typicalTable2Swl`, is not eligible for approval: its check carries `approvalEligible: false`, or no `approvalEligible` (absent means not eligible).

## propertyProvenance

Accepts only these fields.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `sourceType` | string | yes | `rules`, `manufacturer`, `test`, `adapterDefault` (a default of the implementation) or `approximation`. |
| `reference` | string | yes | The document the values come from. |
| `evidenceBasis` | string or null | no | `rulesProvision`, `manufacturerDeclaration` or `fullScaleTest`. |
| `classCode`, `edition`, `issuer` | string or null | no | Issuing class, edition and issuer of that document. |
| `documentSha256` | string or null | no | SHA-256 of that document, 64 hexadecimal digits. |
| `applicabilityStatement` | string or null | no | Why the values apply. |
| `uncertaintyBasis` | string or null | no | Basis of an uncertainty statement. |

## Container property profile

A reusable set of container properties. A cell selects it with `propertyProfileId`. Accepts only these fields; at least one of `rackingStiffness` and `permissibleForces` is required.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `version` | string | yes | Version of this property set, `MAJOR.MINOR.PATCH`, independent of the format version. |
| `applicability` | object | yes | The containers the set may be used for: `isoSizeTypes` (ISO 6346 codes), `length`, `height`, `width` (mm), `doorSides` (`fore`, `aft`, `unknown`). Every constraint given must match the cell; with `isoSizeTypes` the cell must give `isoSizeType`. Accepts only these fields. |
| `rackingStiffness` | object | no | Racking stiffness, as [`cell.rackingStiffness`](stacks.md#racking-stiffness). |
| `permissibleForces` | object | no | The container's own permissible forces, as [`classOptions.permissibleForces.container`](class-options.md#permissible-forces). Each field replaces the same common field for the cells using this set. |

Rules:

1. The referenced id must exist.
2. A profile group and the same group inline on the cell must not both be given; such a request is rejected.
3. For each permissible force, a check uses the profile value, else the common `classOptions.permissibleForces.container` value, else the rules value. The check states which in `allowableBasis` (`containerProfile`, `declaredCommonLimit` or `rulesStrengthLimit`) and names it in `allowableReference`.

## Example

```json
{
  "equipment": {
    "lashingRods": {
      "ROD25": { "diameter": 25.0, "elasticModulus": 140000.0, "swl": 230.0 }
    },
    "twistlocks": {
      "BL":  { "type": "baseLock",  "height": 30.0, "gapLateral": 4.0, "gapVertical": 12.0,
               "horizontalSwl": 210.0, "verticalSwl": 250.0 },
      "SAT": { "type": "twistlock", "height": 30.0, "gapLateral": 4.0, "gapVertical": 12.0,
               "horizontalSwl": 210.0, "verticalSwl": 250.0 }
    }
  }
}
```

## See also

- [Stacks: twistlocks and lashings](stacks.md)
- [Class options: permissible forces](class-options.md#permissible-forces)
- What each class does not use: [BV](../classes/bv.md#how-bv-reads-the-common-fields)
