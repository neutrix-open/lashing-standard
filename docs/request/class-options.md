# classOptions

The rule edition, the permissible container forces, and the settings of each class. The frame is common; `abs`, `bv` and `dnvgl` are class-specific blocks, described in full on the class pages. A calculation reads only the block of its `target`.

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `ruleEdition` | string | yes | common field, class-specific values | Rule edition to apply. |
| `permissibleForces` | object | yes | common | Permissible forces declared by you (below). |
| `abs` | object | no | ABS | [ABS settings](../classes/abs.md#class-options) |
| `bv` | object | no | BV | [BV settings](../classes/bv.md#class-options) |
| `dnvgl` | object | no | DNVGL | [DNVGL settings](../classes/dnvgl.md#class-options) |

## Rule edition

`ruleEdition` names the edition of the class rules to apply. Each class registers its own values; they are listed on the class pages. An edition the calculation does not register is rejected with `UNSUPPORTED_RULE_EDITION`; it is never replaced by another edition. A blank edition is rejected with `REQUIRED`. The response reports the edition applied in `ruleEdition`.

`classOptions.ruleEdition` is the edition of the strength and acceptance rules. `calculation.acceleration.ruleEdition` is the edition of the acceleration model. The class pages say which combinations are valid.

## Permissible forces

`permissibleForces.container` (object, required, may be empty) declares container limits that replace the rules values. A field given here is used; a field left out keeps the rules value. Device limits stay with the device in `equipment` (`swl`, `horizontalSwl`, `verticalSwl`).

| Field | Type | Unit | Meaning |
|---|---|---|---|
| `rackingTransverse` | number ≥ 0 | kN | End-frame racking. |
| `rackingLongitudinal` | number ≥ 0 | kN | Side-wall racking. |
| `cornerPostCompression` | number ≥ 0 | kN | Corner post compression. |
| `cornerPostTension` | number ≥ 0 | kN | Corner post tension (lifting at a lower corner). |
| `verticalForceContainerBottom` | number ≥ 0 | kN | Vertical force at the container bottom. |
| `cornerPostCompressionMixed45` | number ≥ 0 | kN | Corner post compression of a 45 ft container in mixed stowage. |
| `stackWeight` | number ≥ 0 | kg | Stack mass. |

Rules:

1. For each container and each limit, a check uses the container's [property profile](equipment.md#container-property-profile) value, else the value here, else the rules value.
2. Each check says which in `allowableBasis` (`containerProfile`, `declaredCommonLimit` or `rulesStrengthLimit`) and names the source in `allowableReference`.
3. A declared value never makes a check more eligible for approval than the rules value it replaces.
4. A class that cannot apply a declared field keeps its rules value and says so with a warning. The class pages say which fields each class applies.

## Example

```json
{
  "classOptions": {
    "ruleEdition": "DNVGL-RULES-2013",
    "permissibleForces": { "container": { "cornerPostCompression": 942.0 } },
    "dnvgl": {
      "routeId": "unrestricted",
      "withWind": true,
      "windInputMode": "dnvglAutomatic",
      "verticalClearance": 12.0,
      "twistlockHeight": 30.0
    }
  }
}
```

## See also

- Class settings and rule editions: [ABS](../classes/abs.md), [BV](../classes/bv.md), [DNVGL](../classes/dnvgl.md)
- [Equipment: container property profile](equipment.md#container-property-profile)
- [Response: check fields `allowable`, `allowableBasis`, `allowableReference`](../response/simple.md#check)
