# Response reference

A response is one JSON object: the answer to one request. It always carries the outcome, the issues found, and which calculation produced it. When the calculation succeeded, wholly or partly, it also carries the result in the layout the request asked for.

Schema: [lashing-response-1.1.schema.json](../../schema/lashing-response-1.1.schema.json). Read [Concepts](../concepts.md) first for units, coordinates and status.

## Top-level elements

"Scope" says whether an element is common to every class or belongs to one class. Where a class fills a common element in its own way, the class page says how: [ABS](../classes/abs.md), [BV](../classes/bv.md), [DNVGL](../classes/dnvgl.md).

| Element | Type | Required | Scope | Meaning | Page |
|---|---|---|---|---|---|
| `schemaVersion` | string | yes | common | Format version, `"1.1.0"` | [Envelope](envelope.md) |
| `requestId` | string | yes | common | The request's `requestId` | [Envelope](envelope.md) |
| `sessionId` | string or null | no | common | The request's `sessionId` | [Envelope](envelope.md) |
| `status` | string | yes | common | `success`, `partial` or `failed` | [Envelope](envelope.md) |
| `target` | string | yes | common | Class whose rules were applied | [Envelope](envelope.md) |
| `ruleEdition` | string | yes | common field, class-specific values | Rule edition applied | [Envelope](envelope.md) |
| `outputMode` | string | yes | common | Output mode produced | [Envelope](envelope.md) |
| `elapsedMs` | integer | yes | common | Time taken | [Envelope](envelope.md) |
| `warnings` | array | yes | common envelope, class-specific codes | Issues that leave the result published | [Warnings and errors](issues.md) |
| `errors` | array | yes | common envelope, class-specific codes | Issues that removed all or part of the result | [Warnings and errors](issues.md) |
| `provenance` | object | yes | common, with DNVGL fields | Calculation and acceleration model that produced the response | [Provenance](provenance.md) |
| `loadCombinationCoverage` | array | no | common field, class-specific ids | Which load cases were evaluated | [Load combination coverage](load-combination-coverage.md) |
| `operationOutcome` | object | yes | common | How the operation ended | [Operation outcome](operation-outcome.md) |
| `simple` | object | conditional | common layout, class-specific values | Every check | [Simple and compact result](simple.md) |
| `detail` | object or null | conditional | common frame, class-specific content | Calculation detail | [Detail result](detail.md) |
| `extensions` | object | no | open | Implementation-specific data | [Extensions](extensions.md) |

## When `simple` and `detail` are present

| `status` | `outputMode` | `simple` | `detail` |
|---|---|---|---|
| `success` or `partial` | `simple`, `compact` | required | — |
| `success` or `partial` | `detail` | — | required |
| `success` or `partial` | `both` | required | required |
| `failed` | any | not allowed | not allowed |

With `outputMode: "compact"`, `simple` has the compact form.

## When no response is produced

When the operation ends before a response exists, for example because the request cannot be read, the program writes an [operation error](operation-error.md) instead of a response: `schemaVersion`, `status: "failed"`, `errors`, `warnings` and `operationOutcome`, validated by [lashing-operation-error-1.1.schema.json](../../schema/lashing-operation-error-1.1.schema.json).

## Shape of a response

```json
{
  "schemaVersion": "1.1.0",
  "requestId": "example-dnvgl-bay42",
  "sessionId": "example-session",
  "status": "success",
  "target": "DNVGL",
  "ruleEdition": "DNVGL-RULES-2013",
  "outputMode": "simple",
  "elapsedMs": 15,
  "warnings": [ ],
  "errors": [ ],
  "provenance": { },
  "loadCombinationCoverage": [ { } ],
  "operationOutcome": { "operation": "calculate", "status": "completed", "phase": "completed",
                        "exitCode": 0, "exitClass": "completed" },
  "simple": { }
}
```

Complete example responses, each beside its request, are in [samples](../../samples): [ABS](../../samples/abs), [BV](../../samples/bv), [DNVGL](../../samples/dnvgl).
