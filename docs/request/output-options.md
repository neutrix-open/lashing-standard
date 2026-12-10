# outputOptions

Chooses what the response contains. Common to every class; which modes a class supports is on its class page.

| Field | Type | Required | Default | Scope | Meaning |
|---|---|---|---|---|---|
| `outputOptions` | object | no | | common | Output selection. |
| `outputOptions.mode` | string | no | see below | common | `simple`, `detail`, `both` or `compact`. |

| Mode | The response contains |
|---|---|
| `simple` | `simple`: every check with its evidence. |
| `detail` | `detail`: ship motion, accelerations, geometry and forces per container and load case. |
| `both` | `simple` and `detail`. |
| `compact` | `simple` with the same paths, each check reduced to its identity fields and numbers. |

## Constraints

- When `outputOptions` or `mode` is omitted, the calculation chooses its default mode. Send the mode explicitly when your program depends on it.
- A calculation that does not support the requested mode refuses the request with an error. It never answers in another mode.
- The response states the mode it produced in `outputMode`.

## Example

```json
{
  "outputOptions": { "mode": "compact" }
}
```

## See also

- [Output modes](../concepts.md#output-modes-simple-detail-compact)
- [Response: simple and compact](../response/simple.md), [Response: detail](../response/detail.md)
- Mode support per class: [ABS](../classes/abs.md#output), [BV](../classes/bv.md#output), [DNVGL](../classes/dnvgl.md#output)
