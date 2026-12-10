# Concepts

This page explains the ideas the rest of the documentation relies on. Read it first.

- [What the format is for](#what-the-format-is-for)
- [Units](#units)
- [Coordinates and signs](#coordinates-and-signs)
- [Addressing: bay, row, tier, cell, corner](#addressing-bay-row-tier-cell-corner)
- [From request to response](#from-request-to-response)
- [Output modes: simple, detail, compact](#output-modes-simple-detail-compact)
- [Status, warnings and errors](#status-warnings-and-errors)
- [Containers whose mass is not known](#containers-whose-mass-is-not-known)
- [Common format and class-specific parts](#common-format-and-class-specific-parts)
- [Versioning](#versioning)

## What the format is for

A container lashing calculation checks whether the containers on a ship, with their twistlocks and lashing rods, can carry the forces the ship's motions and the wind put on them. The classification society's rules say which accelerations to assume, which load cases to run and which forces are permissible.

This format is the interface between a program that knows the stowage (a stowage planner, a loading computer) and a program that performs the calculation. The planner sends a **request**; the calculation sends back a **response**. The same request can be sent to calculations for different classification societies: only the `target`, the `calculation` selection and the class options change.

## Units

Every request carries a `units` block. Its values are fixed; the block is there so that nobody has to guess.

| Quantity | Unit | Used for |
|---|---|---|
| mass | kg | container mass, stack mass |
| dimension | mm | container, twistlock and rod dimensions; lashing vectors `dx`, `dy`, `dz` and `totalLength` |
| position | m | positions in the ship: `x`, `y`, `z`, `lcg`, `tcg`, `bottomZ`; vessel particulars |
| stiffness | kN/mm | rod, fitting and container stiffness |
| force | kN | forces and safe working loads |
| pressure | kN/m2 | wind pressure |
| angle | deg | angles |
| acceleration | m/s2 | accelerations in results |
| displacement | mm | displacements in results |

Two rules need attention:

- **Lashing vectors are in millimetres, positions in metres.** `dx`, `dy`, `dz` and `totalLength` of a rod are lengths of a device, not positions in the ship, so they are in mm. A vector sent in metres is read as 1000 times shorter. The calculation still completes, but the rod is nearly rigid and the result is wrong without any error.
- **Rod modulus is in N/mm2.** A steel lashing rod is typically 140000 N/mm2.

## Coordinates and signs

The ship's coordinate system:

| Axis | Positive direction | Measured from |
|---|---|---|
| +X | forward | the aft perpendicular (AP) |
| +Y | port | the centreline |
| +Z | up | the baseline |

- `tcg` values are **port positive**: a stack on the port side has a positive `tcg`.
- A lashing rod is described by the vector **from the container corner to the securing point** on the ship: `dx`, `dy`, `dz`. A rod from a port-side corner down to a deck point further outboard has `dy > 0` and `dz < 0`.
- Load directions are named, not signed: `toPort`, `toStarboard`, `toFore`, `toAft`. Wind is named by where it comes from: wind **from** port acts toward starboard (−Y).
- Force vectors in results use the same axes, in kN. A component that is not part of a force is omitted; a component that is part of it may be 0.
- Vertical axial forces in fittings and corner posts (`axialForce`) are **compression positive, lifting negative**.

## Addressing: bay, row, tier, cell, corner

The format follows the usual stowage-plan addressing.

```
bays[]                         one entry per bay: bayNo, position, row layout
stacksOnDeck[] / stacksInHold[]
  stack                        one row of one bay: bayNo, rowNo, tcg, bottomZ
    slots[]                    tiers, from bottom to top: tierNo
      cells[]                  the containers of the tier: one 40 ft, or two 20 ft
        twistlocks[]           fittings under the container, by bottom corner
        lashings[]             rods attached to the container, by corner
```

- **Bay** (`bayNo`): as in the stowage plan, for example `"42"`. Each bay is listed once in `bays` with its longitudinal centre for deck and hold stacks.
- **Row** (`rowNo`): as in the stowage plan, for example `"00"`, `"01"`, `"02"`. A stack is one row of one bay. The bay's `deckRows` and `holdRows` list every row position from port to starboard, occupied or empty, because an empty row next to a stack changes the wind on it.
- **Tier**: `slots` are ordered from bottom to top. `tierNo` is the stowage-plan label (`"82"`, `"84"`, ...) and is not an index. Results that need an index use `tierIndex`, zero-based from the bottom.
- **Cell**: one container. `cellPos` is the caller's stable identifier of the cell, for example `"420282"`. `longarFlag` says where the container stands in the bay: `1` fore 20 ft position, `2` aft 20 ft position, `0` or `3` the whole 40 ft slot.
- **Corner**: three letters, fore/aft, port/starboard, top/bottom: `FPT`, `FPB`, `FST`, `FSB`, `APT`, `APB`, `AST`, `ASB`. Twistlocks sit under bottom corners; rods attach to any corner.
- **Equipment** is described once in `equipment`, under ids you choose (`"ROD25"`, `"SAT"`), and referenced from cells by id.

## From request to response

1. The caller builds a request: the vessel and loading condition, the bays, the stacks with their containers and securing equipment, the classification society (`target`), the calculation to use (`calculation`) and the class options.
2. The calculation checks the request against the [request schema](../schema/lashing-request-1.1.schema.json) and its own rules. If the request cannot be calculated at all, the response has `status: "failed"`, at least one error, and no result.
3. The calculation determines the accelerations from the class rules, runs every load case of the class (or the ones listed in `calculation.loadCaseIds`), and compares each force with its permissible value.
4. The response reports, for every container, face and load case, the **checks**: what was checked (`item`), the force (`value`), the permissible value (`allowable`), their ratio (`percent`) and the verdict (`status`). It also reports which load cases were evaluated (`loadCombinationCoverage`), which calculation produced it (`provenance`), and any warnings and errors.

A stack that cannot be calculated fails alone: it is left out of the result with an error naming it, the other stacks are calculated, and the response has `status: "partial"`. No zero or substitute value stands in for a result that was not calculated.

## Output modes: simple, detail, compact

The request's `outputOptions.mode` chooses what the response contains. The response repeats the mode it produced in `outputMode`.

| Mode | The response contains |
|---|---|
| `simple` | `simple`: every check, per stack, container, face and load case, with the evidence for each value (allowable basis and reference, rule edition, force vectors). The same layout for every class. |
| `detail` | `detail`: how the result was obtained: ship motion, accelerations per tier, container geometry, and the forces per container and load case. Partly class-specific. |
| `both` | `simple` and `detail`. |
| `compact` | `simple` with the same paths, but each check reduced to its identity fields and numbers. For clients that store many results. |

Which modes a class supports is on the class pages. A calculation that does not support a requested mode refuses the request; it never answers in another mode.

## Status, warnings and errors

A response has three separate kinds of outcome:

- **`status`** is the engineering outcome:
  - `success`: every requested result is published;
  - `partial`: some results are published, and the errors say which are missing;
  - `failed`: no result is published; the response carries errors, provenance and `operationOutcome` only.
- **`warnings` and `errors`** are lists of issues. Each has a stable `code` (capital letters and underscores), a `message` for a person, usually a `path` into the request (`$.stacksOnDeck[0].slots[1]`, or `null`) and a `severity`. A warning never removes a result; an error does. The codes are listed on the class pages where they are class-specific.
- **`operationOutcome`** is how the operation itself ended, as a program would report it: `phase` and an `exitCode` with its name; the values are listed on [Operation outcome](response/operation-outcome.md).

Each check has its own `status` too: `pass`, `fail`, `review` or `notEvaluated`. A `fail` check does not make the response `failed`: the calculation succeeded and found an overstressed item.

When the operation ends before a response exists (the request cannot be read, is rejected before the calculation, the input or output fails, or the caller cancels), the program writes an [operation error](response/operation-error.md) instead: `status`, `errors`, `warnings` and `operationOutcome` only.

## Containers whose mass is not known

`cell.weight` may be `0`. It marks a container that is in the stack but whose mass is not known, for example a planning placeholder.

- The caller sends such a container in its place with weight `0`. It does not invent a weight, and it does not leave out a container that has containers on it: the containers above would otherwise be calculated one tier lower, and the wind shielding of their neighbours would change.
- A container of weight `0` with nothing on it may be left out; the caller then reports that it did.
- The calculation never substitutes a weight and never drops the cell. When it cannot take a container of weight `0`, the request fails with an error at that cell's `weight` path. The class pages say where this applies.

## Common format and class-specific parts

Most of the format is common: every class reads it in the same way. Some parts are class-specific: they exist for one class, or a class reads a common field in its own way. The tables below give the overview; the class pages give the details.

"Common" means every class reads the element in the same way. "Class-specific" means the element exists for one class only. A note in a class column means that class reads a common element in its own way.

**Request**

| Element | Scope | ABS | BV | DNVGL |
|---|---|---|---|---|
| `schemaVersion`, `requestId`, `sessionId`, `hatchNumber` | common | | | |
| `target` | common | `ABS` | `BV` | `DNVGL` |
| `outputOptions.mode` | common | | | |
| `calculation.solver`, `calculation.acceleration` | common | own acceleration method | own acceleration method | own acceleration method |
| `calculation.loadCaseIds` | common field, class-specific ids | ABS ids | BV ids | DNVGL ids |
| `units` | common | | | |
| `vessel` | common | reads its own subset | reads its own subset | reads its own subset |
| `vessel.dnvgl` | DNVGL | — | — | bilge keel area |
| `loading` | common | | | |
| `equipment` | common | | some values not used | |
| `bays` (position, `deckRows`) | common; row layout class-specific | | | `deckRows` required |
| `stacksOnDeck`, `stacksInHold` | common | hold stacks in cell guides, closed form | hold stacks in cell guides, closed form | hold stacks in cell guides, closed form |
| `cell.windExposure` | common | rules pressure when `force` is 0 | rules pressure when `force` is 0; uses `percentFore`/`percentAft` | used with `windInputMode: explicitPerContainer` |
| `cell.weight` = 0 | common rule | refused on deck | refused | refused |
| `classOptions.ruleEdition` | common field, class-specific values | ABS editions | BV editions | DNVGL editions |
| `classOptions.permissibleForces` | common | rules values always used | used | rules values always used |
| `classOptions.abs` | ABS | yes | — | — |
| `classOptions.bv` | BV | — | yes | — |
| `classOptions.dnvgl` | DNVGL | — | — | yes |
| `extensions` | open | | | |

**Response**

| Element | Scope | ABS | BV | DNVGL |
|---|---|---|---|---|
| `schemaVersion`, `requestId`, `sessionId`, `status`, `target`, `ruleEdition`, `outputMode`, `elapsedMs` | common | | | |
| `warnings`, `errors` | common envelope, class-specific codes | ABS codes | BV codes | DNVGL codes |
| `provenance` | common | | | adds `dnvglRoute` and wind fields |
| `loadCombinationCoverage` | common | | | reports LC2 as unavailable |
| `operationOutcome` | common | | | |
| `simple` | common layout | | | |
| `simple` load case ids, `item` values | common field, class-specific values | ABS ids and items | BV ids and items | DNVGL ids and items |
| check `rodIdentity`, `sourceChannel` | DNVGL | — | — | lashing end envelope |
| `detail.shipMotion`, `detail.stacks` | common frame, class-specific content | | | |
| `detail.holdStacks` | ABS | hold stacks in cell guides | — | — |
| `extensions` | open | | | |

## Versioning

The format uses [semantic versioning](https://semver.org/): MAJOR.MINOR.PATCH.

- The current version is **1.1.0**. Requests and responses carry it in `schemaVersion`; the response also carries it in `provenance.standardVersion`.
- Future changes are listed in the [CHANGELOG](../CHANGELOG.md).
