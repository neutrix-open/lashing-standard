# BV sample

A complete BV request and a response for it, in two output modes.

| File | Content |
|---|---|
| [request.json](request.json) | Bay 42: two on-deck stacks of 40 ft high-cube containers (ISO 45G1; row 16 three tiers, row 14 two tiers; four external lashings from the bottom corners of the second tier). Rule edition `BV-NR467-2026-07`, unrestricted lashing environment, no container limits declared, output mode `both`. No hold stack. |
| [response.json](response.json) | The response to it: `simple` and `detail`. `status: "success"`, 16 load cases evaluated, warning `BV_PERMISSIBLE_FORCES_FROM_RULE`. |
| [request-compact.json](request-compact.json) | The same request with output mode `compact`. |
| [response-compact.json](response-compact.json) | The response to it: `simple` in compact form. Its values are those of `response.json`. |

The files are examples of the format. The vessel, loading and stacks are invented, and the numbers in the responses are illustrative: they show where each value goes and what it looks like, not a reference result. Do not use them to test a calculation.

All four files validate against [lashing-request-1.1.schema.json](../../schema/lashing-request-1.1.schema.json) and [lashing-response-1.1.schema.json](../../schema/lashing-response-1.1.schema.json).

What the page [BV](../../docs/classes/bv.md#sample) says to look at: LC1 checks on the `port` and `starboard` faces, LC2 to LC4 checks on `fore` and `aft`, `simple.allowables.container` with the rules limits listed in the warning, and in `detail` the per-load-case accelerations and forces.
