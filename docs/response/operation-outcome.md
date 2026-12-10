# operationOutcome

How the operation itself ended, as a program would report it. Always present. It is separate from the engineering `status` and from the status of each check. Common to every class. Accepts only these fields.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `operation` | string | yes | Always `calculate`. |
| `status` | string | yes | `completed`, `partial`, `failed` or `cancelled`. |
| `phase` | string | yes | Phase in which the operation ended: `completed`, `validation` (the request was rejected), `execution` (the calculation started but could not publish a result) or `cancelled`. An [operation error](operation-error.md), written when no response can be, uses `invocation`, `input`, `parse`, `validation`, `output` or `cancelled`. |
| `exitCode` | integer | yes | Process exit code (below). |
| `exitClass` | string | yes | Name of `exitCode`. |

| `exitCode` | `exitClass` | Meaning |
|---|---|---|
| 0 | `completed` | The operation completed. |
| 1 | `executionFailed` | The calculation started but could not publish a result. |
| 2 | `operationFailed` | Input, output or invocation failed before a result could be completed. |
| 3 | `invalidInput` | The request was rejected. |
| 5 | `cancelled` | The caller cancelled the operation; no partial result is published. |

`exitCode` and `exitClass` always agree as in the table.

## Examples

A completed calculation:

```json
{ "operationOutcome": { "operation": "calculate", "status": "completed", "phase": "completed",
                        "exitCode": 0, "exitClass": "completed" } }
```

A rejected request (`status: "failed"`, no result):

```json
{ "operationOutcome": { "operation": "calculate", "status": "failed", "phase": "validation",
                        "exitCode": 3, "exitClass": "invalidInput" } }
```

## See also

- [Envelope: status](envelope.md#status)
- [Operation error](operation-error.md): the same object when no response is produced
- [Status, warnings and errors](../concepts.md#status-warnings-and-errors)
