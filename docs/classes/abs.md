# ABS

How a request with `target: "ABS"` is read and answered: the ABS Requirements for Certification of Container Securing Systems (March 2026). This page covers what is specific to ABS; the common format is in the [request](../request/README.md) and [response](../response/README.md) references.

## Rule editions and acceleration

| `classOptions.ruleEdition` | Rules | `calculation.acceleration` | Container limits |
|---|---|---|---|
| `ABS-2026-03` | ABS Requirements for Certification of Container Securing Systems, March 2026 | provider `ABS`, method `abs-requirements-2026-03`, `ruleEdition` `ABS-2026-03` | End wall racking 150 kN, side wall racking 150 kN, corner post compression 848 kN, vertical tension at a bottom corner fitting 250 kN (3/5 Table 3) |

- This is the only edition. Any other value is rejected with `UNSUPPORTED_RULE_EDITION`; a blank one with `REQUIRED`.
- Checks against a rules limit (racking, corner posts, and in the hold the permissible stack mass) carry `allowableBasis: "rulesStrengthLimit"` and `acceptanceRuleEdition: "ABS-REQUIREMENTS-CSS-2026"`. Checks against a declared safe working load (rods, twistlocks) carry `acceptanceRuleEdition: null`.
- `calculation.solver` names the implementation that answers, with the values its provider publishes; see [calculation](../request/calculation.md). The sample uses `{"provider": "Neutrix", "method": "abs", "modelVersion": "2026.12"}`. An implementation that runs ABS's own calculation program is named with provider `ABS`, the method name published for it, and as `modelVersion` the file name of that program, alone or followed by a space, `sha256:` and the 64 lowercase hexadecimal digits of the program file's SHA-256. With the digest, only the program with that digest answers; any other refuses the request with `ABS_SOLVER_BUILD_UNAVAILABLE`. A `solver` the implementation does not answer is refused with `ABS_SOLVER_UNSUPPORTED`.

## Class options

`classOptions.abs`:

| Field | Type | Unit | Default | Meaning |
|---|---|---|---|---|
| `routeId` | string or null | | `"0"` | ABS route, `"0"` to `"12"`. `"0"` is unrestricted service. |
| `routes` | array of `{ "id", "active" }` | | | Routes of the vessel and which one is active. At most one may be active; ids as `routeId`. |
| `analysisMode` | string or null | | `AOnly` | `AOnly`: Condition A only. `A+B`: Conditions A and B. |
| `windPressure` | number ≥ 0 or null | kN/m2 | rules value | Base wind pressure. |

