# Changelog

This format follows [semantic versioning](https://semver.org/).

## Unreleased

- ABS page: the page now states what the ABS calculation reads and answers. Roll centre order (`vessel.rollCenter` first), lashing bridges by `supportElevation` with `stiffness` in Condition B, values ABS refuses, rod stiffness EA / L, wind in Condition A only, the defaults (`cgRatio` 0.45, output mode `simple`), the result and detail fields, and every code ABS gives.
- ABS detail: a load case's `wind` is the wind name, as in `simple`; the wind load is `windLoad`. The ABS sample is updated.
- Detail `results.twistlockVertical` is lifting positive. The page and the detail example said compression positive, and the ABS sample had been written with that sign. The sign is now stated, and the sample and example are corrected; `simple` is unchanged.

## 1.1.0 — 2026-12-11

First public release.
