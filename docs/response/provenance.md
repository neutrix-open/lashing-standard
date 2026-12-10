# provenance

Which calculation and which acceleration model produced the response, and with which settings. Always present, also in a failed response. Common to every class; the DNVGL calculation adds the route and wind fields marked below.

| Field | Type | Required | Scope | Meaning |
|---|---|---|---|---|
| `standard` | string | yes | common | Always `neutrix-lashing-io`. |
| `standardVersion` | string | yes | common | Version of this format. Always `"1.1.0"`. |
| `solverProvider` | string | yes | common | Who provided the calculation. |
| `solverMethod` | string | yes | common | Name of the calculation. |
| `solverModelVersion` | string | yes | common | Version of the calculation model. |
| `solverCommit` | string or null | no | common | Source revision of the calculation, when known. |
| `accelerationProvider` | string | yes | common | Owner of the acceleration rules. |
| `accelerationMethod` | string | yes | common | Acceleration model. |
| `accelerationRuleEdition` | string or null | no | common | Rule edition of the acceleration model. |
| `accelerationOutputBasis` | string | no | common | How accelerations are reported: `rulesResultantForces` (the rules' combined design forces; no separate angular accelerations) or `twelveSignedTotalInstantaneousAccelerations`. |
| `schemaCompatibility` | object | no | common | How the request's `schemaVersion` was read (below). |
| `shipMotionComponentScope` | string | no | DNVGL | Which motion components the rules' design forces combine. |
| `angularAccelerationOutput` | string | no | DNVGL | `notSeparatelyDefinedByDnvContainerSecuringRules`. |
| `dnvglRoute` | object | no | DNVGL | The route applied (below). |
| `windInputMode` | string | no | DNVGL | Wind input mode applied: `off`, `dnvglAutomatic` or `explicitPerContainer`. |
| `windRuleBasis`, `windGeometryScope` | string | no | DNVGL | Rules and geometry the wind was taken from. |
| `windDirectionScope` | string | no | DNVGL | `transverseOnly`. |
| `windIncidence` | array | no | DNVGL | Wind directions evaluated: `port`, `starboard`. |
| `windLoadCombinationScope` | string | no | DNVGL | Load combination that carries wind: `LC1`. |

`provenance` accepts further members, with which an implementation may report more about itself. This standard defines none besides those listed.

## schemaCompatibility

Accepts only these fields.

| Field | Type | Meaning |
|---|---|---|
| `inputVersion` | string | `schemaVersion` of the request. |
| `supportedMajor` | integer | Major version the calculation reads: `1`. |
| `canonicalOutputVersion` | string | Version of the response: `"1.1.0"`. |
| `mode` | string | `exact`: the request has the response's version. `supportedMajorForwardCompatible`: the request has another version of the same major version and was read as such. |

## dnvglRoute (DNVGL)

Accepts only these fields.

| Field | Type | Meaning |
|---|---|---|
| `inputId` | string or null | `classOptions.dnvgl.routeId` as sent. |
| `resolvedId` | string | Route applied, for example `unrestricted`. |
| `displayName` | string | Name of the route. |
| `serviceBasis` | string | `unrestricted`, `routeSpecificRscsPlus` or `individual`. |
| `inputIndividualRouteFactor` | number or null | `individualRouteFactor` as sent. |
| `transverseAccelerationReductionFactor` | number 0.83–1.0 | Route factor applied to the transverse acceleration. |
| `rulesReference` | string | Rules clause of the route factor. |

## Example

```json
{
  "provenance": {
    "standard": "neutrix-lashing-io",
    "standardVersion": "1.1.0",
    "solverProvider": "Neutrix",
    "solverMethod": "dnvgl",
    "solverModelVersion": "2026.12",
    "solverCommit": null,
    "accelerationProvider": "DNVGL",
    "accelerationMethod": "dnvgl-rules-2013",
    "accelerationRuleEdition": "DNVGL-RULES-2013",
    "accelerationOutputBasis": "rulesResultantForces",
    "schemaCompatibility": { "inputVersion": "1.1.0", "supportedMajor": 1,
                             "canonicalOutputVersion": "1.1.0", "mode": "exact" },
    "dnvglRoute": {
      "inputId": "unrestricted", "resolvedId": "unrestricted", "displayName": "Unrestricted service",
      "serviceBasis": "unrestricted", "transverseAccelerationReductionFactor": 1.0,
      "rulesReference": "DNV-RU-SHIP Pt.6 Ch.4 Sec.10 [2.3.1], [2.4.1]-[2.4.3], Table 4 (July 2025)"
    },
    "windInputMode": "dnvglAutomatic",
    "windDirectionScope": "transverseOnly",
    "windIncidence": ["port", "starboard"],
    "windLoadCombinationScope": "LC1"
  }
}
```

## See also

- [Request: calculation](../request/calculation.md)
- [DNVGL: routes and wind](../classes/dnvgl.md#class-options)
