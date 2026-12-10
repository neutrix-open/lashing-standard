# units

Declares the units of the request. Every value is fixed; the block makes them explicit so that nobody has to guess. Common to every class. The object accepts further members, but this standard defines none.

| Field | Type | Required | Value | Scope | Used for |
|---|---|---|---|---|---|
| `units.mass` | string | yes | `"kg"` | common | Container and stack mass |
| `units.dimension` | string | yes | `"mm"` | common | Container, twistlock and rod dimensions; lashing vectors `dx`, `dy`, `dz` and `totalLength` |
| `units.position` | string | yes | `"m"` | common | Positions in the ship and vessel particulars |
| `units.stiffness` | string | yes | `"kN/mm"` | common | Stiffness |
| `units.force` | string | yes | `"kN"` | common | Forces and safe working loads |
| `units.pressure` | string | yes | `"kN/m2"` | common | Wind pressure |
| `units.angle` | string | yes | `"deg"` | common | Angles |
| `units.acceleration` | string | no | `"m/s2"` (m/s²) | common | Accelerations in results |
| `units.displacement` | string | no | `"mm"` | common | Displacements in results |

A few fields have units of their own, stated with each field: vessel speed in knots, displacement in t, areas in m2 or mm2, rod modulus in N/mm2, wind exposure in percent.

## Example

```json
{
  "units": {
    "mass": "kg", "dimension": "mm", "position": "m", "stiffness": "kN/mm",
    "force": "kN", "pressure": "kN/m2", "angle": "deg"
  }
}
```

## See also

- [Units in Concepts](../concepts.md#units), including the millimetre rule for lashing vectors
