# DNVGL

How a request with `target: "DNVGL"` is read and answered: the DNV GL container securing rules, 2013 edition, with the acceptance criteria of DNV-CG-0060 (August 2021). This page covers what is specific to DNVGL; the common format is in the [request](../request/README.md) and [response](../response/README.md) references.

The DNVGL calculation described here evaluates the transverse load combination (LC1) for on-deck stacks, with and without wind, and the corner post load of hold stacks in cell guides in closed form. It does not evaluate the longitudinal load combination (LC2) of on-deck stacks; the response says so in [`loadCombinationCoverage`](#load-cases).

## Rule editions and acceleration

| `classOptions.ruleEdition` | Rules | `calculation.acceleration` |
|---|---|---|
| `DNVGL-RULES-2013` | DNV GL container securing rules, 2013 | provider `DNVGL`, method `dnvgl-rules-2013`, `ruleEdition` `DNVGL-RULES-2013` |

- Any other edition or acceleration model is rejected.
- The checks carry `acceptanceRuleEdition: "DNV-CG-0060-2021-08"`; the container limits are those of DNV-CG-0060 Sec.3 [2] Table 1 (below).
- The sample uses `calculation.solver` `{"provider": "Neutrix", "method": "dnvgl", "modelVersion": "2026.12"}`. The calculation answers only a `solver` that names it exactly; see [calculation](../request/calculation.md).

## Class options

`classOptions.dnvgl`:

| Field | Type | Unit | Default | Meaning |
|---|---|---|---|---|
| `routeId` | string or null | | `unrestricted` | Service route (below). |
| `individualRouteFactor` | number > 0 or null | | | Route factor for `routeId: "individual"`; required with it and not allowed otherwise. |
| `withWind` | boolean | | | Whether transverse wind is evaluated. |
| `windInputMode` | string or null | | see below | `off`: no wind. `dnvglAutomatic`: wind from the rules and the bay row layout. `explicitPerContainer`: wind from `cell.windExposure`. |
| `verticalClearance` | number ≥ 0 or null | mm | from the twistlocks | Vertical clearance of the intermediate fittings. Every intermediate twistlock and midlock placed must have this `gapVertical`; base locks are independent. |
| `twistlockHeight` | number ≥ 0 or null | mm | from the twistlocks | Height of the fittings. |
| `longitudinalAccelerationReference` | object or null | | | Reference heights for the longitudinal acceleration: `lowestTierInHoldZCg` and `lowestTierOnDeckZCg`, m above the baseline, both required. |

**Routes.** The route reduces the transverse acceleration by the factor of DNV-RU-SHIP Pt.6 Ch.4 Sec.10 Table 4. The response repeats the route applied in `provenance.dnvglRoute`.

| `routeId` | Route | Factor |
|---|---|---:|
| `unrestricted` | Unrestricted service | 1.00 |
| `asia-europe` | Asia - Europe | 0.88 |
| `pacific-atlantic` | Pacific - Atlantic | 0.94 |
| `pacific` | Pacific | 0.94 |
| `north-sea-mediterranean-short-sea` | North Sea - Mediterranean Short Sea | 0.93 |
| `north-atlantic` | North Atlantic | 0.97 |
| `intra-asia` | Intra-Asia | 0.86 |
| `north-sea-baltic` | North Sea - Baltic | 0.83 |
| `europe-south-america-east-coast` | Europe - South America East Coast | 0.91 |
| `europe-west-africa` | Europe - West Africa | 0.91 |
| `asia-europe-cape-of-good-hope` | Asia - Europe via Cape of Good Hope | 0.90 |
| `individual` | Individual route, factor in `individualRouteFactor` | as given |

**Wind.** `withWind` and `windInputMode` must agree: `withWind: true` with `off`, or `false` with another mode, is rejected. With `withWind: true` and no mode, `dnvglAutomatic` is applied and the warning `DNVGL_WIND_MODE_DEFAULTED` says so. Every request needs the row layout `bays[].deckRows` of its bay, whatever the wind mode (`BAY_ROW_LAYOUT_REQUIRED`; with wind off the request is refused as invalid). With wind, the calculation shields a row only by the row beside it, and applies the windward-row terms by row position. Wind is transverse only; declared fore or aft exposure gives the warning `DNVGL_LONGITUDINAL_WIND_NOT_EVALUATED`.

**Permissible forces.** DNVGL always checks against the limits of DNV-CG-0060 Table 1:

| Limit | Value |
|---|---:|
| `rackingTransverse` (RFt) | 150 kN |
| `cornerPostCompression` (CPL) | 848 kN; 942 kN where `acceptanceContext.dnv.cornerPostCompressionBasis` is `bothEndsCellGuidedAndLowermostCertified942` |
| `cornerPostTension` (lower-corner LF) | 250 kN |

A different value declared in `classOptions.permissibleForces.container` is not applied; the warning `DNVGL_PERMISSIBLE_FORCE_NOT_APPLIED` says so.

## How DNVGL reads the common fields

**Vessel and loading.**

- Required: `vessel.lpp`, `breadth`, `speed` (> 0), `cb` (between 0 and 1), `loading.draft` and `loading.gm`.
- `vessel.ruleLength` defaults to `lpp`; `vessel.distanceAetoAp` to 0.
- Bilge keels: `vessel.hasBilgeKeels: true` needs `vessel.dnvgl.bilgeKeelArea` (m2, both keels together). `hasBilgeKeels: false` with a non-zero area is rejected. An area of 0 does not declare that no bilge keels are fitted; send `hasBilgeKeels: false` for that.

**Units.** Every `units` value must be exactly as the [units page](../request/units.md) states.

**Stacks on deck.**

- One container per tier, or a fore and aft 20 ft pair (`longarFlag` 1 and 2) under 40 ft containers. Other mixed stowage is refused (`DNVGL_MIXED_STOWAGE_UNSUPPORTED`).
- Container lengths 20, 40, 45, 48 and 53 ft (6058, 12192, 13716, 14630.4, 16154.4 mm).
- `doorSide` must be `fore` or `aft`: it selects which end frame is the door frame.
- `weight: 0` is refused (error at the cell's `weight`).
- `cgRatio` must be the same on every cell of a stack, or omitted everywhere (`DNVGL_CG_RATIO_NOT_UNIFORM`).
- A bay is calculated as one run with one position, twistlock height, vertical clearance and CG ratio for all its rows. Stacks that differ in these are rejected (`DNVGL_BAY_STACK_INPUT_DIFFERS`), or, with automatic wind, calculated as separate runs (`DNVGL_AUTOMATIC_WIND_HATCH_SPLIT`; rows are then shielded only within a run).
- One twistlock height per stack: where a stack places fittings of different heights, the most frequent height is used (`DNVGL_TWISTLOCK_HEIGHT_BY_MAJORITY`).
- Stacks of one bay on different support planes: the run starts at the lowest, and a higher row stands on empty tiers (`DNVGL_BAY_BOTTOM_MINIMUM`). Such a row is calculated only with the wind from its own side (`DNVGL_RAISED_ROW_WINDWARD_ONLY`).

**Rods.**

- A rod is given by its vector `dx`, `dy`, `dz` (all three), or by `angle`, `totalLength` and `style`. Without a vector the longitudinal offset of the securing point is taken as 0 (`DNVGL_ROD_LONGITUDINAL_OFFSET_UNDECLARED`).
- A horizontal rod (`dz: 0`) is refused. A `totalLength` that disagrees with the vector length is refused. A rod shorter than plausible in millimetres is refused (vectors are in mm, not m).
- A rod on a 20 ft pair must be on the outer end of its container.
- Only `diameter` and `elasticModulus` are used; `axialRigidity` and `sectionArea` are not (`DNVGL_ROD_STIFFNESS_OVERRIDE_NOT_APPLIED`).
- A positive `pretension` is refused.

**Securing points.**

- `transverseDeformation` is used.
- Where it is not declared, the rule default is taken from `supportElevation`, with `h = supportElevation − stack.bottomZ`: `h < 1.31 m` gives 0 mm; `1.31 ≤ h < 3.93` gives 10 mm; `3.93 ≤ h < 6.55` gives 25 mm; `h ≥ 6.55` gives 35 mm (DNV-RU-SHIP Pt.5 Ch.2 Sec.8 [8.2.2]). The warning `SECURING_POINT_RULE_DEFAULT_APPLIED` says so.
- With neither value the support is rigid (`SECURING_POINT_VALUE_UNDECLARED`).
- `stiffness` is not applied (`DNVGL_SUPPORT_STIFFNESS_NOT_MODELLED`); `transverseStiffness` and `bridgeBaseElevation` are not used (`SECURING_POINT_VALUE_NOT_USED_BY_TARGET`).

**Stacks in the hold.** See [Hold stacks](#hold-stacks).

## Load cases

| `loadCaseId` | Meaning |
|---|---|
| `LC1-DNVGL-PORTWIND` | LC1 (transverse), with wind from port. |
| `LC1-DNVGL-STBDWIND` | LC1, with wind from starboard. |
| `LC1-DNVGL-NOWIND` | LC1 without wind (wind off). |
| `LC2-DNVGL-HOLD-CPL1` | Corner post load of a hold stack in cell guides, closed form. |
| `LC2` | The longitudinal load combination of on-deck stacks: always `unavailable` with `reasonCode: "LC2_NOT_EVALUATED"`. `LC2-DNVGL-HOLD-CPL1` above is a separate check of hold stacks, not LC2 on deck. The warning `DNVGL_LC2_NOT_AVAILABLE` says so: LC2 checks such as `rackingLongitudinal` are not evaluated. |

LC1 checks are on the `fore` and `aft` faces (the end frames) and carry `transverseDirection`. Each LC1 load case carries `wind` (`portWind`, `starboardWind` or `noWind`), `selector` (`aftEnd` or `foreEnd`: the container end the result belongs to), `statusCode` and `statusDescription`, and `resultType: "dnvgl"`.

## Result

**Check items** in `simple`:

| `item` | Where | Allowable |
|---|---|---|
| `rackingTransverse` | `fore`, `aft` | 150 kN (RFt), with a `vector` |
| `cornerPostCompression` | `fore`, `aft` | 848 or 942 kN (CPL), with `axialForce`; see below |
| `cornerPostTension` | `fore`, `aft`, `position: "bottom"` | 250 kN (lower-corner LF), with `axialForce` |
| `lashingTensionEndEnvelope` | `fore`, `aft`, `position` `lower` or `upper` | the rods' `swl` |
| `cornerPostCompression` (hold) | `other`, `position: "lowermost"` | 848 or 942 kN |

Every check except `lashingTensionEndEnvelope` carries `allowableBasis`, `allowableReference` and `acceptanceRuleEdition`.

**Corner post load.** `cornerPostCompression` of an on-deck container is the compression in its corner post at one end: the load from the containers stacked above it, plus the downward pull of a lashing rod attached to its own top corner, without the container's own weight. A corner in net tension carries no compression. A top container without rods at its top corners therefore carries 0. The load at the base of the lowermost container, which includes its own weight, is not a `cornerPostCompression` value.

**Lashing force per container end.** The calculation reports rod force per container end and position (lower or upper), not per rod. It is published as `lashingTensionEndEnvelope`:

- `rodIdentity: "endEnvelope"` and `sourceChannel` (`lower1`, `lower2`, `upper1`, `upper2`) say where the force comes from;
- no `inputIndex` or `corner`: the force belongs to no single rod;
- `forceEvidenceStatus: "notComparable"`, `approvalEligible: false`, `approvalStatus: "notEvaluated"`, `approvalReasonCode: "FORCE_EVIDENCE_NOT_COMPARABLE"`;
- `vectorReasonCode: "END_ENVELOPE_SIDE_NOT_REPORTED"`;
- three DNVGL fields: `declaredRodCount` (rods declared at that end and position), `rodDeclared` (whether any is), and `rodSwlUniform` (whether they all have the same `swl`).

The envelope is compared with the rods' `swl` only where every rod at that end and position has the same `swl`; otherwise it stays without a verdict. The warning `DNVGL_LASHING_FORCE_NOT_ATTRIBUTED` says so.

**Allowables.** `simple.allowables.container` lists `rackingTransverse`, `cornerPostCompression` and `cornerPostTension`; `twistlocks` entries also carry `type`.

**Provenance.** DNVGL adds `dnvglRoute`, `windInputMode`, `windDirectionScope` (`transverseOnly`), `windIncidence`, `windLoadCombinationScope` (`LC1`) and `accelerationOutputBasis: "rulesResultantForces"`: the rules give combined design forces, not separate angular accelerations. See [provenance](../response/provenance.md).

## Hold stacks

DNVGL treats an in-hold stack as standing in cell guides at both ends, not lashed.

- One container per tier; a lashed hold cell is refused (`DNVGL_HOLD_STOWAGE_UNSUPPORTED`).
- The corner post load of the lowermost container is calculated in closed form (DNV-CG-0060 Sec.5 [2.1.2]): `CPL1 = (Σ G above the lowermost tier) × g × (1 + bv) / 4`, with `bv` from DNV-RU-SHIP Pt.5 Ch.2 Sec.8 [4.5.3].
- In `simple`, the lowermost container's `other` face carries load case `LC2-DNVGL-HOLD-CPL1` with one `cornerPostCompression` check at `position: "lowermost"`. The load case has `resultType: "rulesClosedForm"`, and the check gives the formula in `forceEvidenceReference`. The containers above carry no checks.

## Output

The calculation answers all four modes: `simple`, `detail`, `both` and `compact`.

`detail` gives, for each on-deck stack:

- `shipMotion`: the acceleration basis (`DNVGL-RULES-2013`), `gravity`, `rollAngleDeg`, `rollPeriodSec` and the rule factors `k` and `bq`;
- `position` (`xFromApM`, `bottomZ`, `tcgM`), `twistlockHeightMm` and `verticalClearanceMm`;
- `acceleration`: the transverse acceleration factor (`factorG`) at each tier's centre of gravity;
- `containers[]`: geometry (`x`, `y`, `zBottom`, `zTop`, `zCg`, size, `weight`, `cgRatio`, `doorSide`) and, per load case, the forces from which the `simple` checks are taken (`results`) and the wind load (`windLoad`).

Hold stacks are not part of `detail` in this version; their single check is in `simple` (see [Hold stacks](#hold-stacks)).

## Warnings and errors

The main DNVGL-specific codes. Other codes may occur; treat a code you do not know by the list it is in.

| Code | Kind | Meaning |
|---|---|---|
| `DNVGL_LASHING_FORCE_NOT_ATTRIBUTED` | warning | Lashing force is reported per container end, not per rod. |
| `DNVGL_LC2_NOT_AVAILABLE` | warning | LC2 of on-deck stacks is not evaluated. |
| `DNVGL_PERMISSIBLE_FORCE_NOT_APPLIED` | warning | A declared container limit is not applied. |
| `DNVGL_WIND_MODE_DEFAULTED` | warning | `windInputMode` omitted with wind; `dnvglAutomatic` applied. |
| `DNVGL_LONGITUDINAL_WIND_NOT_EVALUATED` | warning | Fore or aft wind exposure is declared but not evaluated. |
| `DNVGL_VERTICAL_CLEARANCE_FROM_TWISTLOCKS` | warning | `verticalClearance` omitted; taken from the placed twistlocks. |
| `DNVGL_TWISTLOCK_HEIGHT_BY_MAJORITY` | warning | Fittings of different heights in one stack. |
| `DNVGL_ROD_STIFFNESS_OVERRIDE_NOT_APPLIED` | warning | `axialRigidity` or `sectionArea` not applied. |
| `DNVGL_ROD_LONGITUDINAL_OFFSET_UNDECLARED` | warning | A rod without a vector; longitudinal offset 0. |
| `DNVGL_SUPPORT_STIFFNESS_NOT_MODELLED` | warning | `securingPoint.stiffness` not applied. |
| `DNVGL_BAY_BOTTOM_MINIMUM`, `DNVGL_RAISED_ROW_WINDWARD_ONLY`, `DNVGL_AUTOMATIC_WIND_HATCH_SPLIT` | warning | How a bay with differing stacks was run. |
| `SECURING_POINT_RULE_DEFAULT_APPLIED`, `SECURING_POINT_VALUE_UNDECLARED`, `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` | warning | Securing-point values. |
| `DNVGL_REQUIRED_INPUT_MISSING` | error | A required value is missing. |
| `DNVGL_INPUT_OUT_OF_RANGE`, `DNVGL_INPUT_CONFLICT` | error | A value out of range; values that disagree. |
| `DNVGL_ROUTE_ID_UNSUPPORTED` | error | `routeId` is not a supported route. |
| `BAY_ROW_LAYOUT_REQUIRED`, `BAY_ROW_NOT_IN_LAYOUT`, `BAY_ROW_LAYOUT_TCG_MISMATCH` | error | Row layout missing or inconsistent. |
| `DNVGL_MIXED_STOWAGE_UNSUPPORTED`, `DNVGL_HOLD_STOWAGE_UNSUPPORTED`, `DNVGL_CONTAINER_LENGTH_UNSUPPORTED`, `DNVGL_CG_RATIO_NOT_UNIFORM`, `DNVGL_BAY_STACK_INPUT_DIFFERS` | error | Stowage the calculation does not take. |
| `DNVGL_ROD_GEOMETRY_INCOMPLETE`, `DNVGL_ROD_HORIZONTAL_UNSUPPORTED`, `DNVGL_ROD_LENGTH_INCONSISTENT`, `DNVGL_ROD_LENGTH_IMPLAUSIBLE`, `DNVGL_ROD_PRETENSION_UNSUPPORTED`, `DNVGL_ROD_EFFECTIVE_STIFFNESS_UNSUPPORTED` | error | Rods the calculation does not take. |

## Sample

[samples/dnvgl](../../samples/dnvgl): bay 42 with two on-deck stacks (rows 16 and 14), route `unrestricted`, automatic wind. Two pairs:

- `request.json` / `response.json`: the on-deck stacks in output mode `both` (`simple` and `detail`).
- `request-simple.json` / `response-simple.json`: the same stacks plus one hold stack (row 02), output mode `simple`.

And one refused request: `request-refused.json` is `request.json` without `bays[0].deckRows`; `response-refused.json` is the [operation error](../response/operation-error.md) written for it (`BAY_ROW_LAYOUT_REQUIRED`).

What to look at:

- `loadCombinationCoverage`: `LC1-DNVGL-PORTWIND` and `LC1-DNVGL-STBDWIND` evaluated (and `LC2-DNVGL-HOLD-CPL1` in the pair with the hold stack); `LC2` unavailable.
- `cornerPostCompression` on each stack: the top containers (no rods at their top corners) carry 0, each container below the load of the containers above it.
- `lashingTensionEndEnvelope` checks with `declaredRodCount`, `rodDeclared`, `rodSwlUniform`.
- In `detail`: the acceleration factor per tier and, per container and load case, the forces behind the checks.
- The hold stack: one `cornerPostCompression` check, on the lowermost container, at `position: "lowermost"`.
- `provenance.dnvglRoute`.
- Warnings `DNVGL_LASHING_FORCE_NOT_ATTRIBUTED` and `DNVGL_LC2_NOT_AVAILABLE`.
