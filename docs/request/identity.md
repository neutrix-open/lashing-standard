# Identity: schemaVersion, requestId, sessionId, target, hatchNumber

These top-level fields identify the request, the format version and the classification society. All are common to every class.

| Field | Type | Required | Default | Scope | Meaning |
|---|---|---|---|---|---|
| `schemaVersion` | string | yes | | common | Version of this format. Always `"1.1.0"`. |
| `requestId` | string, not empty | yes | | common | Your identifier of this request. The response returns it unchanged. |
| `sessionId` | string or null | no | none | common | Your identifier of a group of requests, for example one loading condition sent hatch by hatch. The response returns it unchanged. |
| `target` | string | yes | | common field, class-specific value | Classification society whose rules are applied: `ABS`, `BV` or `DNVGL`. |
| `hatchNumber` | string or null | no | none | common | Hatch or report group label. Returned in `simple.hatchNumber`. |

## Constraints

- `target` decides which class options are read (`classOptions.abs`, `.bv` or `.dnvgl`), which rule editions and load case ids are valid, and which class-specific result parts appear. See the class pages: [ABS](../classes/abs.md), [BV](../classes/bv.md), [DNVGL](../classes/dnvgl.md).
- `target` must agree with `calculation.acceleration.provider` and `classOptions.ruleEdition`; a calculation rejects a combination it does not support.
- `requestId` and `sessionId` are not interpreted. Use values that let you match a response to its request.

## Example

```json
{
  "schemaVersion": "1.1.0",
  "requestId": "example-abs-bay42",
  "sessionId": "example-session",
  "target": "ABS",
  "hatchNumber": "H10"
}
```

## See also

- [Response identity fields](../response/envelope.md)
- [Versioning](../concepts.md#versioning)