With `AOnly` the on-deck longitudinal load cases (Condition B) are not evaluated: the warning `ABS_CONDITION_B_NOT_EVALUATED` says so, and `loadCombinationCoverage` lists them as `notEvaluated` with `reasonCode` `ABS_CONDITION_B_NOT_REQUESTED`. Stacks in the hold are calculated in either mode (see [Hold stacks](#hold-stacks)). Send `A+B` for a complete calculation.

`classOptions.permissibleForces` is not used: ABS always checks against the container limits of its rules (above). A declared value is reported with `ABS_INPUT_NOT_USED`; send `"permissibleForces": { "container": {} }`.

## How ABS reads the common fields

**Vessel and loading.**

- `vessel.vesselId` must be a non-empty string; missing, null or empty, the request is rejected (`ABS_REQUIRED_INPUT_MISSING`).
- `vessel.hasBilgeKeels` is required. Omitted, the request is rejected (`ABS_REQUIRED_INPUT_MISSING`); it is never assumed.
- `loading.cb`, the block coefficient of the loading condition, is required: the pitch period is `T_P = 3.5 √(C_b d)` with `C_b` and `d` of the loading condition (6/3.5.2(b)). Omitted, the request is rejected (`ABS_REQUIRED_INPUT_MISSING`); outside 0 to 1 it is refused (`ABS_INPUT_INVALID`). `vessel.cb`, the approved-plan value, is not used.
- The roll centre is taken from `vessel.rollCenter`, else `loading.vcg`, else `vessel.vcg`. When none of them is given (omitted or null), it is estimated as D/4 + d/2 (6/3.5.2) and the warning `ABS_ROLL_CENTRE_ESTIMATED` says so. `detail.shipMotion.rollCenterSource` names the value used.
- The pitch centre is taken from `vessel.pitchCenter`, else `vessel.lcf`; without either it is estimated at 0.45 L.

**Containers.**

- A container's bay: a 40 ft or longer container (`longarFlag` `3`) stands in `stack.bayNo`. A 20 ft container (`longarFlag` `1` or `2`) stands in the bay of its position's `bayStacks` entry, matched by `longarFlag`; a 20 ft container whose position has no `bayStacks` entry leaves the stack out (`ABS_CELL_BAY_NOT_DEFINED`, on deck and in the hold). No bay is read from `cellPos`, which is only an identifier.
- Each container stands at its bay's `lcg.onDeck` (in the hold, `lcg.inHold`). A bay that is not in `bays`, or has no such `lcg`, leaves the stack out with the same codes: no other bay's position is taken.
- A container whose `doorSide` is `unknown` or omitted is calculated with its door aft; the warning `DOOR_SIDE_ASSUMED_AFT` gives the number of such containers.
- `weight: 0` is refused on deck (error `ABS_INPUT_INVALID` at the cell's `weight`); in the hold it is accepted and counts as no mass.
- `cgRatio` omitted: 0.45. It sets the height of the container's centre of gravity: its accelerations are taken there and, on deck, its inertia load acts there.
- `rackingStiffness.transverse` and `.longitudinal` replace the rules racking springs of the end frames and side walls. Omitted or null, ABS uses its default springs, with a separate spring for the door end. ABS does not take an explicit zero stiffness: a value of 0 or less is refused (see [Refused values](#refused-values)). The per-face values `fore`, `aft`, `port` and `starboard` are not used (`ABS_INPUT_NOT_USED`).
- `propertyProfileId` must name a set in `equipment.containerPropertyProfiles`; otherwise the request is refused (`INVALID_REQUEST` at that `propertyProfileId`). ABS uses no value of a profile: its `rackingStiffness` is reported with `ABS_INPUT_NOT_USED`, its `permissibleForces` with `CONTAINER_PROFILE_LIMIT_NOT_USED_BY_TARGET` (ABS checks against its rules limits).

**Rods.** Every rod needs its vector `dx`, `dy`, `dz`; a rod without it leaves the stack out (`ABS_ROD_VECTOR_REQUIRED`). ABS takes one rod per corner; a second rod on the same corner leaves the stack out (`ABS_ROD_CORNER_DUPLICATE`). A rod's axial stiffness is EA / L. EA is the rod type's `axialRigidity`, else `elasticModulus` × `sectionArea`, else `elasticModulus` × πd²/4 with d the `diameter`. L is the rod length: the length of its vector. A `totalLength` more than 1 mm from it is not used, and `ABS_INPUT_NOT_USED` at it says so; the stack is calculated. ABS does not take `angle` + `totalLength` + `style` in place of the vector (see [Lashings](../request/stacks.md#lashings)). A rod's `pretension` is not used (`ABS_INPUT_NOT_USED`).

**Equipment.** The safe working loads of rods and twistlocks are used as declared. `swlProvenance` is not read (`ABS_INPUT_NOT_USED`), and the checks carry no `approvalEligible`.

**On-deck cell guides.** ABS does not model on-deck cell guides: the calculation has no guide in it. A stack with `cellGuides` is left out, never calculated as a free-standing stack: `CELL_GUIDE_NOT_MODELLED` for `toTopZ` and `fullHeight`, `CELL_GUIDE_HEIGHT_UNKNOWN` for `unknown`.

**Not used.** `calculation.loadCaseIds` does not select: ABS calculates all its load cases. Ids from the [load case table](#load-cases) are reported once with `ABS_INPUT_NOT_USED`; any other id is refused with `INVALID_REQUEST` at that id, and so is a `loadCaseIds` that is not an array. `windScreenBelow` is not used and is reported once with `ABS_INPUT_NOT_USED`.

**Securing points.** A rod's securing point is on a lashing bridge when its `supportElevation` is more than 0.5 m above the bottom of the stack's lowest container: `bottomZ` plus the `height` of the twistlocks placed under that container (the largest, when they differ). Without `supportElevation`, or at a lower level, it is on the deck.

- The bridge stands above the stack's containers whose tops are at or below that level, at a height of `supportElevation` minus the bottom of the lowest container. A bridge below the top of the stack's first container cannot be represented, and the stack is left out (`ABS_STACK_NOT_CALCULATED`).
- `stiffness` is the bridge's stiffness in Condition B. Rods on one bridge must declare the same value; otherwise the stack is left out (`ABS_STACK_NOT_CALCULATED`). Omitted or 0, the bridge acts in Condition B as the deck does. Condition A takes the bridge as rigid. A bridge point whose `stiffness` is omitted or at most 1 kN/mm gets the warning `ABS_INPUT_INVALID`, asking to confirm the bridge stiffness.
- The deck is rigid: on a point on the deck, a declared `stiffness` above 0 is not used and is reported with `SECURING_POINT_VALUE_NOT_USED_BY_TARGET`.
- `bridgeTier` is a label. A point that declares `bridgeTier` without `supportElevation` is on the deck, and `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` says so.
- Declared `transverseDeformation`, `longitudinalDeformation` and `transverseStiffness` are not used and are reported with `SECURING_POINT_VALUE_NOT_USED_BY_TARGET`. `effectiveStiffness`, `bridgeBaseElevation`, `bridgeId`, `pointId` and `x`, `y`, `z` are not used either (`SECURING_POINT_VALUE_NOT_USED_BY_TARGET`).

**Wind.** Wind acts in two Condition A load cases only, `ABS-CA-AVMIN-PORTWIND` and `ABS-CA-AVMIN-STBDWIND`, on the `port` or `starboard` face of `windExposure`. Condition B load cases carry no wind, so the `fore` and `aft` faces are not used. The wind exposure is read as the [common rules](../request/stacks.md#wind-exposure) state: with `force: 0` ABS applies its rule wind pressure (or `classOptions.abs.windPressure`) to the exposed area. When no container is exposed the warning `ABS_WIND_EXPOSURE_NONE` says so.

### Refused values

ABS refuses the whole request when one of these values is given (error `ABS_INPUT_INVALID` at the value's path; the message names the rule broken). It checks every request, also one with stacks only in the hold or one whose on-deck stacks are all left out:

- `loading.draft` or `loading.gm` of 0 or less, or `loading.cb` outside 0 to 1;
- a rod type's `swl`, `diameter` or EA (see Rods above) of 0 or less;
- a fitting's `height`, `horizontalSwl` or `verticalSwl` of 0 or less;
- a cell's `rackingStiffness.transverse` or `.longitudinal` of 0 or less;
- a `classOptions.abs.routeId` outside `"0"` to `"12"`;
- an on-deck cell without `twistlocks`.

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

Condition A loads the end frames: its checks are on the `fore` and `aft` faces and carry `transverseDirection`. Condition B loads the side walls: its checks are on the `port` and `starboard` faces and carry `longitudinalDirection`. A stack with a 20 ft pair in any tier is calculated as two columns, fore and aft; a 40 ft container above the pair is in both. Every load case of such a stack says in `column` which column it was run on.

## Result

**Check items** in `simple`: `rackingTransverse`, `rackingLongitudinal`, `lashingTension` (one per rod, with `inputIndex`, the rod's place in its cell's `lashings`, `corner` and `equipmentId`), `twistlockShear`, `twistlockVertical`, `cornerPostCompression`, `cornerPostTension`, and for hold stacks `cornerPostCompression` on the `other` face (`position: "bottom"`) and `stackWeight` (`position: "pairColumn"`: the 20 ft column of a pair, `unit: "t"`).

**Corner post load.** On deck, `cornerPostCompression` of a container is the load its corner post takes from the containers stacked above it; the top container of a stack carries 0. In the hold it is the closed-form `C_B(i)` at the container's bottom, which includes its own mass (see [Hold stacks](#hold-stacks)).

**Load case fields.** `lcId`, `selector` (`AVMax` or `AVMin`) and `statusCode` are the calculation's own identifiers. Status code 2000 marks the nonlinear result, `resultType: "abs-nonlinear"`. Status codes 1001, 1003 and 1004 mark linear results, `resultType: "abs-linear"` (an internal rod, a top rod on the slack side, a twistlock below the top lashing in compression): in those load cases the twistlock clearances are not modelled, and the warning `ABS_LINEAR_RESULT` says so. A status code ABS does not document gives `ABS_STATUS_UNDOCUMENTED` and `resultType: "abs-status-undocumented"`; stacks in the hold have `resultType: "rulesClosedForm"`. `wind` is `portWind` or `starboardWind` in the two wind load cases and `noWind` in the others. A load case in `detail` carries the same `statusCode`, `statusDescription` and `resultType` as in `simple`.

**Review.** A load case has `requiresReview: true` when:

- its status code is undocumented (`ABS_STATUS_UNDOCUMENTED`);
- the calculation's twistlock vertical forces under a container differ from what the corner posts, the container's own vertical load and its bottom-corner rods put on them by more than the larger of 10 kN and 2 % of the larger sum (warning `ABS_VERTICAL_BALANCE`);
- a check has status `notEvaluated` or `review`. On deck a check is not evaluated when no allowable is declared for it, for example a bottom corner without a twistlock placement (a safe working load of 0 is refused). In the hold, a 20 ft column outside the tables of 6/7.11.3 is not evaluated.

`statusDescription` then states every reason, after the calculation's own status text. Its checks are reported as the calculation gives them. The checks are named in this form:

- `Not evaluated: no allowable declared for twistlockVertical (BL), lashingTension (R1).` for checks with status `notEvaluated`;
- `For review: <item> (<equipmentId>).` in the same form for checks with status `review`.

Each check item appears once, in the order of the checks, with the `equipmentId` values it concerns in brackets, sorted and separated by commas; a check without `equipmentId` gives its `allowableReference` instead. Corners and values are not given. The note starts with a space when it follows other text. In the hold, it is added only when the load case's text does not already give the reason.

**Allowables.** `simple.allowables.container` lists the four rules limits.

**Coverage.** `loadCombinationCoverage` lists what was calculated. With no on-deck stack calculated, the ten Condition A and B load cases are `notEvaluated` (`ABS_DECK_STACKS_LEFT_OUT`) or, when none was sent, `notApplicable` (`ABS_NO_DECK_STACKS`). With `AOnly`, Condition B is `notEvaluated` (`ABS_CONDITION_B_NOT_REQUESTED`). `ABS-CB-HOLD-CPC` and `ABS-HOLD-20FT-PAIR` appear when a hold stack, or a 20 ft pair, was calculated.

**No stack calculated.** When every stack is left out the response is `failed`, with no `simple`, `detail` or coverage, and the program exits 1 (`operationOutcome.exitCode`). A calculation that fails as a whole after it started answers the same way with `ABS_CALCULATION_ERROR`; when the calculation cannot be loaded or licensed, the answer is an [operation error](../response/operation-error.md) with exit 2.

**Paths.** Error and warning paths point into the request, with its own stack and slot indexes. A warning about the result as a whole (`ABS_LINEAR_RESULT`, `ABS_VERTICAL_BALANCE`, `ABS_STATUS_UNDOCUMENTED`, `ABS_HOLD_CELL_GUIDE_CLOSED_FORM`) has path `null`.

**Provenance.** `provenance.licenseMode` says how the calculation was licensed: `official-per-call` (every call licensed), `official-once-per-process` or `official`.

**Detail.** For each load case `results` gives `transverseRacking` or `longitudinalRacking` with `rackingVector`, the same force as a vector in ship axes (`y` in Condition A, `x` in Condition B); `twistlockShear` and `twistlockVertical` by corner; `cornerPost` by corner; the rod forces in `lashingElements`, one entry per rod with `inputIndex`, `equipmentId`, `corner`, `position`, `tension` (kN) and its `vector`; the displacements (`displacement`, in `displacementUnit`); and `twistlockRelativeDisplacementMm`, the movement of each bottom corner against the corner below it, mm. `appliedLoad` gives the inertia and wind forces, and `acceleration` the load case's horizontal and vertical accelerations (`horizontalG`, `verticalG`). `wind` names the load case's wind as in `simple`. In Condition A load cases, `windLoad` gives the wind: `applied`, `source`, `exposurePercent`, `areaM2`, `effectivePressureKnM2` and `forcePerEndKn`. `twistlockVertical` in `results` is compression positive and lifting negative, as in `simple` (see [detail](../response/detail.md#results)). `shipMotion` gives the roll and pitch angles and periods, and where the roll and pitch centres were taken from (`rollCenterSource`, `pitchCenterSource`). `stack.acceleration.tiers` gives, per tier, `conditionA` (`transverseG`, `verticalMaxG`, `verticalMinG`) and `conditionB` (`longitudinalG`, `verticalMaxG`, `verticalMinG`), as multiples of g; `factorG` and `longitudinalFactorG` repeat the Condition A transverse and Condition B longitudinal values.

**Units of the accelerations.** ABS gives every acceleration in `detail` as a multiple of g, not in m/s²: `factorG`, `longitudinalFactorG`, the `conditionA` and `conditionB` values of each tier, and the `acceleration` of each load case. This holds although `stack.acceleration.units` says `"m/s2"`; ABS gives no `ax`, `ay` or `az`. `shipMotion.gravity` is in m/s² (9.80665), also in a response with stacks only in the hold.

## Hold stacks

ABS treats an in-hold stack as standing in cell guides, not lashed. It is calculated in closed form by the ABS Requirements, and the warning `ABS_HOLD_CELL_GUIDE_CLOSED_FORM` says so.

- **Condition B governs** (6/3.7): the lateral loads go to the guides (6/7.9), so corner post compression is the check; Condition A is not evaluated.
- **Corner post compression** (6/5.9, 6/7.11), at the bottom and top of every container: `C_B(i) = Σ(j ≥ i) m_j · a_v,j · g / 4` and `C_T(i) = Σ(j > i) m_j · a_v,j · g / 4` in kN, with `m` in t, `a_v` the Condition B largest vertical acceleration at the container's centre of gravity as a multiple of g, and g = 9.80665 m/s² (`detail.holdStacks[].gravity`). The limit is 848 kN.
- **20 ft pair in 40 ft guides** (6/7.11): each 20 ft column, with any 40 ft containers above it at their full mass, is a column for the compression. The average mass of the column's 20 ft containers above its lowest tier is checked against 6/7.11.3 Table 2 (no 40 ft above) or Table 3 (a 40 ft above), read for the column's 20 ft tiers and the Condition A transverse acceleration at the roll centre. A column above 0.65 g or over 12 tiers is `notEvaluated`, and its load case has `requiresReview: true` with the reason in `statusDescription`.
- **Not evaluated:** the support structure under the first tier, and each 20 ft container's own rating.
- **Left out:** the stack is not calculated and an error names it; the other stacks are calculated and `status` is `partial` (`failed` when no stack is left). This happens for a lashed hold cell (`ABS_HOLD_CELL_GUIDE_LASHING_NOT_SUPPORTED`); a container that is neither 20 ft (6058 mm) nor 40 ft (12192 mm), within 110 mm (`ABS_HOLD_CONTAINER_LENGTH_UNSUPPORTED`); a 20 ft container above a 40 ft container (`ABS_HOLD_20FT_OVER_40FT_UNSUPPORTED`); a container whose bay is not known (see [Containers](#how-abs-reads-the-common-fields); `ABS_HOLD_INPUT_MISSING`); and a `bayStacks[].bottomZ` that differs from `stack.bottomZ` (`POSITION_SUPPORT_NOT_MODELLED`).
- **Required:** each hold cell's `weight`, `height`, `length` and `longarFlag`. Omitted, the request is rejected (`ABS_REQUIRED_INPUT_MISSING`).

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

All four modes: `simple`, `detail`, `both`, `compact`. Without `outputOptions.mode` the response is `simple`. Any other mode is refused with `INVALID_REQUEST`.

## Warnings and errors

The codes ABS gives. Other codes may occur; treat a code you do not know by the list it is in.

**The request is refused** (no result). A refused request is answered with an [operation error](../response/operation-error.md): phase `parse` when the body is not a JSON request, otherwise phase `validation`.

| Code | Meaning |
|---|---|
| `INVALID_REQUEST` | The body is not a JSON request (phase `parse`); a value has a JSON type or form the standard does not allow; `outputOptions.mode` is not one of the four modes; an id in `calculation.loadCaseIds` is not an ABS load case; or a `propertyProfileId` names no profile. |
| `INVALID_SCHEMA_VERSION` | `schemaVersion` is missing or not a version number. |
| `UNSUPPORTED_SCHEMA_MAJOR_VERSION` | `schemaVersion` is not major version 1. |
| `ABS_TARGET_UNSUPPORTED` | `target` is not `ABS`. |
| `ABS_ACCELERATION_METHOD_UNSUPPORTED` | `calculation.acceleration` is not provider `ABS`, method `abs-requirements-2026-03`. |
| `ABS_RULE_EDITION_UNSUPPORTED` | `calculation.acceleration.ruleEdition` is not `ABS-2026-03`. |
| `ABS_SOLVER_UNSUPPORTED`, `ABS_SOLVER_BUILD_UNAVAILABLE` | `calculation.solver` names a calculation, or a build of it, that this program does not run. |
| `REQUIRED` | `classOptions.ruleEdition` is blank. |
| `UNSUPPORTED_RULE_EDITION` | `classOptions.ruleEdition` is not `ABS-2026-03`. |
| `ABS_REQUIRED_INPUT_MISSING` | A value ABS needs is missing, for example `vessel`, `vessel.vesselId` (also null or empty), `vessel.hasBilgeKeels`, `loading.cb`, a stack's `tcg` or `bottomZ`, the `lcg.onDeck` or `lcg.inHold` of a bay a stack stands in, a cell's `longarFlag`, or a hold cell's `weight`, `height` or `length`. |
| `ABS_INPUT_INVALID` | A value ABS cannot take (see [Refused values](#refused-values)). The message begins with the rule broken, for example `MUST_BE_POSITIVE`. |
| `ABS_NO_STACKS` | `stacksOnDeck` and `stacksInHold` are both empty. |
| `ABS_CALCULATION_ERROR` | The calculation failed as a whole: a `failed` response (exit 1), or an operation error when it cannot be loaded or licensed (exit 2). |

**A stack is left out** (the other stacks are calculated and the response is `partial`, or `failed` when no stack is left):

| Code | Meaning |
|---|---|
| `ABS_ROD_VECTOR_REQUIRED` | A rod has no vector. |
| `ABS_ROD_CORNER_DUPLICATE` | Two rods on one corner. |
| `ABS_CELL_BAY_NOT_DEFINED` | A 20 ft container's position has no `bayStacks` entry (on deck or in the hold); or, on deck, a container's bay is not in `bays` or has no `lcg.onDeck`. |
| `CELL_GUIDE_NOT_MODELLED`, `CELL_GUIDE_HEIGHT_UNKNOWN` | An on-deck stack declares `cellGuides`. |
| `POSITION_SUPPORT_NOT_MODELLED` | A `bayStacks[].bottomZ` of the stack, on deck or in the hold, differs from `stack.bottomZ` by more than 0.5 mm: ABS calculates a stack on one support plane. The message names the `bayStacks` entry. |
| `ABS_STACK_NOT_CALCULATED` | The calculation refused the stack, for example a column that stands on nothing, or a lashing bridge it cannot place (see [Securing points](#how-abs-reads-the-common-fields)). |
| `ABS_HOLD_CELL_GUIDE_LASHING_NOT_SUPPORTED` | A hold cell is lashed. |
| `ABS_HOLD_CONTAINER_LENGTH_UNSUPPORTED` | A hold container is neither 20 ft nor 40 ft (within 110 mm). |
| `ABS_HOLD_20FT_OVER_40FT_UNSUPPORTED` | In the hold, a 20 ft container stands on a 40 ft one. |
| `ABS_HOLD_INPUT_MISSING` | A hold stack has no `tcg` or `bottomZ`, or no containers; or a container's bay is not in `bays` or has no `lcg.inHold`. |

**Warnings:**

| Code | Meaning |
|---|---|
| `ABS_INPUT_NOT_USED` | A declared value is not used by ABS: `permissibleForces`, rod `pretension`, a `totalLength` off its vector, the ids in `calculation.loadCaseIds`, `swlProvenance`, `windScreenBelow`, per-face `rackingStiffness`, and a container profile's `rackingStiffness`. |
| `ABS_INPUT_INVALID` | As a warning: a value outside its usual range, for example `loading.cb` outside 0.45 to 0.95, `classOptions.abs.routeId` omitted (route `"0"` used), or a lashing bridge whose `stiffness` is omitted or at most 1 kN/mm. The message begins with the reason. |
| `ABS_ROLL_CENTRE_ESTIMATED` | The roll centre was estimated as D/4 + d/2: none of `vessel.rollCenter`, `loading.vcg` and `vessel.vcg` is given, or all are null. |
| `ABS_CONDITION_B_NOT_EVALUATED` | `analysisMode` is `AOnly`. |
| `ABS_LINEAR_RESULT` | Some Condition A load cases are linear results (status 1001, 1003, 1004). |
| `ABS_VERTICAL_BALANCE` | Some load cases do not balance vertically (see [Review](#result)); they require review. |
| `ABS_STATUS_UNDOCUMENTED` | A load case returned an undocumented status code; it requires review. |
| `ABS_WIND_EXPOSURE_NONE` | No container is exposed to wind. |
| `ABS_HOLD_CELL_GUIDE_CLOSED_FORM` | Hold stacks were calculated in closed form. |
| `DOOR_SIDE_ASSUMED_AFT` | Containers without a known door end were calculated with the door aft. |
| `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` | A declared securing-point value is not used: `stiffness` above 0 on a deck point; `transverseDeformation`, `longitudinalDeformation`, `transverseStiffness`, `pointId`, `x`, `y`, `z`, `effectiveStiffness`, `bridgeId` or `bridgeBaseElevation`; `bridgeTier` without `supportElevation`. The message counts the rods concerned. |
| `CONTAINER_PROFILE_LIMIT_NOT_USED_BY_TARGET` | A container profile declares `permissibleForces`; ABS checks against its rules limits. |

**Coverage reason codes:**

| `reasonCode` | `status` | Meaning |
|---|---|---|
| `ABS_CONDITION_B_NOT_REQUESTED` | `notEvaluated` | A Condition B load case, with `analysisMode: "AOnly"`. |
| `ABS_DECK_STACKS_LEFT_OUT` | `notEvaluated` | Every on-deck stack was left out; the errors name them. |
| `ABS_NO_DECK_STACKS` | `notApplicable` | The request has no on-deck stack. |

## Sample

[samples/abs](../../samples/abs): bay 42 with two on-deck stacks (rows 16 and 14, external lashings from the bottom corners of the second tier) and one hold stack (row 02), `analysisMode: "A+B"`. The main pair, `request.json` and `response.json`, uses output mode `both`; `request-compact.json` and `response-compact.json` are the same request in output mode `compact`. What to look at:

- `loadCombinationCoverage`: the ten Condition A and B load cases and `ABS-CB-HOLD-CPC`, all evaluated.
- Condition A checks on `fore`/`aft`, Condition B checks on `port`/`starboard`.
- The hold stack: one `cornerPostCompression` check per container on the `other` face.
- In `detail`: `shipMotion`, the per-load-case forces of each container, and the hold stack record `detail.holdStacks`.
- `loading.cb` 0.66 and `loading.draft` 13.0 give the pitch period `detail.shipMotion.pitchPeriodSec`: 3.5 × √(0.66 × 13) = 10.2521 s.
- Warnings `ABS_LINEAR_RESULT` and `ABS_HOLD_CELL_GUIDE_CLOSED_FORM`.

`request-hatch.json` and `response-hatch.json` are a request as a loading program builds it for one hatch, on deck only, in output mode `compact`: lashing bridge rods at two levels, a twistlock id for every container, wind exposure with fore and aft halves, and `bayStacks`. Its response shows the warnings such a request gets: `securingPoint.effectiveStiffness` not used, linear results, and load cases with status 1002 for review.
