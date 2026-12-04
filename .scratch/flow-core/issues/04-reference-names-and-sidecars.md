# 04: Reference names and sidecars

**What to build:** A tagged original shows its other forms — different file types and derivations — under `t/<tag>/sidecars/`, so the photographer can see everything belonging to one photograph without those forms inheriting the original's Tag.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming)

**Status:** done

- [x] The three parsers run in order: Normalized, Indexed, then Irregular as the fallback.
- [x] The Normalized parser requires `YYYY-MM-DD` with two-digit month and day, accepts optional collection letters, and produces a Reference name of `<prefix>-<frame>`.
- [x] Single-digit month or day does not match the Normalized parser and falls through to the next parser.
- [x] The Indexed parser accepts leading letters and digit groups with optional `-`/`_` separators; Irregular uses the whole basename.
- [x] Extensions are everything after the first dot in the basename, so `a.jpg.tif` parses correctly.
- [x] Reference path is the parent directory joined with the Reference name; relationships never cross directories.
- [x] A `sidecars/` directory is created under a tag directory when at least one related form is not already displayed there, and contains only those related forms.
- [x] Sidecars are Images in the repository; metadata files are never sidecars.
- [x] Tags bind to individual Images: tagging an original does not tag its sidecars, and tagging a sidecar removes it from `sidecars/` for that Tag.
- [x] Reference-name collision detection is available for `doctor` to report later.
- [x] Table-driven tests cover all three parsers, the two-digit date rule, collection letters, multi-part extensions, and sidecar membership.

## Comments

- Built over the range `main..feat-04-reference-names-and-sidecars`: the Normalized, Indexed, and Irregular reference-name parsers, Reference paths, sidecar membership, and indexed collision detection in `src/flow/filenames.py`; `sidecars/` rendering under each tag directory in `src/flow/view.py`; table-driven cases in `tests/test_filenames.py` and sidecar view cases in `tests/test_view.py`.
- Review follow-up: followed photofs's indexed word boundary, accepted multi-letter collection letters, backed collision detection with `parse(filename)`, passed derived sidecars into the renderer, and made discovery match the final dot-separated extension so multi-part names display while keeping their reference names.
