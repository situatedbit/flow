# 04: Reference names and sidecars

**What to build:** A tagged original shows its other forms — different file types and derivations — under `t/<tag>/sidecars/`, so the photographer can see everything belonging to one photograph without those forms inheriting the original's Tag.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming)

**Status:** ready-for-agent

- [ ] The three parsers run in order: Normalized, Indexed, then Irregular as the fallback.
- [ ] The Normalized parser requires `YYYY-MM-DD` with two-digit month and day, accepts an optional collection letter, and produces a Reference name of `<prefix>-<frame>`.
- [ ] Single-digit month or day does not match the Normalized parser and falls through to the next parser.
- [ ] The Indexed parser accepts leading letters and digit groups with optional `-`/`_` separators; Irregular uses the whole basename.
- [ ] Extensions are everything after the first dot in the basename, so `a.jpg.tif` parses correctly.
- [ ] Reference path is the parent directory joined with the Reference name; relationships never cross directories.
- [ ] A `sidecars/` directory is created under a tag directory when at least one related form is not already displayed there, and contains only those related forms.
- [ ] Sidecars are Images in the repository; metadata files are never sidecars.
- [ ] Tags bind to individual Images: tagging an original does not tag its sidecars, and tagging a sidecar removes it from `sidecars/` for that Tag.
- [ ] Reference-name collision detection is available for `doctor` to report later.
- [ ] Table-driven tests cover all three parsers, the two-digit date rule, collection letters, multi-part extensions, and sidecar membership.
