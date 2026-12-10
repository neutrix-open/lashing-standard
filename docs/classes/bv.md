# BV

How a request with `target: "BV"` is read and answered: Bureau Veritas NR467, Pt F Ch 12 Sec 5 (container lashing), with the ship motions of Pt B Ch 5 Sec 3. This page covers what is specific to BV; the common format is in the [request](../request/README.md) and [response](../response/README.md) references.

## Rule editions and acceleration

| `classOptions.ruleEdition` | NR467 edition | `calculation.acceleration` | RSSA route ids |
|---|---|---|---|
| `BV-NR467-2026-01` | January 2026 | provider `BV`, method `bv-nr467-2026-01`, `ruleEdition` `BV-NR467-2026-01` | `1` to `19` |
| `BV-NR467-2026-07` | July 2026 | provider `BV`, method `bv-nr467-2026-07`, `ruleEdition` `BV-NR467-2026-07` | `A-1`..`A-7`, `AI-1`..`AI-4`, `AP-1`..`AP-3`, `I-1`, `P-1`..`P-8` (23 routes; the list is complete) |

- The two editions have the same notation coefficients (Pt B Ch 5 Sec 3 Tab 1). They differ in the route ids, in which routes use the unrestricted wave parameter (`3`, `15`, `16` in January 2026; `A-3`, `P-2`, `P-3` in July 2026), and in a lower bound on the lashing roll angle that July 2026 adds (`0.5 · f_ART · θ`, [4.3.5]).
- A route id is valid only together with its edition: the same string can be valid in one and invalid in the other.
- Any other edition is rejected with `UNSUPPORTED_RULE_EDITION`; a blank one with `REQUIRED`. An acceleration model that does not match the edition is rejected with `BV_ACCELERATION_METHOD_UNSUPPORTED`.
- The sample uses `calculation.solver` `{"provider": "Neutrix", "method": "bv", "modelVersion": "2026.12"}`; see [calculation](../request/calculation.md).

## Class options

`classOptions.bv`:

| Field | Type | Unit | Default | Meaning |
|---|---|---|---|---|
| `lashingEnvironment` | string or null | | `unrestricted` | `unrestricted`, `rssa` (route-specific) or `waf` (weather-adjusted). |
| `rssaRouteId` | string or null | | | Route id of the requested edition (table above). Required with `rssa`. |
| `wafSignificantWaveHeight` | number > 0 or null | m | | Significant wave height. Required with `waf`; the rules table covers 1 to 8 m. |
| `wafWindSpeed` | number > 0 or null | m/s | | Wind speed. Required with `waf`. |
| `navigationNotation` | string or null | | `unrestricted` | Navigation notation of the vessel. The calculation always uses unrestricted navigation as its base; route-specific and weather-adjusted conditions are chosen with `lashingEnvironment`. Another value gives the warning `NAVIGATION_NOTATION_LIMITED_USE`. |
| `windPressure` | number ≥ 0 or null | kN/m2 | rules value | Wind pressure. |
| `convergenceToleranceHorizontal` | number in (0, 1] or null | | 0.10 | Fraction of the horizontal twistlock gap at which the contact iteration stops (below). |
| `convergenceToleranceVertical` | number in (0, 1] or null | | 0.05 | The same for the vertical gap. |

**Convergence tolerances.** BV finds the gap state of an end frame (the slides through the horizontal twistlock gaps and the lifts through the vertical gaps) by iteration. It stops when two iterations differ by less than the tolerances, each a fraction of the corresponding gap. At the defaults the iteration stops short of the converged state, and a small load change that adds or removes one iteration can move rod and corner forces by several kN. A caller that needs the converged state sends smaller values, for example `0.001`; more iterations may then be needed. The tolerances act on the transverse load cases (LC2 to LC4); LC1 does not iterate.

**Permissible forces** (Pt F Ch 12 Sec 5 [6.2.1]). A value declared in `classOptions.permissibleForces.container` is used. A value not declared is taken from the rules; the check then carries `allowableBasis: "rulesStrengthLimit"`, the rules figure in `allowableReference` and the edition in `acceptanceRuleEdition`. The rules values taken are listed once in the warning `BV_PERMISSIBLE_FORCES_FROM_RULE`.

| Limit | Value | Rules figure |
|---|---:|---|
| `rackingTransverse` | 150 kN | Fig 11 |
| `rackingLongitudinal` | 125 kN | Fig 11 |
| `cornerPostCompression` | 848 kN | Fig 12 |
| `cornerPostTension` | 250 kN | Fig 14 (January 2026), Fig 13 (July 2026) |

July 2026 allows 942 kN corner post compression for containers certified to ISO 1496-1 Amd 4:2006 or later. That is not assumed: a caller whose containers are so certified declares 942.

## How BV reads the common fields

**Vessel.**

