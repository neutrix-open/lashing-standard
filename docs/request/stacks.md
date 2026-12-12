# stacksOnDeck and stacksInHold

The container stacks: one entry per row of a bay, with its tiers from bottom to top, the containers in each tier, the fittings under them and the rods attached to them. Common to every class; the class pages say how each class treats hold stacks and which values it does not use.

- `stacksOnDeck` (array, required, may be empty): stacks standing on deck or on hatch covers.
- `stacksInHold` (array, required, may be empty): stacks in the hold.

Both arrays hold the same kind of object.

```
stack
  slots[]            tiers, from bottom to top
    cells[]          the containers of the tier
      twistlocks[]   fittings under the container, by bottom corner
      lashings[]     rods attached to the container
      windExposure   wind on each face
```

- [Stack](#stack)
- [Slot](#slot)
- [Cell](#cell)
- [Wind exposure](#wind-exposure)
- [Twistlocks](#twistlocks)
- [Lashings](#lashings)
- [Securing point](#securing-point)
- [Racking stiffness](#racking-stiffness)
- [Acceptance context](#acceptance-context)
- [On-deck cell guides](#on-deck-cell-guides)
- [Wind screen below a raised stack](#wind-screen-below-a-raised-stack)

## Stack

| Field | Type | Unit | Required | Scope | Meaning |
|---|---|---|---|---|---|
| `bayNo` | string | | yes | common | Bay of the stack; must be listed in `bays`. |
| `rowNo` | string | | yes | common | Row of the stack; listed in the bay's `deckRows` or `holdRows` when those are given. |
| `tcg` | number | m | yes | common | Transverse position of the stack centre, port positive. |
| `bottomZ` | number | m | yes | common | Height of the support plane above the baseline: the deck, hatch cover or foundation directly under the base locks. |
| `slots` | array | | yes | common | Tiers from bottom to top; at least one. |
| `bayStacks` | array | | no | common | The stack's bay positions by `longarFlag`: the bay of each 20 ft position, each with optional mass and support plane (below). |
| `cellGuides` | object | | no | common | On-deck cell guides around the stack. See [On-deck cell guides](#on-deck-cell-guides). |
| `windScreenBelow` | object | | no | common | Closed ship structure under a raised stack. See [Wind screen below a raised stack](#wind-screen-below-a-raised-stack). |

### bayStacks

`bayStacks` gives the bay of each 20 ft position (`longarFlag` `1` and `2`), and the support plane of a row whose fore and aft 20 ft positions stand on different planes. A container's bay is never read from its `cellPos`. Each entry accepts only these fields.

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `bayNo` | string | | yes | Bay of the position. |
| `longarFlag` | integer | | yes | `1` fore 20 ft position, `2` aft 20 ft position, `3` the whole slot. |
| `stackWeight` | number ≥ 0 | kg | no | Mass of the position. Information only; not a calculation input. |
| `bottomZ` | number | m | no | Support plane of the position. Omitted: `stack.bottomZ`. |

## Slot

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `tierNo` | string | yes | common | Tier number as in the stowage plan, for example `"82"`. A label, not an index. |
| `cells` | array | yes | common | The containers of the tier: one 40 ft (or longer) container, or two 20 ft containers (`longarFlag` 1 and 2). |

## Cell

One container.

| Field | Type | Unit | Required | Default | Scope | Meaning |
|---|---|---|---|---|---|---|
| `cellPos` | string | | yes | | common | Your stable identifier of the cell, for example `"421682"` (bay, row, tier). An identifier only: no bay or position is read from it. |
| `longarFlag` | integer | | yes | | common | `1` fore 20 ft position, `2` aft 20 ft position, `3` the whole slot. |
| `weight` | number ≥ 0 | kg | yes | | common | Gross mass. `0` marks a container whose mass is not known; see [Concepts](../concepts.md#containers-whose-mass-is-not-known). |
| `height` | number > 0 | mm | yes | | common | External height, for example 2591 or 2896. |
| `length` | number > 0 | mm | yes | | common | External length, for example 6058 or 12192. |
| `width` | number > 0 | mm | yes | | common | External width, for example 2438. |
| `doorSide` | string or null | | no | class-specific | common | `fore`, `aft` or `unknown`. |
| `isoSizeType` | string or null | | no | | common | ISO 6346 size and type code, for example `45G1`. |
| `propertyProfileId` | string or null | | no | | common | Id of a set in `equipment.containerPropertyProfiles`. |
| `cgRatio` | number 0–1 or null | | no | class default | common | Height of the centre of gravity divided by the container height. |
| `windHeightRatio` | number 0–1 or null | | no | 0.5 | common | Height of the wind resultant divided by the container height. |
| `windExposure` | object | | yes | | common | Wind on each face. See [Wind exposure](#wind-exposure). |
| `twistlocks` | array | | yes | | common | Fittings under the container. See [Twistlocks](#twistlocks). May be empty (for example in the hold). |
| `twistlockId` | string or null | | no | | common | Id of the fitting under the container, for a calculation that does not need fittings by corner. |
| `lashings` | array | | yes | | common | Rods attached to the container. See [Lashings](#lashings). May be empty. |
| `rackingStiffness` | object | kN/mm | no | class default | common | See [Racking stiffness](#racking-stiffness). |
| `acceptanceContext` | object | | no | | common, with a DNVGL part | See [Acceptance context](#acceptance-context). |

## Wind exposure

`windExposure` gives the wind on each of the four faces: `fore`, `aft`, `port`, `starboard`, all required. Opposite faces are separate inputs; they are never netted. Each face object accepts only its listed fields.

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `force` | number ≥ 0 | kN | yes | Design wind load on the whole face at 100 % exposure. `0` means that no load is given, not that there is no wind (see below). |
| `percent` | number 0–100 | % | yes | Exposed part of the face. `0` means no exposure and no wind, for every class. |
| `reductionFactor` | number 0–1 | | no | Exposure factor from the rules. Omitted: 1. |
| `centerHeightRatio` | number 0–1 or null | | no | Height of the wind resultant above the container bottom divided by the container height. Omitted: `windHeightRatio`, then 0.5. |
| `percentFore` | number 0–100 | % | no | Side faces only: exposed part of the fore half of the side. |
| `percentAft` | number 0–100 | % | no | Side faces only: exposed part of the aft half of the side. |

Rules:

- The load on a face is `force × percent / 100 × reductionFactor`.
- With `force: 0`, a class whose rules prescribe the wind pressure applies its own pressure to the exposed area that `percent` describes. So a planner that knows the exposure but not each class's pressure sends `percent` with `force: 0`, and every class loads the same exposure in its own way. A positive `force` replaces the rules pressure.
- `percentFore` and `percentAft` are sent together or not at all, and `percent` must equal their mean within 0.01. A face that breaks either rule is rejected.
- Wind from port acts toward starboard (−Y); wind from fore acts toward aft (−X).

How each class reads the exposure is on its class page.

## Twistlocks

`cell.twistlocks` places fittings under the bottom corners of the container. Each entry:

| Field | Type | Required | Meaning |
|---|---|---|---|
| `id` | string | yes | Id in `equipment.twistlocks`. |
| `corner` | string | yes | Bottom corner: `FPB`, `FSB`, `APB` or `ASB`. |

A 20 ft pair in a 40 ft slot has its twistlocks at the outer corners (the fore end of the fore container, the aft end of the aft container) and the midlocks at the inner corners where the two meet.

## Lashings

`cell.lashings` lists the rods attached to the container. Each entry:

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `rodId` | string | | yes | Id in `equipment.lashingRods`. |
| `corner` | string | | yes | Container corner the rod is attached to, for example `FPB`. |
| `dx` | number or null | mm | no | Longitudinal component of the vector from the corner to the securing point. |
| `dy` | number or null | mm | no | Transverse component, port positive. |
| `dz` | number or null | mm | no | Vertical component, up positive. |
| `angle` | number or null | deg | no | Angle of the rod from the vertical in the transverse (Y-Z) projection, 0 to 90: `atan2(abs(dy), abs(dz))`. A magnitude; the side comes from `style`. Read only when the vector is not given, and only by DNVGL. |
| `totalLength` | number > 0 or null | mm | no | Length of the rod between its attachment points. |
| `pretension` | number ≥ 0 or null | kN | no | Pretension. |
| `style` | string or null | | no | Arrangement: `cross` (inward, across the container), `external` (outward) or `vertical`. |
| `securingPoint` | object or null | | no | The securing point and its support. See [Securing point](#securing-point). |

Rules:

- The vector `dx`, `dy`, `dz` is in **millimetres** and runs **from the container corner to the securing point**. `sqrt(dx² + dy² + dz²)` is the rod length in mm and is comparable with `totalLength`.
- A rod is given by its vector (plan A), whole: `dx`, `dy` and `dz` together. Without a vector, `angle`, `totalLength` and `style` together give it (plan B), with no longitudinal offset of the securing point. Only DNVGL takes plan B; ABS and BV leave a stack with a rod without a vector out (`ABS_ROD_VECTOR_REQUIRED`, `BV_ROD_VECTOR_REQUIRED`).
- When a vector and a `totalLength` are both given and differ by more than 1 mm, the vector is used: ABS calculates the rod at the vector's length and reports the `totalLength` as not used (`ABS_INPUT_NOT_USED`). (The other classes follow this rule later; DNVGL refuses the difference today.)
- The geometry given by the vector is the authority; `style` names the arrangement but does not override the vector.

## Securing point

`lashing.securingPoint` describes where the rod is fixed on the ship and how that point moves under load. All fields are optional; the object accepts further members, but this standard defines none besides those listed.

| Field | Type | Unit | Meaning |
|---|---|---|---|
| `pointId` | string | | Identifier of the securing point; rods on one point carry one id. |
| `x`, `y`, `z` | number or null | m | Position of the point in ship coordinates. |
| `stiffness` | number ≥ 0 | kN/mm | Axial stiffness of the support, in series with the rod. |
| `effectiveStiffness` | number ≥ 0 or null | | Multiplier on the rod stiffness for the support (1.0 = 100 %). |
| `transverseDeformation` | number ≥ 0 | mm | Deformation of the supporting structure under the design transverse load, in the direction of that load. A magnitude; not a clearance and not a stiffness. Transverse load cases only. |
| `transverseStiffness` | number > 0 | kN/mm | Effective transverse stiffness at the point: transverse force divided by transverse deflection, the whole structure below included. |
| `longitudinalDeformation` | number ≥ 0 | mm | Deformation of the supporting structure under the design longitudinal load. Longitudinal load cases only. |
| `supportElevation` | number | m | Height of the platform holding the point (lashing bridge level, hatch cover, deck) above the baseline. |
| `bridgeId` | string | | The lashing bridge the point belongs to. |
| `bridgeBaseElevation` | number | m | Height of that bridge's base above the baseline; equal for all points of one `bridgeId`. |
| `bridgeTier` | string or null | | Label of the bridge tier. Not a calculation input. |
| `provenance` | object | | Source of `transverseDeformation`, `transverseStiffness`, `longitudinalDeformation`, `supportElevation` and `bridgeBaseElevation`: each `{ "evidenceBasis": ..., "reference": ... }`, with `evidenceBasis` one of `yardDrawing`, `structuralCalculation`, `surveyMeasurement`, `rulesProvision`. An estimate omits `evidenceBasis` and states its basis in `reference`. Accepts only these fields. |

For each rod and each value a class uses, the value is taken in this order: (1) the value declared on the point; (2) the class rule default, where the class has one (for example from `supportElevation`); (3) none: the support is rigid. A class that does not use a declared value says so with a warning. The class pages list which values each class uses.

## Racking stiffness

Optional, for special containers or test data. Standard ISO containers normally omit it and the class uses its rules value. All values in kN/mm. Accepts only these fields.

| Field | Meaning |
|---|---|
| `transverse` | End-frame racking stiffness, both ends. |
| `longitudinal` | Side-wall racking stiffness, both sides. |
| `fore`, `aft` | One end frame; takes precedence over `transverse`. |
| `port`, `starboard` | One side wall; takes precedence over `longitudinal`. |
| `provenance` | Source of the values, as [propertyProvenance](equipment.md#propertyprovenance). |

A missing or null value requests the class default; `0` is an explicit zero stiffness.

## Acceptance context

Facts about the container that select a permissible force. They are never inferred from the type code. Accepts only these fields; at least one is required.

| Field | Values | Scope | Meaning |
|---|---|---|---|
| `isoContainerConstruction` | `closedBox`, `nonClosedBox` | common | Construction of the container; selects the longitudinal racking limit where the rules distinguish it. |
| `dnv.cornerPostCompressionBasis` | `general848`, `bothEndsCellGuidedAndLowermostCertified942` | DNVGL | `general848`: the general 848 kN corner post limit. `bothEndsCellGuidedAndLowermostCertified942`: both ends in cell guides and the lowermost-tier containers certified for 942 kN. |

Missing context is not guessed: the affected checks stay ineligible for approval.

## On-deck cell guides

`stack.cellGuides` declares cell guides around an on-deck stack, as on a hatchless ship. Accepts only these fields.

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `coverage` | string | | yes | `toTopZ`: guides up to `topZ`. `fullHeight`: guides over every loaded tier. `unknown`: guides present, height not known. |
| `topZ` | number | m | with `toTopZ` only | Top of the guides above the baseline. Not allowed with the other coverages. |

Rules:

1. `toTopZ`: a container whose top is at or below `topZ` (within 0.5 mm) stands in the guides, which take its lateral loads. Containers above `topZ` are secured as on deck. A container's top is counted from `stack.bottomZ` with container heights only.
2. `fullHeight`: every container stands in the guides. Send it only when the guides are known to reach above the stack.
3. `unknown`: the stack is not calculated. It is answered alone with the reason `CELL_GUIDE_HEIGHT_UNKNOWN`; the other stacks are calculated.
4. A calculation that does not model on-deck guides answers a `toTopZ` or `fullHeight` stack alone with the reason `CELL_GUIDE_NOT_MODELLED` and calculates the others. A stack with declared guides is never calculated as a free-standing one.

## Wind screen below a raised stack

A stack standing on structure above its neighbours' support plane screens the neighbouring stacks from transverse wind as a container column would. `stack.windScreenBelow` declares that structure. Accepts only this field.

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `fromZ` | number | m | yes | Bottom of the screening structure above the baseline. Must be below `stack.bottomZ`. |

Rules:

1. The structure fills the stack's footprint from `fromZ` up to `stack.bottomZ` and shields as a closed body. Wind on it is not a container load.
2. Declare only structure that is closed over that height. Open frames, posts and platforms are not screens.
3. A calculation that cannot represent a declared screen fails every stack whose wind depends on it, with the reason `WIND_SCREEN_NOT_REPRESENTABLE`, rather than calculating their wind for a different geometry.

## Example

One on-deck stack with two tiers; the upper container is lashed with four external rods from its bottom corners.

```json
{
  "bayNo": "42",
  "rowNo": "16",
  "tcg": 20.32,
  "bottomZ": 27.0,
  "slots": [
    {
      "tierNo": "82",
      "cells": [
        {
          "cellPos": "421682", "longarFlag": 3, "weight": 26000.0,
          "height": 2896.0, "length": 12192.0, "width": 2438.0,
          "isoSizeType": "45G1", "doorSide": "aft", "cgRatio": 0.5,
          "twistlocks": [
            { "id": "BL", "corner": "FPB" }, { "id": "BL", "corner": "FSB" },
            { "id": "BL", "corner": "APB" }, { "id": "BL", "corner": "ASB" }
          ],
          "lashings": [],
          "windExposure": {
            "fore": { "force": 0.0, "percent": 0.0 },
            "aft": { "force": 0.0, "percent": 0.0 },
            "port": { "force": 0.0, "percent": 100.0 },
            "starboard": { "force": 0.0, "percent": 0.0 }
          }
        }
      ]
    },
    {
      "tierNo": "84",
      "cells": [
        {
          "cellPos": "421684", "longarFlag": 3, "weight": 22000.0,
          "height": 2896.0, "length": 12192.0, "width": 2438.0,
          "isoSizeType": "45G1", "doorSide": "aft", "cgRatio": 0.5,
          "twistlocks": [
            { "id": "SAT", "corner": "FPB" }, { "id": "SAT", "corner": "FSB" },
            { "id": "SAT", "corner": "APB" }, { "id": "SAT", "corner": "ASB" }
          ],
          "lashings": [
            { "rodId": "ROD25", "corner": "FPB", "dx": 0.0, "dy": 2200.0, "dz": -2900.0, "style": "external" },
            { "rodId": "ROD25", "corner": "FSB", "dx": 0.0, "dy": -2200.0, "dz": -2900.0, "style": "external" },
            { "rodId": "ROD25", "corner": "APB", "dx": 0.0, "dy": 2200.0, "dz": -2900.0, "style": "external" },
            { "rodId": "ROD25", "corner": "ASB", "dx": 0.0, "dy": -2200.0, "dz": -2900.0, "style": "external" }
          ],
          "windExposure": {
            "fore": { "force": 0.0, "percent": 0.0 },
            "aft": { "force": 0.0, "percent": 0.0 },
            "port": { "force": 0.0, "percent": 100.0 },
            "starboard": { "force": 0.0, "percent": 0.0 }
          }
        }
      ]
    }
  ]
}
```

## See also

- [Addressing](../concepts.md#addressing-bay-row-tier-cell-corner), [Coordinates and signs](../concepts.md#coordinates-and-signs)
- [Equipment](equipment.md), [Bays](bays.md)
- How each class reads stacks: [ABS](../classes/abs.md#how-abs-reads-the-common-fields), [BV](../classes/bv.md#how-bv-reads-the-common-fields), [DNVGL](../classes/dnvgl.md#how-dnvgl-reads-the-common-fields)
