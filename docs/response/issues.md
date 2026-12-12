# warnings and errors

Lists of issues. A **warning** leaves the result published: it tells you something you should know, for example that a value was estimated or that a declared value was not used. An **error** removes all or part of the result: the request was invalid, or a stack could not be calculated. Both lists are always present and may be empty.

The structure is common. The codes are partly common and partly class-specific; class-specific codes are listed on the class pages.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `code` | string | yes | Stable machine-readable code in capital letters, for example `VALUE_DEFAULTED`. Programs act on the code. |
| `message` | string | yes | Explanation for a person. Its wording may change; do not parse it. |
| `path` | string or null | no | JSON path of the request value concerned, for example `$.stacksOnDeck[0].slots[1].cells[0].weight`; `null` when the issue concerns no single request value. In an [operation error](operation-error.md) it is a string, left out when the issue concerns no single request value. |
| `severity` | string | no | `info`, `warning` or `error`. |

Each issue object accepts further members; this standard defines none besides those listed.

## Common codes

| Code | Kind | Meaning |
|---|---|---|
| `REQUIRED` | error | A required value is missing. |
| `INVALID_REQUEST` | error | The request does not match the schema or a rule of this standard. |
| `INVALID_SCHEMA_VERSION` | error | `schemaVersion` is not a version this calculation reads. |
| `UNSUPPORTED_RULE_EDITION` | error | `classOptions.ruleEdition` is not registered by the calculation. |
| `INPUT_CONFLICT` | error | Two values that must agree do not. |
| `BAY_ROW_LAYOUT_REQUIRED` | error | The bay's `deckRows` is required (wind with neighbour-row shielding). |
| `BAY_ROW_NOT_IN_LAYOUT` | error | A stack's row is not in its bay's row list. |
| `BAY_ROW_LAYOUT_TCG_MISMATCH` | error | Occupied rows are not in decreasing `tcg` order along the row list. |
| `CELL_GUIDE_HEIGHT_UNKNOWN` | error, per stack | A stack with `cellGuides.coverage: "unknown"` is not calculated. |
| `CELL_GUIDE_NOT_MODELLED` | error, per stack | The calculation does not model on-deck cell guides; the stack is not calculated. |
| `WIND_SCREEN_NOT_REPRESENTABLE` | error, per stack | A declared wind screen cannot be represented; the stacks whose wind depends on it are not calculated. |
| `SECURING_POINT_RULE_DEFAULT_APPLIED` | warning | A securing-point value was taken from the class rule default. |
| `SECURING_POINT_VALUE_UNDECLARED` | warning | A securing-point value the class uses was not declared; the support was taken as rigid. |
| `SECURING_POINT_VALUE_NOT_USED_BY_TARGET` | warning | A declared securing-point value is not used by this class. |
| `CONTAINER_PROFILE_LIMIT_NOT_USED_BY_TARGET` | warning | A declared container limit is not used by this class; the rules value was used. |

An error that concerns one stack names it in `path`; the other stacks are calculated and the response is `partial`.

## Example

```json
{
  "warnings": [
    {
      "code": "BV_PERMISSIBLE_FORCES_FROM_RULE",
      "severity": "warning",
      "path": "$.classOptions.permissibleForces.container",
      "message": "not declared, taken from BV NR467 Pt F Ch 12 Sec 5 [6.2.1] (BV-NR467-2026-07): rackingTransverse 150 kN, ..."
    }
  ],
  "errors": []
}
```

## See also

- [Status, warnings and errors](../concepts.md#status-warnings-and-errors)
- Class-specific codes: [ABS](../classes/abs.md#warnings-and-errors), [BV](../classes/bv.md#warnings-and-errors), [DNVGL](../classes/dnvgl.md#warnings-and-errors)
