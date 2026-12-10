# ABS sample

A complete ABS request and a response for it, in two output modes.

| File | Content |
|---|---|
| [request.json](request.json) | Bay 42: two on-deck stacks of 40 ft high-cube containers (ISO 45G1; row 16 three tiers, row 14 two tiers; four external lashings from the bottom corners of the second tier) and one hold stack (row 02, three tiers of 40 ft containers, ISO 42G1). Rule edition `ABS-2026-03`, unrestricted route, Conditions A and B (`analysisMode: "A+B"`), output mode `both`. |
| [response.json](response.json) | The response to it: `simple` and `detail`. `status: "success"`, 11 load cases evaluated, warnings `ABS_LINEAR_RESULT` and `ABS_HOLD_CELL_GUIDE_CLOSED_FORM`. |
| [request-compact.json](request-compact.json) | The same request with output mode `compact`. |
| [response-compact.json](response-compact.json) | The response to it: `simple` in compact form. Its values are those of `response.json`. |

The files are examples of the format. The vessel, loading and stacks are invented, and the numbers in the responses are illustrative: they show where each value goes and what it looks like, not a reference result. Do not use them to test a calculation.

All four files validate against [lashing-request-1.1.schema.json](../../schema/lashing-request-1.1.schema.json) and [lashing-response-1.1.schema.json](../../schema/lashing-response-1.1.schema.json).

What the page [ABS](../../docs/classes/abs.md#sample) says to look at: Condition A checks on the `fore` and `aft` faces, Condition B checks on `port` and `starboard`, the hold stack's `cornerPostCompression` checks on each container's `other` face, and in `detail` the per-load-case forces and the hold stack record `detail.holdStacks`.
