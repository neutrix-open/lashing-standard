# vessel

Principal particulars of the vessel. They describe the ship and do not change between loading conditions; the loading condition is in [loading](loading.md).

The block is common. Each class reads the subset its rules need; a field a class needs but you omit is either estimated (with a warning saying so) or makes the request fail. The class pages list what each class requires. `vessel.dnvgl` is DNVGL-specific.

| Field | Type | Unit | Required | Default | Scope | Meaning |
|---|---|---|---|---|---|---|
| `vesselId` | string | | yes | | common | Stable identifier of the vessel, for example its IMO number or a fleet code. |
| `lpp` | number > 0 | m | yes | | common | Length between perpendiculars. |
| `loa` | number > 0 or null | m | no | | common | Length overall. |
| `ruleLength` | number > 0 or null | m | no | derived from `lpp` by the class | common | Rule length as the class rules define it. |
| `distanceAetoAp` | number ≥ 0 or null | m | no | class default | common | Distance from the aft end to the aft perpendicular. |
| `breadth` | number > 0 | m | yes | | common | Moulded breadth. |
| `depth` | number > 0 | m | yes | | common | Moulded depth. |
| `speed` | number ≥ 0 or null | knots | no | | common | Service speed. |
| `cb` | number in (0, 1] or null | | no | | common | Block coefficient as given in the approved container securing arrangements plan. Not recalculated from the loading condition. ABS reads [`loading.cb`](loading.md) instead. |
| `cbProvenance` | object | | no | | common | Where `cb` comes from (below). |
| `cwl` | number in (0, 1] or null | | no | class default | common | Waterplane area coefficient. |
| `displacement` | number ≥ 0 or null | t | no | | common | Displacement. |
| `draftSummer` | number ≥ 0 or null | m | no | | common | Summer load line draught. |
| `draftMax` | number ≥ 0 or null | m | no | | common | Maximum draught. |
| `designDraft` | number ≥ 0 or null | m | no | | common | Design draught. |
| `scantlingDraft` | number ≥ 0 or null | m | no | class default | common | Scantling draught. |
| `maximumTiersOnDeck` | integer ≥ 1 or null | | no | | common | Largest number of tiers the vessel's securing plan places on the weather deck at about half its length. A constant of the vessel. |
| `lcg` | number or null | m | no | | common | Longitudinal centre of gravity, forward of AP. |
| `lcf` | number or null | m | no | | common | Longitudinal centre of flotation, forward of AP. |
| `tcg` | number or null | m | no | | common | Transverse centre of gravity, port positive. |
| `vcg` | number or null | m | no | | common | Vertical centre of gravity above the baseline. |
| `hasBilgeKeels` | boolean | | no | none | common | `true`: bilge keels fitted. `false`: none. Omitted: not declared. A class that needs it rejects an omitted value; it never assumes either. |
| `bilgeKeelArea` | number ≥ 0 or null | m2 | no | | common | Total projected area of both bilge keels together (not one side). |
| `bilgeKeelHeight` | number ≥ 0 or null | m | no | | common | Breadth of the bilge keel plate, measured normal to the hull. |
| `antiRollingTankFactor` | number or null | | no | | common | Correction factor for an anti-rolling tank, 0 to 1. |
| `rollCenter` | number or null | m | no | estimated by the class | common | Height of the roll centre above the baseline. |
| `pitchCenter` | number or null | m | no | estimated by the class | common | Position of the pitch centre, forward of AP. |
| `dnvgl` | object | | no | | DNVGL | DNVGL vessel values (below). |

### cbProvenance

Accepts only these fields.

| Field | Type | Required | Meaning |
|---|---|---|---|
| `basis` | string | yes | Always `approvedContainerSecuringArrangementsPlan`. |
| `reference` | string | yes | The approved plan or test-condition record the value is taken from. |
| `classCode`, `edition`, `issuer` | string or null | no | Issuing class, edition and issuer of that document. |
| `documentSha256` | string or null | no | SHA-256 of that document, 64 hexadecimal digits. |
| `applicabilityStatement` | string or null | no | Why the value applies to this vessel. |

### vessel.dnvgl (DNVGL)

| Field | Type | Unit | Required | Meaning |
|---|---|---|---|---|
| `bilgeKeelArea` | number ≥ 0 or null | m2 | DNVGL: when `hasBilgeKeels` is `true` | Total projected area of both bilge keels. When `vessel.bilgeKeelArea` is also given, the two must be equal. |

## Constraints

- Lengths, breadth, depth and draughts are in metres; positions are measured as in [Coordinates and signs](../concepts.md#coordinates-and-signs).
- `vessel` accepts further members. This standard defines none besides those listed above.

## Example

```json
{
  "vessel": {
    "vesselId": "EXAMPLE-VESSEL",
    "lpp": 320.0, "loa": 335.0, "breadth": 43.2, "depth": 24.6,
    "ruleLength": 314.0, "distanceAetoAp": 6.0,
    "speed": 22.0, "cb": 0.66, "cwl": 0.82,
    "designDraft": 13.0, "scantlingDraft": 14.5,
    "hasBilgeKeels": true, "bilgeKeelArea": 80.0,
    "dnvgl": { "bilgeKeelArea": 80.0 }
  }
}
```

## See also

- What each class reads: [ABS](../classes/abs.md#how-abs-reads-the-common-fields), [BV](../classes/bv.md#how-bv-reads-the-common-fields), [DNVGL](../classes/dnvgl.md#how-dnvgl-reads-the-common-fields)
- [loading](loading.md)