- `vessel.speed` and `vessel.cb` are required (`BV_REQUIRED_INPUT_MISSING`).
- `vessel.ruleLength` is L of NR467 Pt B Ch 1 Sec 2 [2.1.1]: measured on the waterline at the scantling draught, from the fore side of the stem to the after side of the rudder post or the centre of the rudder stock, between 96 % and 97 % of the extreme waterline length. It is not `lpp`. Omitted, BV takes `lpp` and warns `BV_RULE_LENGTH_DERIVED`: the value may differ from the approved one.
- The motions also read `scantlingDraft`, `cwl` and `distanceAetoAp`. Without them BV takes `designDraft` (then `loading.draft`), 0.75 and 0 respectively, and reports the values used with `BV_VESSEL_VALUE_DEFAULTED`.

**Containers.**

- A container whose `doorSide` is `unknown` or omitted is calculated with its door aft; the warning `DOOR_SIDE_ASSUMED_AFT` gives the number of such containers.
- `weight: 0` is refused (error at the cell's `weight`).
- `cgRatio` (0.45 when omitted, as NR467 Pt B Ch 5 Sec 6 [8.1.1]) sets the height at which the stack's accelerations are taken: the centre of gravity of the stack is the weight-weighted mean of the containers' centres of gravity. The levers of the inertia and weight moments in the container frames stay at 0.45 of the container height whatever the ratio.
- BV uses ISO values for the container frames: `rackingStiffness` and container property profiles are not used (`BV_INPUT_NOT_USED`, once per field with the count).
- Tiers are read in array order. A stack whose `tierNo` labels do not sort in that order is left out (`BV_TIER_ORDER_UNSUPPORTED`).

**Rods.**

- A rod is read by its vector and its `rodId`: geometry, `elasticModulus` (`axialRigidity` takes precedence) and `swl` are that rod's.
- BV takes one rod per corner. Two rods on one corner, or a rod without `dx`, `dy`, `dz`, leave the stack out (`BV_ROD_CORNER_DUPLICATE`, `BV_ROD_VECTOR_REQUIRED`).
- Rod `pretension` is not used (`BV_INPUT_NOT_USED`).

**Twistlocks.** BV uses one device per role for the whole request, for its height and gaps: a base lock (bottom tier on deck), a midlock (the inner end of a 20 ft container in a pair) and a twistlock (the others). For each role it takes the device placed most often, and warns `BV_TWISTLOCK_MAJORITY` where a role has more than one. Checks still carry the device placed at their corner and its safe working loads.

**Securing points.** `securingPoint.effectiveStiffness` is used as BV's lashing stiffness multiplier (1.0 = 100 %). The other securing-point values are not used (`SECURING_POINT_VALUE_NOT_USED_BY_TARGET`).

**Wind.**

- With `force: 0`, BV applies its rules pressure to `percent × reductionFactor`. A positive `force` gives the face load `force × percent / 100 × reductionFactor`.
- On `port` and `starboard`, `percentFore` and `percentAft` are the exposures of the two end frames. With a positive `force` they cannot be applied, and the stack is left out (`BV_WIND_FORCE_WITH_HALVES`).
- BV applies wind at its own height: a declared `centerHeightRatio` or `windHeightRatio` is reported with `BV_INPUT_NOT_USED`.

**Stacks in the hold.** See [Hold stacks](#hold-stacks).

**A stack BV cannot calculate** (for example when the iteration does not converge) is left out with `BV_STACK_NOT_CALCULATED`, its path and the reason. No zero or substitute value stands for it; a 20 ft pair is left out with all its columns. The other stacks are calculated and the response is `partial`, or `failed` when no stack is calculated.

## Load cases

16 load cases: four rule load cases, each with the largest and the smallest vertical acceleration, each with wind from port and from starboard.

| `loadCaseId` | Condition | Faces |
|---|---|---|
| `BV-LC1-MAX-PORTWIND`, `BV-LC1-MAX-STBDWIND`, `BV-LC1-MIN-PORTWIND`, `BV-LC1-MIN-STBDWIND` | longitudinal | `port`, `starboard` |
| `BV-LC2-…`, `BV-LC3-…`, `BV-LC4-…` (the same four variants each) | transverse | `fore`, `aft` |

Each load case also carries:

- `lcId`: 1 to 4;
- `selector`: `MAX` or `MIN`;
- `ruleLoadCase`: the name of the load case in NR467, for example `BR1-P` or `OVA2-S`;
- `wind`: the wind actually applied in it, `portWind`, `starboardWind`, `foreWind`, `aftWind` or `noWind`. The wind side in the id names the combination; whether wind acts in a given load case follows the rules.

## Result

**Check items** in `simple`: `rackingTransverse`, `rackingLongitudinal`, `lashingTension` (one per rod, with `inputIndex`, `corner`, `equipmentId`), `twistlockShear`, `twistlockVertical`, `cornerPostCompression` and `cornerPostTension` (at the top corners, `position: "top"`).

- `twistlockShear` is the magnitude of the horizontal force; BV does not report its direction (`vectorReasonCode: "BV_SHEAR_MAGNITUDE_ONLY"`).
- Each stack in `simple.stacks` also carries `longarFlag`.

**Detail.** `shipMotion` gives the edition, environment, speed, draught, GM and the NR467 motion symbols. `stack.acceleration` is given per load case: each load case carries its `acceleration` (`ax`, `ay`, `az` in m/s²). Each container carries its wind force. `results` gives the rod forces (`lashingElements`, with the stiffness multiplier and its basis), the racking force, and per side or end the corner post compression and tension, lifting, shear, vertical force and displacements.

## Hold stacks

BV treats an in-hold stack as standing in cell guides, not lashed. Only corner post compression is answered, in closed form, and the warning `BV_HOLD_CELL_GUIDE_CLOSED_FORM` gives the number of hold rows so answered.

- **Corner post compression:** `C(i) = |a_z| × Σ(j > i) m_j / 4`, the containers above container `i`, `m` in t and `a_z` the load case's vertical acceleration at the stack. Each load case reports it on the faces an on-deck stack's would, at each top corner (`position: "top"`), against 848 kN, with `resultType: "rulesClosedForm"`.
- **Not answered:** racking, lifting, corner post tension and the force under each container; the loads on the cell guides; the permissible mass of a mixed stack in cell guides ([6.1.2]).
- **Refused:** a rod on a hold cell leaves the stack out (`HOLD_CELL_GUIDE_LASHING_NOT_SUPPORTED`).

## Output

All four modes: `simple`, `detail`, `both`, `compact`. Any other mode is refused with `BV_OUTPUT_MODE_UNSUPPORTED`.

## Warnings and errors

The main BV-specific codes. Other codes may occur; treat a code you do not know by the list it is in.

| Code | Kind | Meaning |
|---|---|---|
| `BV_PERMISSIBLE_FORCES_FROM_RULE` | warning | Container limits not declared were taken from the rules. |
| `BV_RULE_LENGTH_DERIVED` | warning | `vessel.ruleLength` was omitted; `lpp` was used. |
| `BV_VESSEL_VALUE_DEFAULTED` | warning | A vessel value was omitted; the stated default was used. |
| `BV_INPUT_NOT_USED` | warning | A declared value is not used by BV. |
| `BV_TWISTLOCK_MAJORITY` | warning | A role has more than one device; the most frequent was used. |
| `BV_HOLD_CELL_GUIDE_CLOSED_FORM` | warning | Hold stacks were answered in closed form. |
| `BV_WIND_EXPOSURE_NONE` | warning | No container is exposed to wind. |
| `NAVIGATION_NOTATION_LIMITED_USE` | warning | `navigationNotation` is not `unrestricted`. |
| `WAF_WAVE_HEIGHT_OUTSIDE_TABLE` | warning | `wafSignificantWaveHeight` is outside 1 to 8 m. |
| `DOOR_SIDE_ASSUMED_AFT` | warning | Containers without a known door end were calculated with the door aft. |
| `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` | warning | A declared securing-point value is not used. |
| `BV_REQUIRED_INPUT_MISSING` | error | `vessel.speed`, `vessel.cb` or another required value is missing. |
| `BV_ACCELERATION_METHOD_UNSUPPORTED` | error | `calculation.acceleration` does not match the edition. |
| `BV_OUTPUT_MODE_UNSUPPORTED` | error | The output mode is not supported. |
| `RSSA_ROUTE_REQUIRED` | error | `rssa` without `rssaRouteId`. |
| `UNSUPPORTED_RSSA_ROUTE` | error | The route id is not one of the edition's routes. |
| `WAF_WAVE_HEIGHT_REQUIRED`, `WAF_WIND_SPEED_REQUIRED` | error | `waf` without its values. |
| `BV_ROD_CORNER_DUPLICATE`, `BV_ROD_VECTOR_REQUIRED` | error, per stack | Two rods on one corner; a rod without a vector. |
| `BV_WIND_FORCE_WITH_HALVES` | error, per stack | A positive side `force` together with `percentFore`/`percentAft`. |
| `BV_TIER_ORDER_UNSUPPORTED` | error, per stack | Tier labels not in array order. |
| `BV_STACK_NOT_CALCULATED` | error, per stack | The stack could not be calculated. |
| `HOLD_CELL_GUIDE_LASHING_NOT_SUPPORTED` | error, per stack | A hold cell is lashed. |

## Sample

[samples/bv](../../samples/bv): bay 42 with two on-deck stacks (rows 16 and 14), edition `BV-NR467-2026-07`, unrestricted environment, no permissible forces declared. The main pair, `request.json` and `response.json`, uses output mode `both`; `request-compact.json` and `response-compact.json` are the same request in output mode `compact`. The sample has no hold stack. What to look at:

- `loadCombinationCoverage`: the 16 load cases, all evaluated.
- LC1 checks on `port`/`starboard`, LC2 to LC4 checks on `fore`/`aft`.
- `simple.allowables.container`: the four rules limits, and the warning `BV_PERMISSIBLE_FORCES_FROM_RULE` that lists them.
- In `detail`: `shipMotion`, each load case's `acceleration`, and the rod and corner forces in `results`.
