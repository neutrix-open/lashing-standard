# calculation

Selects the calculation that answers the request, the acceleration model, and the load cases. The structure is common; the method names, rule editions and load case ids are class-specific and listed on the class pages.

| Field | Type | Required | Default | Scope | Meaning |
|---|---|---|---|---|---|
| `calculation.solver` | object | yes | | common | The calculation that is to answer the request. |
| `calculation.solver.provider` | string | yes | | common | Who provides the calculation. |
| `calculation.solver.method` | string | yes | | common | Name of the calculation, as registered by its provider. |
| `calculation.solver.modelVersion` | string | yes | | common | Version of the calculation model. |
| `calculation.acceleration` | object | yes | | common | The acceleration model: the rules from which the ship accelerations are taken. |
| `calculation.acceleration.provider` | string | yes | | common | Owner of the rules; normally the same as `target`. |
| `calculation.acceleration.method` | string | yes | | class-specific value | Acceleration model, for example `dnvgl-rules-2013`. |
| `calculation.acceleration.ruleEdition` | string | yes | | class-specific value | Rule edition of the acceleration model. |
| `calculation.loadCaseIds` | array of strings | no | every load case the calculation supports | common field, class-specific values | Load cases to evaluate. Unique, at least one. |

## Constraints

- `solver` identifies an implementation of a calculation. Its three values are chosen by the provider of that implementation and published with it; a calculation rejects a `solver` it does not recognise. The samples in this repository use the neutral values `{"provider": "Neutrix", "method": "abs" | "bv" | "dnvgl", "modelVersion": "2026.12"}`.
- `acceleration.provider`, `acceleration.method` and `acceleration.ruleEdition` must form a combination the class registers, and `acceleration.ruleEdition` must match `classOptions.ruleEdition`. Otherwise the request is rejected. They are listed on the class pages.
- `loadCaseIds` selects a subset of the class's load cases, in any order. An id the calculation does not know is rejected; nothing is evaluated silently in its place.

## Example

```json
{
  "calculation": {
    "solver": { "provider": "Neutrix", "method": "bv", "modelVersion": "2026.12" },
    "acceleration": { "provider": "BV", "method": "bv-nr467-2026-07", "ruleEdition": "BV-NR467-2026-07" },
    "loadCaseIds": ["BV-LC2-MAX-PORTWIND", "BV-LC2-MIN-STBDWIND"]
  }
}
```

## See also

- Acceleration models and load case ids: [ABS](../classes/abs.md#rule-editions-and-acceleration), [BV](../classes/bv.md#rule-editions-and-acceleration), [DNVGL](../classes/dnvgl.md#rule-editions-and-acceleration)
- [Response: provenance](../response/provenance.md), which repeats the calculation that answered
- [Response: loadCombinationCoverage](../response/load-combination-coverage.md)
