# Changelog

This format follows [semantic versioning](https://semver.org/).

## Unreleased

- ABS page: the page now states what the ABS calculation reads and answers. Roll centre order (`vessel.rollCenter` first), lashing bridges by `supportElevation` with `stiffness` in Condition B, values ABS refuses, rod stiffness EA / L, wind in Condition A only, the defaults (`cgRatio` 0.45, output mode `simple`), the result and detail fields, and every code ABS gives.
- `loading.cb`, the block coefficient of the loading condition, is a new optional field. ABS requires it for the pitch period (6/3.5.2(b)) and no longer reads `vessel.cb`, which keeps its approved-plan meaning. The ABS sample requests carry it.
- `longarFlag` is `1`, `2` or `3`; `0` is no longer a whole-slot value. The schema restricts it.
- Rods: the vector is the rod; `angle` + `totalLength` + `style` is read only by DNVGL, when there is no vector. ABS calculates a rod at its vector's length and reports a `totalLength` more than 1 mm off as not used.
- ABS: a container's bay must be in `bays` with its `lcg` (`ABS_CELL_BAY_NOT_DEFINED`); a stack with on-deck `cellGuides` is not calculated (`CELL_GUIDE_NOT_MODELLED`, `CELL_GUIDE_HEIGHT_UNKNOWN`); `inputIndex` counts per cell; a response with no stack calculated is `failed` without a result; paths point into the request; coverage lists what was calculated; values ABS does not use are named; `provenance.licenseMode` is shown.
- ABS detail: a load case's `wind` is the wind name, as in `simple`; the wind load is `windLoad`. The ABS sample is updated.
- Detail `results.twistlockVertical` is lifting positive. The page and the detail example said compression positive, and the ABS sample had been written with that sign. The sign is now stated, and the sample and example are corrected; `simple` is unchanged.

## 1.1.0 — 2026-12-11

First public release.
