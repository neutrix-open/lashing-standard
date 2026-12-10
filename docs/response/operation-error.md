# Operation error

What a program writes instead of a response when it cannot produce one. Common to every class.

Schema: [lashing-operation-error-1.1.schema.json](../../schema/lashing-operation-error-1.1.schema.json).

## When

A program writes an operation error when the operation ends before a response exists:

- the request cannot be read: it is not JSON, or not a request of this format (`phase: "parse"`);
- the request is rejected before the calculation starts, for example because a value the class requires is missing (`phase: "validation"`);
- the program cannot start, read its input or write its output (`phase: "invocation"`, `"input"` or `"output"`);
- the caller cancels the operation (`phase: "cancelled"`).

A rejected request can be answered either way: with an operation error, or with a response that has `status: "failed"` and `phase: "validation"` when the program has already built the response envelope. A calculation that starts and then publishes nothing is always answered with a response that has `status: "failed"` ([Envelope](envelope.md#status)).

An operation error has no `requestId`, `target` or `provenance`. That is how a consumer tells it apart from a response.

## Fields

Accepts only these fields.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `schemaVersion` | string | yes | Version of this format. Always `"1.1.0"`. |
| `status` | string | yes | Always `failed`. |
| `errors` | array | yes | Why no response was produced. At least one. |
| `warnings` | array | yes | Warnings found before the operation ended. May be empty. |
| `operationOutcome` | object | yes | How the operation ended (below). |

Each entry of `errors` and `warnings` has `severity` (`info`, `warning` or `error`), `code`, `message` and, where it applies, `path`, as in a response ([Warnings and errors](issues.md)). No other member is allowed.

### operationOutcome

The object of a response ([Operation outcome](operation-outcome.md)), with the values that end an operation early; `invocation`, `input`, `parse` and `output` occur only here:

| Field | Values |
|---|---|
| `operation` | `calculate` |
| `status` | `failed` or `cancelled` |
| `phase` | `invocation`, `input`, `parse`, `validation`, `output` or `cancelled` |
| `exitCode` | `2`, `3` or `5` |
| `exitClass` | `operationFailed`, `invalidInput` or `cancelled` |

| `exitCode` | `exitClass` | `status` | `phase` |
|---|---|---|---|
| 2 | `operationFailed` | `failed` | `invocation`, `input` or `output` |
| 3 | `invalidInput` | `failed` | `parse` or `validation` |
| 5 | `cancelled` | `cancelled` | `cancelled` |

## Example

The DNVGL sample request without its row layout `bays[].deckRows`, which DNVGL requires ([samples/dnvgl](../../samples/dnvgl), `request-refused.json` and `response-refused.json`):

```json
{
  "schemaVersion": "1.1.0",
  "status": "failed",
  "errors": [
    {
      "severity": "error",
      "code": "BAY_ROW_LAYOUT_REQUIRED",
      "path": "$.bays[0].deckRows",
      "message": "bays[0].deckRows (bay 42) is required with wind: ..."
    }
  ],
  "warnings": [
    { "severity": "warning", "code": "DNVGL_LASHING_FORCE_NOT_ATTRIBUTED", "path": "...", "message": "..." }
  ],
  "operationOutcome": { "operation": "calculate", "status": "failed", "phase": "validation",
                        "exitCode": 3, "exitClass": "invalidInput" }
}
```

## See also

- [Envelope: status](envelope.md#status)
- [Operation outcome](operation-outcome.md)
- [Status, warnings and errors](../concepts.md#status-warnings-and-errors)
