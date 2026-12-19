# ABS sample

Complete ABS requests with their responses: bay 42 in two output modes, and one hatch as a loading program builds it.

| File | Content |
|---|---|
| [request.json](request.json) | Bay 42: two on-deck stacks of 40 ft high-cube containers (ISO 45G1; row 16 three tiers, row 14 two tiers; four external lashings from the bottom corners of the second tier) and one hold stack (row 02, three tiers of 40 ft containers, ISO 42G1). Rule edition `ABS-2026-03`, unrestricted route, Conditions A and B (`analysisMode: "A+B"`), output mode `both`. |
| [response.json](response.json) | The response to it: `simple` and `detail`. `status: "success"`, 11 load cases evaluated, warnings `ABS_LINEAR_RESULT` and `ABS_HOLD_CELL_GUIDE_CLOSED_FORM`. |
| [request-compact.json](request-compact.json) | The same request with output mode `compact`. |
| [response-compact.json](response-compact.json) | The response to it: `simple` in compact form. Its values are those of `response.json`. |
| [request-hatch.json](request-hatch.json) | A request as a loading program builds it for one hatch of the invented vessel Neutrix PIONEER (`vesselId` `"00000000"`): bays 37, 38 and 39 declared, four on-deck stacks of 40 ft containers in bay 38 (rows 20 and 18 at the side, 02 and 01 in the middle, tiers 72 to 86). Rods from the lashing bridges to the top of tier 78 and the bottom of tier 80 (external), and at the side rows from a higher platform to the top of tier 80 and the bottom of tier 82 (internal); a twistlock id for every container (`BASE` on the lowest tier, `TWIST` above); wind exposure per side with its fore and aft halves; `bayStacks` with each bay position's stack weight. No hold stack. Output mode `compact`, unrestricted route, `analysisMode: "A+B"`. |
| [response-hatch.json](response-hatch.json) | The response to it in compact form: `status: "success"`, 6200 checks. Warnings `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` (the request gives `securingPoint.effectiveStiffness`, which ABS does not read), `ABS_LINEAR_RESULT`, and `ABS_STATUS_UNDOCUMENTED` for the load cases answered with status 1002, which carry `requiresReview`. |

The files are examples of the format. The vessel, loading and stacks are invented, and the numbers in the responses are illustrative: they show where each value goes and what it looks like, not a reference result. Do not use them to test a calculation.

All six files validate against [lashing-request-1.1.schema.json](../../schema/lashing-request-1.1.schema.json) and [lashing-response-1.1.schema.json](../../schema/lashing-response-1.1.schema.json).

What the page [ABS](../../docs/classes/abs.md#sample) says to look at: Condition A checks on the `fore` and `aft` faces, Condition B checks on `port` and `starboard`, the hold stack's `cornerPostCompression` checks on each container's `other` face, and in `detail` the per-load-case forces and the hold stack record `detail.holdStacks`.
