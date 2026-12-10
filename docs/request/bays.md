# bays

Every bay used by a stack: its longitudinal position and, where a class needs it, the row layout of the bay. A stack names its bay with `bayNo`.

The position of each occupied row is given by its stack (`stack.tcg`, `stack.bottomZ`). The row layout adds what the stacks cannot say: which row positions exist between and beside them, including the empty ones. Only some classes use it (see [What each class reads](#what-each-class-reads)).

| Field | Type | Unit | Required | Scope | Meaning |
|---|---|---|---|---|---|
| `bayNo` | string | | yes | common | Bay number as in the stowage plan. |
| `longarFlag` | integer | | yes | common | Longitudinal position: `1` fore 20 ft position, `2` aft 20 ft position, `0` or `3` the whole 40 ft slot. |
| `lcg` | object | | yes | common | Longitudinal centre of the bay. Accepts only `onDeck` and `inHold`. |
| `lcg.onDeck` | number | m | yes | common | For stacks on deck, forward of AP. |
| `lcg.inHold` | number | m | yes | common | For stacks in the hold, forward of AP. |
| `deckRows` | array of strings | | see below | class-specific: DNVGL | Every on-deck row position of the bay, from port to starboard, occupied or empty. Unique, at least one. |
| `holdRows` | array of strings | | no | common | The same for the hold. No class requires it. |

## Constraints

1. `deckRows` and `holdRows` list the physical rows from port to starboard. Each row appears once.
2. Every on-deck stack of the bay names a row listed in `deckRows`; with `holdRows`, the same for in-hold stacks.
3. Along the list, occupied rows have strictly decreasing `stack.tcg` (port positive).
4. A listed row without a stack is empty: no container, no shielding.
5. The layout is a fact of the bay plan. List every row position, including those empty in this loading condition. A calculation never infers empty rows from gaps in row numbers or positions.
6. A class that models the shielding by neighbouring rows requires `deckRows` for every bay with on-deck stacks, and rejects the request without it. A class that does not, ignores the layout. See [DNVGL](../classes/dnvgl.md#how-dnvgl-reads-the-common-fields).

## What each class reads

| Class | `deckRows` |
|---|---|
| ABS | not read |
| BV | not read |
| DNVGL | required in every request, also with wind off |

ABS and BV take the wind on each container from `cell.windExposure`, as the caller gives it, so a request may contain only the occupied rows. DNVGL refuses a request without the layout. With wind it takes from the layout the place of every row in the list: which row stands beside which (only the row directly beside a stack shields it, and an empty row shields nothing), and where a row stands from the edge, for the windward-row terms; an empty row at the edge counts. It does not need the position of an empty row; it checks only that the occupied rows' `stack.tcg` decrease along the list.

**List every row position, not only the occupied ones.** A request with stacks in rows 02 and 01 only must still send the whole layout, for example `["16", …, "02", "00", "01", …, "15"]`. A list `["02", "01"]` would tell the calculation that the two rows stand side by side and shield each other, although the empty row 00 lies between them. In the DNVGL sample, sending only the occupied rows `["16", "14"]` instead of the whole layout changes 26 of its 300 numbers.

## Example

```json
{
  "bays": [
    {
      "bayNo": "42",
      "longarFlag": 3,
      "lcg": { "onDeck": 236.4, "inHold": 236.4 },
      "deckRows": ["16", "14", "12", "10", "08", "06", "04", "02", "00",
                   "01", "03", "05", "07", "09", "11", "13", "15"],
      "holdRows": ["14", "12", "10", "08", "06", "04", "02", "00",
                   "01", "03", "05", "07", "09", "11", "13"]
    }
  ]
}
```

## See also

- [Addressing](../concepts.md#addressing-bay-row-tier-cell-corner)
- [Stacks](stacks.md)
