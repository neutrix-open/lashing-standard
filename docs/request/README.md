# Request reference

A request is one JSON object. It describes one hatch or bay of container stacks, the vessel and loading condition, the securing equipment, the classification society whose rules are to be applied (`target`), and the calculation to use.

Schema: [lashing-request-1.1.schema.json](../../schema/lashing-request-1.1.schema.json). Read [Concepts](../concepts.md) first for units, coordinates and addressing.

## Top-level elements

"Scope" says whether an element is common to every class or belongs to one class. Where a class reads a common element in its own way, the class page says how: [ABS](../classes/abs.md), [BV](../classes/bv.md), [DNVGL](../classes/dnvgl.md).

| Element | Type | Required | Scope | Meaning | Page |
|---|---|---|---|---|---|
| `schemaVersion` | string | yes | common | Format version, `"1.1.0"` | [Identity](identity.md) |
| `requestId` | string | yes | common | Your identifier of the request | [Identity](identity.md) |
| `sessionId` | string or null | no | common | Your identifier of a group of requests | [Identity](identity.md) |
| `target` | string | yes | common | `ABS`, `BV` or `DNVGL` | [Identity](identity.md) |
| `hatchNumber` | string or null | no | common | Hatch or report group label | [Identity](identity.md) |
| `outputOptions` | object | no | common | What the response contains | [Output options](output-options.md) |
| `calculation` | object | yes | common | Calculation, acceleration model and load cases | [Calculation](calculation.md) |
| `units` | object | yes | common | Unit declaration | [Units](units.md) |
| `vessel` | object | yes | common, with a DNVGL part | Vessel particulars | [Vessel](vessel.md) |
| `loading` | object | yes | common | Loading condition | [Loading](loading.md) |
| `equipment` | object | yes | common | Rods, twistlocks, container property sets | [Equipment](equipment.md) |
| `bays` | array | yes | common | Bay positions and row layouts | [Bays](bays.md) |
| `stacksOnDeck` | array | yes | common | Stacks on deck; may be empty | [Stacks](stacks.md) |
| `stacksInHold` | array | yes | common | Stacks in the hold; may be empty | [Stacks](stacks.md) |
| `classOptions` | object | yes | common frame, class-specific blocks | Rule edition, permissible forces, class settings | [Class options](class-options.md) |
| `extensions` | object | no | open | Implementation-specific data | [Extensions](extensions.md) |

The schema lets a request carry further top-level members. This standard defines none besides those listed above; a calculation may ignore them or report them with a warning. Some objects inside the request accept only their listed fields; the pages say which.

## Shape of a request

```json
{
  "schemaVersion": "1.1.0",
  "requestId": "example-dnvgl-bay42",
  "target": "DNVGL",
  "outputOptions": { "mode": "simple" },
  "calculation": { "solver": { }, "acceleration": { } },
  "units": { "mass": "kg", "dimension": "mm", "position": "m", "stiffness": "kN/mm",
             "force": "kN", "pressure": "kN/m2", "angle": "deg" },
  "vessel": { },
  "loading": { },
  "hatchNumber": "H10",
  "equipment": { "lashingRods": { }, "twistlocks": { } },
  "bays": [ ],
  "stacksOnDeck": [ ],
  "stacksInHold": [ ],
  "classOptions": { "ruleEdition": "DNVGL-RULES-2013", "permissibleForces": { "container": { } } }
}
```

Complete example requests, each with a response, are in [samples](../../samples): [ABS](../../samples/abs), [BV](../../samples/bv), [DNVGL](../../samples/dnvgl).
