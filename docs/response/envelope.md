# Envelope: schemaVersion, requestId, sessionId, status, target, ruleEdition, outputMode, elapsedMs

The top-level fields that identify the response and state its outcome. All are common to every class; the values of `ruleEdition` are class-specific.

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `schemaVersion` | string | yes | common | Version of this format. Always `"1.1.0"`. |
| `requestId` | string | yes | common | The `requestId` of the request. |
| `sessionId` | string or null | no | common | The `sessionId` of the request. |
| `status` | string | yes | common | `success`, `partial` or `failed` (below). |
| `target` | string | yes | common | Class whose rules were applied: `ABS`, `BV` or `DNVGL`. |
| `ruleEdition` | string | yes | common field, class-specific values | Rule edition that was applied. Always the edition actually used, never a fixed value. |
| `outputMode` | string | yes | common | Output mode produced: `simple`, `detail`, `both` or `compact`. |
| `elapsedMs` | integer ≥ 0 | yes | common | Time taken, in milliseconds. |

## status

| Value | Meaning | Result blocks |
|---|---|---|
| `success` | Every requested result is published. Individual checks may still be `fail`. | present as `outputMode` requires |
| `partial` | Some results are published; the errors say what is missing, for example a stack that could not be calculated. | present as `outputMode` requires |
| `failed` | No result is published. When no response can be produced at all, the program writes an [operation error](operation-error.md) instead. | absent |

`status` is the engineering outcome. How the program ended is in [`operationOutcome`](operation-outcome.md); the verdict of each check is in the check's own `status` ([Simple result](simple.md#check)).

## Constraints

- `target` equals `simple.rule` when `simple` is present.
- `ruleEdition` is the edition applied. A calculation never applies another edition than the one requested; it rejects the request instead.

## Example

```json
{
  "schemaVersion": "1.1.0",
  "requestId": "example-bv-bay42",
  "sessionId": "example-session",
  "status": "success",
  "target": "BV",
  "ruleEdition": "BV-NR467-2026-07",
  "outputMode": "compact",
  "elapsedMs": 48
}
```

## See also

- [Status, warnings and errors](../concepts.md#status-warnings-and-errors)
- [Request identity fields](../request/identity.md)
