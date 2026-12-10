# DNVGL sample

Two complete DNVGL requests and responses for them, and one request that is refused.

| File | Content |
|---|---|
| [request.json](request.json) | Bay 42 with its full row layout and two on-deck stacks of 40 ft high-cube containers (ISO 45G1; row 16 three tiers, row 14 two tiers; four external lashings from the bottom corners of the second tier), no hold stack. Rule edition `DNVGL-RULES-2013`, route `unrestricted`, automatic wind, output mode `both`. |
| [response.json](response.json) | The response with `simple` and `detail`: `status: "success"`, LC1 with wind from port and from starboard evaluated, LC2 unavailable; warnings `DNVGL_LASHING_FORCE_NOT_ATTRIBUTED` and `DNVGL_LC2_NOT_AVAILABLE`. |
| [request-simple.json](request-simple.json) | The same bay and on-deck stacks plus one hold stack (row 02, three tiers of 40 ft containers, ISO 42G1), output mode `simple`. |
| [response-simple.json](response-simple.json) | The response: as above, plus the hold corner post load (`LC2-DNVGL-HOLD-CPL1`) evaluated. |
| [request-refused.json](request-refused.json) | `request.json` without the row layout `bays[0].deckRows`, which DNVGL requires. |
| [response-refused.json](response-refused.json) | The answer to it: an [operation error](../../docs/response/operation-error.md), error `BAY_ROW_LAYOUT_REQUIRED` at `$.bays[0].deckRows`, exit code 3. It validates against [lashing-operation-error-1.1.schema.json](../../schema/lashing-operation-error-1.1.schema.json). |

The files are examples of the format. The vessel, loading and stacks are invented, and the numbers in the responses are illustrative: they show where each value goes and what it looks like, not a reference result. Do not use them to test a calculation.

The four files of the two pairs validate against [lashing-request-1.1.schema.json](../../schema/lashing-request-1.1.schema.json) and [lashing-response-1.1.schema.json](../../schema/lashing-response-1.1.schema.json).

What the page [DNVGL](../../docs/classes/dnvgl.md#sample) says to look at: `loadCombinationCoverage`, `cornerPostCompression` (0 on the top container), the `lashingTensionEndEnvelope` checks, the tier accelerations and per-container forces in `detail`, the hold stack's single check on its lowermost container, and `provenance.dnvglRoute`.
