# ABS

How a request with `target: "ABS"` is read and answered: the ABS Requirements for Certification of Container Securing Systems (March 2026). This page covers what is specific to ABS; the common format is in the [request](../request/README.md) and [response](../response/README.md) references.

## Rule editions and acceleration

| `classOptions.ruleEdition` | Rules | `calculation.acceleration` | Container limits |
|---|---|---|---|
| `ABS-2026-03` | ABS Requirements for Certification of Container Securing Systems, March 2026 | provider `ABS`, method `abs-requirements-2026-03`, `ruleEdition` `ABS-2026-03` | End wall racking 150 kN, side wall racking 150 kN, corner post compression 848 kN, vertical tension at a bottom corner fitting 250 kN (3/5 Table 3) |

- This is the only edition. Any other value is rejected with `UNSUPPORTED_RULE_EDITION`; a blank one with `REQUIRED`.
- The checks carry `acceptanceRuleEdition: "ABS-REQUIREMENTS-CSS-2026"`.
- The sample uses `calculation.solver` `{"provider": "Neutrix", "method": "abs", "modelVersion": "2026.12"}`; see [calculation](../request/calculation.md) for what these values mean.

## Class options

`classOptions.abs`:

| Field | Type | Unit | Default | Meaning |
|---|---|---|---|---|
| `routeId` | string or null | | `"0"` | ABS route, `"0"` to `"12"`. `"0"` is unrestricted service. |
| `routes` | array of `{ "id", "active" }` | | | Routes of the vessel and which one is active. At most one may be active; ids as `routeId`. |
| `analysisMode` | string or null | | `AOnly` | `AOnly`: Condition A only. `A+B`: Conditions A and B. |
| `windPressure` | number ≥ 0 or null | kN/m2 | rules value | Base wind pressure. |

With `AOnly` the longitudinal load cases (Condition B) are not evaluated and the warning `ABS_CONDITION_B_NOT_EVALUATED` says so. Send `A+B` for a complete calculation.

`classOptions.permissibleForces` is not used: ABS always checks against the container limits of its rules (above). A declared value is reported with `ABS_INPUT_NOT_USED`; send `"permissibleForces": { "container": {} }`.

## How ABS reads the common fields

**Vessel and loading.**

- `vessel.hasBilgeKeels` is required. Omitted, the request is rejected; it is never assumed.
- The roll centre is taken from `loading.vcg`, else `vessel.vcg`, else `vessel.rollCenter`. Without any of them it is estimated as D/4 + d/2 (6/3.5.2) and the warning `ABS_ROLL_CENTRE_ESTIMATED` says so.
- The pitch centre is taken from `vessel.pitchCenter`, else `vessel.lcf`; without either it is estimated at 0.45 L.

**Containers.**

