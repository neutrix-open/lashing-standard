# Changelog

This format follows [semantic versioning](https://semver.org/).

## 1.1.0, clarifications — 2026-12-13

The format version stays 1.1.0: requests and responses keep the label `"1.1.0"`. These are clarifications and corrections of 1.1.0 and its ABS page. One schema change narrows what was accepted: in an operation error, an issue's `path` is a string, left out when no single request value is concerned (it was string or null).

- ABS page: the page now states what the ABS calculation reads and answers. Roll centre order (`vessel.rollCenter` first), lashing bridges by `supportElevation` with `stiffness` in Condition B, values ABS refuses, rod stiffness EA / L, wind in Condition A only, the defaults (`cgRatio` 0.45, output mode `simple`), the result and detail fields, and every code ABS gives.
- ABS samples: a second pair, `request-hatch.json` / `response-hatch.json`, a request as a loading program builds it for one hatch (four on-deck stacks, lashing bridge rods at two levels, a twistlock id for every container), in output mode `compact`, with its response.
- `loading.cb`, the block coefficient of the loading condition, is a new optional field. ABS requires it for the pitch period (6/3.5.2(b)) and no longer reads `vessel.cb`, which keeps its approved-plan meaning. The ABS sample requests carry it.
- `longarFlag` is `1`, `2` or `3`; `0` is no longer a whole-slot value. The schema restricts it.
- Rods: the vector is the rod; `angle` + `totalLength` + `style` is read only by DNVGL, when there is no vector. ABS calculates a rod at its vector's length and reports a `totalLength` more than 1 mm off as not used.
- ABS: a container's bay must be in `bays` with its `lcg` (`ABS_CELL_BAY_NOT_DEFINED`); a stack with on-deck `cellGuides` is not calculated (`CELL_GUIDE_NOT_MODELLED`, `CELL_GUIDE_HEIGHT_UNKNOWN`); `inputIndex` counts per cell; a response with no stack calculated is `failed` without a result; paths point into the request; coverage lists what was calculated; values ABS does not use are named; `provenance.licenseMode` is shown.
- ABS detail: a load case's `wind` is the wind name, as in `simple`; the wind load is `windLoad`. The ABS sample is updated.
- Detail `results.twistlockVertical` is compression positive and lifting negative, the same sign as the `simple` check `twistlockVertical`. ABS gives it so, and the detail example and the ABS sample response show it.
- Response: `requiresReview` is also `true` when the calculation's own result for the load case needs review, and `statusDescription` then states every reason, naming the checks that were not evaluated or are for review.
- Response, compact form: a load case with `requiresReview: true` keeps its `statusDescription`. The response schema allows it there and nowhere else in the compact form.
- `bayStacks` gives the bay of each 20 ft position (`longarFlag` 1 and 2); `cellPos` is an identifier only, and no bay is read from it. ABS: a 40 ft or longer container stands in `stack.bayNo`; a 20 ft container whose position has no `bayStacks` entry leaves its stack out (`ABS_CELL_BAY_NOT_DEFINED`, on deck and in the hold).
- ABS page, further: how an implementation that runs ABS's own calculation program is named in `calculation.solver`; `vessel.vesselId` is required; `calculation.loadCaseIds` does not select, and an id that is not an ABS load case is refused; `POSITION_SUPPORT_NOT_MODELLED` for any `bayStacks[].bottomZ` that differs from `stack.bottomZ`; deck securing-point `stiffness` and the securing-point fields ABS does not read are reported with `SECURING_POINT_VALUE_NOT_USED_BY_TARGET`; a container profile's values are reported as not used, and a `propertyProfileId` that names no profile is refused; every request is checked, also one with stacks only in the hold; a body that is not JSON is refused in phase `parse`; the text of the review reasons; `detail` load cases carry the `statusCode`, `statusDescription` and `resultType` of `simple`; ABS's accelerations in `detail` are multiples of g although `units` says `"m/s2"`; `ABS_ROLL_CENTRE_ESTIMATED` also when the roll centre values are null; the coverage reason codes; `rackingVector`, `twistlockRelativeDisplacementMm` and `stackWeight` at `position: "pairColumn"`.
- ABS page, corrections: the hold corner post formula includes g; `acceptanceRuleEdition` is carried by checks against rules limits only; with `AOnly`, hold stacks are still calculated; every stack with a 20 ft pair is calculated as two columns; a hold stack that cannot be calculated is left out (`partial`), not refused.
- `simple` and `detail`: wording of the compact example and of the hold stack record. `loadCombinationCoverage`: a class may list a load case that applies only to some stacks only when such a stack was calculated.

## 1.1.0 — 2026-12-11

First public release.
