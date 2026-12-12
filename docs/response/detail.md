# detail

`detail` shows how the result was reached: the ship motion, the accelerations per tier, the position of each container, and the forces per container and load case. It is present for `outputMode` `detail` and `both`, unless `status` is `failed`. Use it to trace a check in `simple` back to its inputs; for the verdicts use `simple`.

The frame below is common. Inside it, much of the content is class-specific: each calculation reports the quantities its rules and method produce. Objects in `detail` accept further members unless stated otherwise. The class pages say what each class fills.

```
detail
  shipMotion               motion parameters of the acceleration model
  stacks[]                 one per calculated stack
    acceleration           accelerations per tier
    containers[]           bottom to top
      geometry             position and size as calculated
      loadCases[]          forces per load case
        results
        appliedLoad
  holdStacks[]             ABS: in-hold stacks in cell guides, closed form
```

## detail

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `shipMotion` | object | yes | common frame, class-specific content | Ship motion parameters of the acceleration model. |
| `stacks` | array | yes | common | One entry per stack calculated with the full model. |
| `holdStacks` | array | no | ABS | In-hold stacks in cell guides, calculated in closed form. |

## shipMotion

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `basis` | string | | yes | Acceleration model or rule edition used. |
| `gravity` | number > 0 | m/s² | yes | Acceleration of gravity used. |
| `rollAngleDeg` | number or null | deg | no | Design roll angle. |
| `rollPeriodSec` | number > 0 or null | s | no | Roll period. |
| `pitchAngleDeg` | number or null | deg | no | Design pitch angle. |
| `pitchPeriodSec` | number > 0 or null | s | no | Pitch period. |
| `routeId` | string or null | | no | Route applied, where the class reduces accelerations by route. |
| `routeDisplayName` | string or null | | no | Name of that route. |
| `routeServiceBasis` | string or null | | no | `unrestricted`, `routeSpecificRscsPlus` or `individual`. |
| `routeReductionFactor` | number 0.83–1.0 or null | | no | Route factor applied. |

## Stack

| Field | Type | Required | Meaning |
|---|---|---|---|
| `bayNo`, `rowNo` | string | yes | Bay and row. |
| `isOnDeck` | boolean | yes | `true` on deck, `false` in the hold. |
| `acceleration` | object | yes | Accelerations used for the stack (below). |
| `containers` | array | yes | One entry per container, bottom to top. |

### acceleration

