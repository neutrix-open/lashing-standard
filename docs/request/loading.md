# loading

The loading condition: what changes from voyage to voyage. Common to every class. The vessel's fixed particulars are in [vessel](vessel.md).

| Field | Type | Unit | Required | Default | Scope | Meaning |
|---|---|---|---|---|---|---|
| `draft` | number ≥ 0 | m | yes | | common | Mean draught of the loading condition. |
| `gm` | number | m | yes | | common | Corrected metacentric height (GM) of the loading condition. |
| `cb` | number in (0, 1) or null | | no | | ABS | Block coefficient of the loading condition, at `draft`. Required by ABS. Not `vessel.cb`. |
| `lcg` | number or null | m | no | | common | Longitudinal centre of gravity, forward of AP. |
| `tcg` | number or null | m | no | | common | Transverse centre of gravity, port positive. |
| `vcg` | number or null | m | no | | common | Vertical centre of gravity above the baseline. |

## Constraints

- `gm` is the corrected value used for the calculation, including free-surface corrections.
- `cb` is the block coefficient of this loading condition (displacement / (1.025 · Lpp · B · `draft`)). `vessel.cb` is a different quantity, the value in the approved securing plan; a producer that has both sends both. ABS reads `loading.cb`; DNVGL and BV read `vessel.cb`.
- Where a class needs a value from both `loading` and `vessel` (for example the vertical centre of gravity for the roll centre), the class page says which it takes first.
- `loading` accepts further members. This standard defines none besides those listed above.

## Example

```json
{
  "loading": { "draft": 13.0, "gm": 2.2, "cb": 0.648, "lcg": 158.0, "tcg": 0.0, "vcg": 18.0 }
}
```

## See also

- [vessel](vessel.md)
- [ABS: roll centre and block coefficient](../classes/abs.md#how-abs-reads-the-common-fields)
