# loadCombinationCoverage

For every load case, whether it was evaluated and, when it was not, why. It tells you which load cases the result covers, so that a missing load case is never mistaken for a passing one. The structure is common; the load case ids are class-specific.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `loadCombinationCoverage` | array | no | One item per load case; at least one when present. Items are unique. |
| `loadCaseId` | string | yes | Load case id, as on the class page. |
| `status` | string | yes | `evaluated`, `unavailable`, `notEvaluated` or `notApplicable`. |
| `reasonCode` | string | when `status` is not `evaluated` | Why the load case was not evaluated. Absent when it was. |
| `face` | string | no | `fore`, `aft`, `port`, `starboard` or `other`, when coverage differs per face. |
| `sourceFace` | string | no | With `face: "other"`: the physical face the result belongs to. |
| `runId` | string | no | Identifier of a separate calculation run, when coverage differs per run. |
| `condition` | string | no | Loading condition, when coverage differs per condition. |
| `direction` | string | no | `toPort`, `toStarboard`, `toFore` or `toAft`. |

Each item accepts only these fields.

## Rules

- `unavailable`: the calculation cannot evaluate this load case at all. `notEvaluated`: it could, but did not for this request. `notApplicable`: the load case does not apply to this request.
- No substitute result is given for a load case that was not evaluated, and a result is never relabelled as another load case.
- When items carry `face`, `runId`, `condition` or `direction`, an item is identified by `loadCaseId` together with those fields.
- A class may list a load case that applies only to some stacks only when such a stack was calculated. For example, ABS lists its hold load cases only when a stack in the hold was calculated; see the [ABS page](../classes/abs.md#load-cases).

## Example

From the DNVGL sample: both wind directions of LC1 and the closed-form LC2 hold check are evaluated; the LC2 stack calculation is not available in this calculation.

```json
{
  "loadCombinationCoverage": [
    { "loadCaseId": "LC1-DNVGL-PORTWIND", "status": "evaluated" },
    { "loadCaseId": "LC1-DNVGL-STBDWIND", "status": "evaluated" },
    { "loadCaseId": "LC2-DNVGL-HOLD-CPL1", "status": "evaluated" },
    { "loadCaseId": "LC2", "status": "unavailable", "reasonCode": "LC2_NOT_EVALUATED" }
  ]
}
```

## See also

- [Request: calculation.loadCaseIds](../request/calculation.md)
- Load case ids: [ABS](../classes/abs.md#load-cases), [BV](../classes/bv.md#load-cases), [DNVGL](../classes/dnvgl.md#load-cases)