| Field | Type | Required | Meaning |
|---|---|---|---|
| `basis` | string | yes | Acceleration model used. |
| `units` | string | yes | `"m/s2"`, meaning m/s². ABS gives its accelerations as multiples of g instead; see the [ABS page](../classes/abs.md#result). |
| `angularUnits` | string or null | no | `"rad/s2"`, meaning rad/s², when angular accelerations are given. No calculation in this release gives them. |
| `referenceX` | number | no | Longitudinal reference position, m forward of AP. |
| `tiers` | array | yes | One entry per tier (below). |

Each tier:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `tierNo` | string | yes | Tier. |
| `zCg` | number | yes | Height of the centre of gravity used, m above the baseline. |
| `tierIndex` | integer or null | no | Index of the tier, from 0 at the bottom. |
| `factorG`, `longitudinalFactorG`, `verticalFactorG` | number or null | no | Transverse, longitudinal and vertical acceleration as a multiple of g. |
| `ax`, `ay`, `az` | number or null | no | Linear accelerations, m/s². |
| `alphaX`, `alphaY`, `alphaZ` | number or null | no | Angular accelerations, rad/s². |
| `loadCases` | array | no | Accelerations per load case: `loadCaseId`, `motionCase` (1–6), `ax`, `ay`, `az`. |

A class whose rules give combined design forces rather than separate accelerations reports what its rules define; `provenance.accelerationOutputBasis` says which.

## Container

| Field | Type | Required | Meaning |
|---|---|---|---|
| `cellPos`, `tierNo` | string | yes | As in the request. |
| `tierIndex` | integer ≥ 0 | yes | Index of the tier, from 0 at the bottom. |
| `geometry` | object | yes | Position and size as calculated (below). |
| `loadCases` | array | yes | Forces per load case (below). |

### geometry

| Field | Unit | Meaning |
|---|---|---|
| `x` | m | Longitudinal position, forward of AP. |
| `y` | m | Transverse position, port positive. |
| `zBottom`, `zTop`, `zCg` | m | Bottom, top and centre of gravity above the baseline. |
| `length`, `width`, `height` | mm | Size. |
| `weight` | kg | Mass. |
| `cgRatio` | | Height of the centre of gravity divided by the height. |

## Load case

| Field | Type | Required | Meaning |
|---|---|---|---|
| `loadCaseId` | string | yes | Load case id; class-specific. |
| `condition` | string | yes | Loading direction or condition. |
| `face` | string | yes | Face the results belong to. |
| `results` | object | yes | Forces found (below). |
| `appliedLoad` | object | no | Forces applied to the container, kN: `inertia`, `wind`, `greenSea`, each `{x, y, z}`. Accepts only these fields. |
| `column` | string or null | no | For a 20 ft pair calculated column by column: `fore` or `aft`. |
| `wind` | string or null | no | As in `simple`. |
| `windDirection` | string or null | no | Wind direction of the load case. |
| `statusCode`, `statusDescription` | | no | The calculation's own status for the load case, as in `simple`. |
| `runId`, `inputDigest`, `sourceFace`, `resultType` | | no | As in `simple`. |

### results

Forces in kN. Which fields appear depends on the class and the load case; the most common are:

| Field | Meaning |
|---|---|
| `transverseRacking` | Racking force on the end frame. |
| `longitudinalRacking` | Racking force on the side wall. |
| `twistlockShear`, `twistlockVertical` | Fitting forces by corner, for example `{"FPB": 21.5, "FSB": 21.5}`. Vertical: compression positive, lifting negative, with the same sign as the `simple` check `twistlockVertical` (its `value` and `axialForce`). |
| `cornerPost` | By corner: `{ "compression", "tension" }`, both ≥ 0. |
| `lashing` | Rod forces, by position. |
| `displacement` | Displacements by corner, mm. |
| `governingDirections` | For each envelope result, the load direction that governs it. Accepts only the listed result names. |
| `directionalTransverseRackingByFrame` | Signed racking per end frame (`fore`, `aft`) for each direction (`toStarboard`, `toPort`). |
| `directionalTransverseRackingBreakdownByFrame` | The same, split into `rulesLoad`, `lashingContribution` and `total`. |
| `directionalSignedVerticalContactForceByCorner` | Signed vertical contact force at each bottom corner, for each direction. |
| `verticalForceContainerBottom`, `directVerticalContactForceContainerBottom` | Vertical contact force at the container bottom. |
| `directFittingVerticalTensionContainerBottom`, `...Corner` | Largest fitting tension at the container bottom, and its corner. |
| `foundationSupportCompressionByCorner` | Compression at each foundation corner of the bottom container, with `foundationSupportCompressionDirectionsByCorner`. |
| `cornerPostTension` | Lifting at the container bottom, as the `cornerPostTension` check reports it. |
| `longitudinalContainerForce`, `verticalContainerForceDownward` | Longitudinal and downward vertical force on the container. |
| `directionalStructuralResults`, `governingStructuralResult` | For longitudinal load cases: results `toFore` and `toAft`, and their envelope. |

The objects with a fixed set of fields (for example the directional results) accept only those fields.

## holdStacks (ABS)

ABS calculates an in-hold stack in cell guides in closed form. Each entry of `holdStacks` gives the full record, with the governing corner post check in `cornerPostCompression`. In `simple`, every container of the stack carries its own corner post check, in its `other` face. The record is described on the [ABS page](../classes/abs.md#hold-stacks). It accepts only its listed fields.

## Example

Part of one load case of the [ABS sample](../../samples/abs/response.json): the fore end of the second-tier container in row 16, loaded towards starboard. Both bottom fittings are in compression, so their `twistlockVertical` is positive.

```json
{
  "loadCaseId": "ABS-CA-AVMAX-TOSTBD",
  "condition": "transverse",
  "face": "fore",
  "wind": "noWind",
  "appliedLoad": { "inertia": { "y": -43.32237, "z": -114.536087 } },
  "results": {
    "transverseRacking": 57.768987,
    "twistlockShear": { "FPB": 23.753591, "FSB": 23.753591 },
    "twistlockVertical": { "FPB": 55.204115, "FSB": 195.123621 },
    "cornerPost": { "FPB": { "compression": 25.188029, "tension": 0.0 },
                    "FSB": { "compression": 68.523315, "tension": 0.0 } }
  }
}
```

## See also

- [Simple result](simple.md)
- What each class fills: [ABS](../classes/abs.md#result), [BV](../classes/bv.md#result), [DNVGL](../classes/dnvgl.md#result)
