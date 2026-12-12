# simple (and its compact form)

`simple` lists every check made: for each stack, container, face and load case, the force found, the permissible value, the utilisation and the verdict. It is present for `outputMode` `simple`, `both` and `compact`, unless `status` is `failed`.

The layout is common to every class. The load case ids, the check items a class reports and some extra fields are class-specific; the class pages list them.

```
simple
  stacks[]                 one per calculated stack
    containers[]           bottom to top
      fore | aft | port | starboard | other     a face
        loadCases[]        one per load case evaluated on that face (a load case run once per end appears once per run)
          checks[]         one per check
```

## simple

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `schemaVersion` | string | yes | common | Version of this format, `"1.1.0"`; the same as the response's `schemaVersion`. |
| `rule` | string | yes | common | Class; equal to the response's `target`. |
| `ruleEdition` | string | yes | common field, class-specific values | Rule edition applied. |
| `vesselId` | string | yes | common | `vessel.vesselId` of the request. |
| `hatchNumber` | string or null | no | common | `hatchNumber` of the request. |
| `allowables` | object or null | no | common | The permissible forces and safe working loads used (below). |
| `stacks` | array | yes | common | One entry per calculated stack. |

### allowables

A summary of the limits the calculation used.

| Field | Meaning |
|---|---|
| `container` | Container limits used, in kN, by name as in [`classOptions.permissibleForces.container`](../request/class-options.md#permissible-forces). Only the limits the class checks appear. |
| `lashingRods` | `[{ "id", "swl" }]` per rod type. |
| `twistlocks` | `[{ "id", "horizontalSwl", "verticalSwl" }]` per fitting; a class may add `type`. |

## Stack

| Field | Type | Required | Meaning |
|---|---|---|---|
| `bayNo` | string | yes | Bay of the stack. |
| `rowNo` | string | yes | Row of the stack. |
| `isOnDeck` | boolean | yes | `true` on deck, `false` in the hold. |
| `containers` | array | yes | One entry per container, from bottom to top. |

A stack that could not be calculated is not listed; the errors name it and `status` is `partial`.

## Container

| Field | Type | Required | Meaning |
|---|---|---|---|
| `cellPos` | string | yes | `cellPos` of the request. |
| `tierNo` | string | yes | `tierNo` of the request. |
| `fore`, `aft`, `port`, `starboard` | object or null | no | The checks of that face. `null` or absent: no checks on that face. |
| `other` | object or null | no | Checks that belong to no single face, for example the corner post compression of a stack in cell guides. |

### Face

| Field | Type | Required | Meaning |
|---|---|---|---|
| `end` | string | yes | Role of the face: `door`, `wall`, `governing` (an envelope over both ends) or `unknown`. Side faces are normally `unknown`. |
| `loadCases` | array | yes | The load cases evaluated on this face. |

## Load case

| Field | Type | Required | Meaning |
|---|---|---|---|
| `loadCaseId` | string | yes | Load case id; class-specific. |
| `condition` | string | yes | Loading direction or condition, for example `transverse` or `longitudinal`. |
| `face` | string | yes | `fore`, `aft`, `port`, `starboard` or `other`; equal to the enclosing key. |
| `requiresReview` | boolean | yes | `true` when the load case contains a check with status `review` or `notEvaluated`, or when the calculation's own result for the load case needs review. `statusDescription` then states every reason. The class pages say when a calculation's own result needs review. |
| `checks` | array | yes | The checks. |
| `lcId` | integer or null | no | The calculation's own number for the load case. |
| `selector` | string or null | no | The calculation's own selector for the load case, for example `max` or `min`. |
| `statusCode` | integer or null | no | The calculation's own status code for the load case. |
| `statusDescription` | string or null | no | Text for `statusCode`. When `requiresReview` is `true`, it states every reason for the review; for checks that were not evaluated it names each distinct check item with its `equipmentId` (its `allowableReference` path when it has none), without corners or values, for example `"Not evaluated: no allowable declared for twistlockVertical (BL), lashingTension (R1)."`; checks with status `review` are named the same way after `For review:`. |
| `column` | string or null | no | For a 20 ft pair calculated column by column: the column (`fore` or `aft`) this load case was run on. |
| `sourceFace` | string | no | With `face: "other"`: the physical face the result belongs to. |
| `runId` | string | no | Identifier of a separate calculation run. |
| `inputDigest` | string | no | SHA-256 (lowercase hexadecimal) of the exact input of that run. |
| `wind` | string or null | no | Wind direction of the load case, where the class evaluates wind per load case. |
| `ruleLoadCase` | string or null | no | Name of the load case in the class rules. |
| `resultType` | string or null | no | Kind of result the calculation produced. |

## Check

The fields every check has:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `item` | string | yes | What is checked (below). |
| `location` | string | yes | Where: `fore`, `aft`, `port`, `starboard` or `other`. |
| `value` | number | yes | Calculated force, in `unit`. |
| `unit` | string | yes | Unit of `value` and `allowable`; `kN` for forces. |
| `allowable` | number or null | no | Permissible value used. |
| `percent` | number or null | no | Utilisation: `abs(value) / allowable × 100`, unless the item or the class rules define another interaction. For `twistlockVertical` and `cornerPostTension` it is the lifting against the limit, so a fitting in compression has `percent` 0. |
| `status` | string or null | no | Numerical verdict: `pass`, `fail`, `review` or `notEvaluated`. |

Fields that identify the element:

| Field | Type | Meaning |
|---|---|---|
| `position` | string or null | `lower` or `upper` for rods; `bottom` or `top` for fittings and posts; a class may use another registered position (for example `lowermost`). |
| `corner` | string or null | Container corner, for example `FPB`. |
| `inputIndex` | integer ≥ 0 | Zero-based index of the rod in the cell's `lashings` array, counted per cell. |
| `equipmentId` | string or null | Id of the rod or fitting concerned. |
| `equipmentType` | string or null | Type of that equipment. |
| `lashingEquipmentId` | string or null | Id of the rod, in a check that involves both a rod and a fitting. |
| `interfaceBelowTierIndex` | integer ≥ 0 | For a fitting check: index of the tier above the interface, counted from 0 at the bottom. |
| `angleDeg` | number 0–90 or null | Angle of the rod. |
| `lashingType` | string or null | `vertical`, `long`, `short` or `horizontal`. |
| `rodIdentity` | string | `endEnvelope`: the force is an envelope over the rods at one end and position, not the force of one rod. |
| `sourceChannel` | string | With `rodIdentity`: which of the two results at that end and position the envelope comes from (`lower1`, `lower2` with `position: "lower"`; `upper1`, `upper2` with `upper`). |

Fields that describe the force:

| Field | Type | Meaning |
|---|---|---|
| `sense` | string or null | `tension`, `compression`, `shear` or `magnitude`, where the sign of `value` alone does not say. |
| `transverseDirection` | string or null | Transverse load direction that governs: `toPort` or `toStarboard`. |
| `longitudinalDirection` | string or null | Longitudinal load direction that governs: `toFore`, `toAft` or `toForeAndAft`. |
| `vector` | object | The force as a vector `{x, y, z}` in kN, ship axes. Components that are not part of the force are omitted; a component that is part of it may be 0. |
| `vectorSource` | string | With `vector`: `calculation` (the calculation's own components) or `inputGeometry` (direction from the request, magnitude from `value`). |
| `vectorReasonCode` | string | Why a check that would carry a vector has none. Never together with `vector`. |
| `axialForce` | number | Vertical axial force of a fitting or corner post, kN: compression positive, lifting negative. |

Fields for approval:

| Field | Type | Meaning |
|---|---|---|
| `allowableBasis` | string or null | Where `allowable` comes from: `rulesStrengthLimit`, `containerProfile`, `declaredCommonLimit`, `certifiedProductSwl` or `typicalTable2Swl`. |
| `allowableReference` | string or null | The rules clause, the container profile, or the request path of the allowable. |
| `acceptanceRuleEdition` | string or null | Edition of the acceptance rules, where it differs from the acceleration edition. |
| `forceEvidenceStatus` | string or null | How far the force is backed by evidence: `validated`, `characterized` or `notComparable`. |
| `forceEvidenceReference` | string or null | Reference of that evidence. |
| `approvalEligible` | boolean or null | Whether this check may be used for an approval decision. |
| `approvalStatus` | string or null | Approval verdict: `pass`, `fail`, `review` or `notEvaluated`. |
| `approvalReasonCode` | string or null | Reason for `approvalStatus` (below). |

A check may carry further class-specific fields; see the class pages.

### status and approvalStatus

`status` is the numerical screening result: the force against the allowable. `approvalStatus` says whether the check can support an approval decision; it also depends on the evidence behind the force and the allowable. A check can have `status: "pass"` and `approvalStatus: "notEvaluated"`.

| `approvalReasonCode` | Meaning |
|---|---|
| `APPROVAL_PASS` | Eligible and within the allowable. |
| `ALLOWABLE_EXCEEDED` | Eligible and above the allowable. |
| `FORCE_EVIDENCE_NOT_COMPARABLE` | The force cannot be attributed to the element checked (for example an envelope over several rods). |
| `FORCE_EVIDENCE_CHARACTERIZED` | The force is characterised but not validated. |
| `ALLOWABLE_TYPICAL_ONLY` | The allowable is a typical value from the rules (`typicalTable2Swl`). |
| `ALLOWABLE_PROVENANCE_MISSING` | The safe working load has no `swlProvenance`. |
| `ACCEPTANCE_CONTEXT_MISSING` | A fact needed to choose the allowable (`acceptanceContext`) is missing. |
| `APPROVAL_REVIEW_REQUIRED` | A person must review the check. |
| `APPROVAL_NOT_EVALUATED` | Not evaluated for approval. |

### Check items

| `item` | Meaning | Reported by |
|---|---|---|
| `rackingTransverse` | Racking force on an end frame. | ABS, BV, DNVGL |
| `rackingLongitudinal` | Racking force on a side wall. | ABS, BV |
| `lashingTension` | Tension in one rod. Carries `inputIndex`, `corner`, `equipmentId`. | ABS, BV |
| `lashingTensionEndEnvelope` | Largest rod tension at one end and position, not attributed to one rod (below). | DNVGL |
| `twistlockShear` | Horizontal force on a fitting. | ABS, BV |
| `twistlockVertical` | Vertical force on a fitting: compression positive, lifting negative. | ABS, BV |
| `cornerPostCompression` | Corner post compression. | ABS, BV, DNVGL |
| `cornerPostTension` | Corner post tension: the lifting at a lower corner. `value` is its magnitude, `axialForce` the signed force. | ABS, BV, DNVGL |
| `lockingDeviceVerticalTension` | Direct fitting tension at one corner. Carries `position`, `corner`, `interfaceBelowTierIndex`. | — |
| `lockingDeviceVerticalSwl` | Fitting tension at a bottom placement against the device's `verticalSwl`. Carries `equipmentId`, `position`, `corner`, `interfaceBelowTierIndex`. | — |
| `lockingDeviceVerticalCompressionSwl` | Fitting compression at a bottom placement against the device's `verticalCompressionSwl`. Same identity fields. | — |
| `foundationCornerPostLoad` | Compression at one foundation point of the stack. Carries `position`, `corner`, `interfaceBelowTierIndex`. | — |
| `stackWeight` | Stack mass against a permissible stack mass, in `unit`. | ABS (20 ft pair in 40 ft hold guides) |

Items marked "—" are defined by the format for calculations that report forces per fitting; the calculations described on the class pages do not report them.

A `lashingTensionEndEnvelope` check always has `location` `fore` or `aft`, `position` `lower` or `upper`, `rodIdentity: "endEnvelope"`, a `sourceChannel`, `sense: "tension"`, `unit: "kN"`, `forceEvidenceStatus: "notComparable"`, `approvalEligible: false`, `approvalStatus: "notEvaluated"` and `approvalReasonCode: "FORCE_EVIDENCE_NOT_COMPARABLE"`. It never carries `inputIndex` or `corner`: the force belongs to no single rod.

## Compact form

With `outputMode: "compact"`, `simple` has the same paths, but each load case and check carries only its identity fields and numbers.

- A load case keeps only: `loadCaseId`, `runId`, `inputDigest`, `sourceFace`, `lcId`, `condition`, `selector`, `column`, `face`, `statusCode`, `requiresReview`, `checks`, and `statusDescription` when `requiresReview` is `true`, so that the reasons for the review stay with the load case.
- A check keeps only: `item`, `location`, `position`, `corner`, `inputIndex`, `equipmentId`, `lashingEquipmentId`, `interfaceBelowTierIndex`, `rodIdentity`, `sourceChannel`, `transverseDirection`, `longitudinalDirection`, `value`, `unit`, `allowable`, `percent`, `status`, `forceEvidenceStatus`, `approvalEligible`, `approvalStatus`, `approvalReasonCode`, and `sense` (only on `lashingTensionEndEnvelope`).

Nothing is computed differently: a compact check has the same values as the full check.

## Example

One load case of the [ABS sample in compact form](../../samples/abs/response-compact.json): the fore end of the second-tier container in row 16 (`cellPos` `421684`), loaded towards starboard. Only the first of its eleven checks is shown.

```json
{
  "loadCaseId": "ABS-CA-AVMAX-TOSTBD",
  "condition": "transverse",
  "face": "fore",
  "lcId": 1,
  "selector": "AVMax",
  "statusCode": 1004,
  "requiresReview": false,
  "checks": [
    { "item": "lashingTension", "location": "fore", "position": "lower", "corner": "FPB",
      "inputIndex": 0, "equipmentId": "ROD25", "transverseDirection": "toStarboard",
      "value": 52.854077, "unit": "kN", "allowable": 230.0, "percent": 22.98, "status": "pass" }
  ]
}
```

## See also

- [Output modes](../concepts.md#output-modes-simple-detail-compact)
- [Request: permissible forces](../request/class-options.md#permissible-forces), [equipment provenance](../request/equipment.md#swlprovenance)
- Class-specific load cases and items: [ABS](../classes/abs.md#result), [BV](../classes/bv.md#result), [DNVGL](../classes/dnvgl.md#result)