- A container whose `doorSide` is `unknown` or omitted is calculated with its door aft; the warning `DOOR_SIDE_ASSUMED_AFT` gives the number of such containers.
- `weight: 0` is refused on deck (error at the cell's `weight`); in the hold it is accepted and counts as no mass.
- `rackingStiffness.transverse` and `.longitudinal`, when positive, replace the rules racking springs of the end frames and side walls. Otherwise ABS uses its default springs, with a separate spring for the door end.

**Rods.** Every rod needs its vector `dx`, `dy`, `dz`; a rod without it leaves the stack out (`ABS_ROD_VECTOR_REQUIRED`). ABS takes one rod per corner; a second rod on the same corner leaves the stack out (`ABS_ROD_CORNER_DUPLICATE`).

**Securing points.** ABS takes the lashing bridge as rigid. Declared `transverseDeformation`, `longitudinalDeformation` and `transverseStiffness` are not used and are reported with `SECURING_POINT_VALUE_NOT_USED_BY_TARGET`.

**Wind.** The wind exposure is read as the [common rules](../request/stacks.md#wind-exposure) state: with `force: 0` ABS applies its rule wind pressure (or `classOptions.abs.windPressure`) to the exposed area. When no container is exposed the warning `ABS_WIND_EXPOSURE_NONE` says so.

**Stacks in the hold.** See [Hold stacks](#hold-stacks).

## Load cases

| `loadCaseId` | Condition | Meaning |
|---|---|---|
| `ABS-CA-AVMAX-TOSTBD`, `ABS-CA-AVMAX-TOPORT` | A (transverse) | Roll with the largest vertical acceleration, loading towards starboard or port. |
| `ABS-CA-AVMIN-TOSTBD`, `ABS-CA-AVMIN-TOPORT` | A (transverse) | Roll with the smallest vertical acceleration. |
| `ABS-CA-AVMIN-PORTWIND`, `ABS-CA-AVMIN-STBDWIND` | A (transverse) | As above, with wind from port or starboard. |
| `ABS-CB-AVMAX-TOAFT`, `ABS-CB-AVMAX-TOFORE` | B (longitudinal) | Pitch and heave with the largest vertical acceleration, loading towards aft or fore. |
| `ABS-CB-AVMIN-TOAFT`, `ABS-CB-AVMIN-TOFORE` | B (longitudinal) | The same with the smallest vertical acceleration. |
| `ABS-CB-HOLD-CPC` | B | Corner post compression of a stack in hold cell guides. |
| `ABS-HOLD-20FT-PAIR` | | Permissible average mass of a 20 ft column in 40 ft hold cell guides. |

Condition A loads the end frames: its checks are on the `fore` and `aft` faces and carry `transverseDirection`. Condition B loads the side walls: its checks are on the `port` and `starboard` faces and carry `longitudinalDirection`. A 20 ft pair under a 40 ft container is calculated column by column, and each load case says which in `column`.

## Result

**Check items** in `simple`: `rackingTransverse`, `rackingLongitudinal`, `lashingTension` (one per rod, with `inputIndex`, `corner` and `equipmentId`), `twistlockShear`, `twistlockVertical`, `cornerPostCompression`, `cornerPostTension`, and for hold stacks `cornerPostCompression` on the `other` face and `stackWeight`.

**Corner post load.** On deck, `cornerPostCompression` of a container is the load its corner post takes from the containers stacked above it; the top container of a stack carries 0. In the hold it is the closed-form `C_B(i)` at the container's bottom, which includes its own mass (see [Hold stacks](#hold-stacks)).

**Load case fields.** `lcId`, `selector` (for example `AVMax`) and `statusCode` are the calculation's own identifiers. Status code 2000 marks the nonlinear result. Status codes 1001, 1003 and 1004 mark linear results (an internal rod, a top rod on the slack side, a twistlock below the top lashing in compression): in those load cases the twistlock clearances are not modelled, and the warning `ABS_LINEAR_RESULT` says so. An undocumented status code gives `ABS_STATUS_UNDOCUMENTED`.

**Allowables.** `simple.allowables.container` lists the four rules limits.

**Detail.** For each load case `results` gives `transverseRacking` or `longitudinalRacking`, `twistlockShear` and `twistlockVertical` by corner, `cornerPost` by corner, the rod forces and the displacements, and `appliedLoad` gives the inertia and wind forces. `shipMotion` gives the roll and pitch angles and periods, and where the roll and pitch centres were taken from. `stack.acceleration.tiers` gives, per tier, the Condition A transverse and vertical and the Condition B longitudinal and vertical accelerations as multiples of g.

## Hold stacks

ABS treats an in-hold stack as standing in cell guides, not lashed. It is calculated in closed form by the ABS Requirements, and the warning `ABS_HOLD_CELL_GUIDE_CLOSED_FORM` says so.

- **Condition B governs** (6/3.7): the lateral loads go to the guides (6/7.9), so corner post compression is the check; Condition A is not evaluated.
- **Corner post compression** (6/5.9, 6/7.11), at the bottom and top of every container: `C_B(i) = Σ(j ≥ i) m_j · a_v,j / 4` and `C_T(i) = Σ(j > i) m_j · a_v,j / 4`, with `m` in t and `a_v` the Condition B largest vertical acceleration at the container's centre of gravity. The limit is 848 kN.
- **20 ft pair in 40 ft guides** (6/7.11): each 20 ft column, with any 40 ft containers above it at their full mass, is a column for the compression. The average mass of the column's 20 ft containers above its lowest tier is checked against 6/7.11.3 Table 2 (no 40 ft above) or Table 3 (a 40 ft above), read for the column's 20 ft tiers and the Condition A transverse acceleration at the roll centre. A column above 0.65 g or over 12 tiers is `notEvaluated`.
- **Not evaluated:** the support structure under the first tier, and each 20 ft container's own rating.
- **Refused:** a lashed hold cell (`ABS_HOLD_CELL_GUIDE_LASHING_NOT_SUPPORTED`); a container that is neither 20 ft nor 40 ft (`ABS_HOLD_CONTAINER_LENGTH_UNSUPPORTED`).

In `simple`, the stack is listed with `isOnDeck: false`. Each container's `other` face carries load case `ABS-CB-HOLD-CPC` with `cornerPostCompression` at `position: "bottom"` (`C_B(i)` against 848 kN, with `axialForce`). For a pair, the lowest 20 ft of each column also carries `stackWeight` in load case `ABS-HOLD-20FT-PAIR` (`unit: "t"`), and the load case carries `column`.

In `detail`, `holdStacks[]` gives the full record:

| Field | Meaning |
|---|---|
| `stackIndex`, `bayNo`, `rowNo`, `isOnDeck` | The stack (`isOnDeck` is `false`). |
| `support` | `cellGuidesBothEnds` or `cellGuides40ftWith20ftPair`. |
| `loadCaseId`, `reference`, `gravity` | `ABS-CB-HOLD-CPC`, the rules clauses, g in m/s². |
| `containers[]` | Per container: `cellPos`, `tierNo`, `column`, `massT`, `xM`, `zCgM`, `verticalAccelerationG`, `cornerPostBottomKn`, `cornerPostTopKn`. |
| `cornerPostCompression` | The governing check: `cellPos`, `tierNo`, `column`, `location` (`top` or `bottom`), `valueKn`, `allowableKn`, `allowableReference`, `utilization`, `status`. |
| `pairStackMass[]` | Per 20 ft column: `column`, `tiers20ft`, `toppedBy40ft`, `table`, `transverseAccelerationAtRollCenterG`, `tableRowG`, `tableTiers`, `massAboveLowestT`, `averageMassAboveLowestT`, `permissibleAverageMassT`, `utilization`, `status`, `reason`. |

## Output

All four modes: `simple`, `detail`, `both`, `compact`.

## Warnings and errors

The main ABS-specific codes. Other codes may occur; treat a code you do not know by the list it is in.

| Code | Kind | Meaning |
|---|---|---|
| `ABS_INPUT_NOT_USED` | warning | A declared value is not used by ABS (for example `permissibleForces`). |
| `ABS_ROLL_CENTRE_ESTIMATED` | warning | The roll centre was estimated as D/4 + d/2. |
| `ABS_CONDITION_B_NOT_EVALUATED` | warning | `analysisMode` is `AOnly`. |
| `ABS_LINEAR_RESULT` | warning | Some Condition A load cases are linear results (status 1001, 1003, 1004). |
| `ABS_STATUS_UNDOCUMENTED` | warning | A load case returned an undocumented status code. |
| `ABS_WIND_EXPOSURE_NONE` | warning | No container is exposed to wind. |
| `ABS_HOLD_CELL_GUIDE_CLOSED_FORM` | warning | Hold stacks were calculated in closed form. |
| `DOOR_SIDE_ASSUMED_AFT` | warning | Containers without a known door end were calculated with the door aft. |
| `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` | warning | A declared securing-point value is not used. |
| `ABS_ROD_VECTOR_REQUIRED` | error, per stack | A rod has no vector. |
| `ABS_ROD_CORNER_DUPLICATE` | error, per stack | Two rods on one corner. |
| `ABS_STACK_NOT_CALCULATED` | error, per stack | The stack could not be calculated. |
| `ABS_HOLD_CELL_GUIDE_LASHING_NOT_SUPPORTED` | error, per stack | A hold cell is lashed. |
| `ABS_HOLD_CONTAINER_LENGTH_UNSUPPORTED` | error, per stack | A hold container is neither 20 ft nor 40 ft. |
| `UNSUPPORTED_RULE_EDITION` | error | `classOptions.ruleEdition` is not `ABS-2026-03`. |

## Sample

[samples/abs](../../samples/abs): bay 42 with two on-deck stacks (rows 16 and 14, external lashings from the bottom corners of the second tier) and one hold stack (row 02), `analysisMode: "A+B"`. The main pair, `request.json` and `response.json`, uses output mode `both`; `request-compact.json` and `response-compact.json` are the same request in output mode `compact`. What to look at:

- `loadCombinationCoverage`: the ten Condition A and B load cases and `ABS-CB-HOLD-CPC`, all evaluated.
- Condition A checks on `fore`/`aft`, Condition B checks on `port`/`starboard`.
- The hold stack: one `cornerPostCompression` check per container on the `other` face.
- In `detail`: `shipMotion`, the per-load-case forces of each container, and the hold stack record `detail.holdStacks`.
- Warnings `ABS_LINEAR_RESULT` and `ABS_HOLD_CELL_GUIDE_CLOSED_FORM`.
