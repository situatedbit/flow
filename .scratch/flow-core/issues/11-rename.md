# 11: Rename filenames

**What to build:** Before tagging, the photographer can normalize existing filenames against a dated Prefix, or prepend an ordering index to arbitrary names, with a dry run and no risk of overwriting a file. Rename never touches tags or the view.

**Blocked by:** 04 (Reference names and sidecars)

**Status:** ready-for-agent

- [ ] `flow rename PATH...` normalizes files using the parent directory's Prefix by default, or an explicit prefix path when supplied.
- [ ] The Prefix must be `YYYY-MM-DD` with two-digit month and day, optionally followed by a collection letter; an invalid Prefix aborts the batch.
- [ ] The default `normalize` action produces `<prefix>-<frame><notes><ext>`, lowercased.
- [ ] `--index` produces `<prefix>-<padded index>-<sanitized note><ext>`, with padding based on the batch size and the documented sanitization rules.
- [ ] `--omit-prefix` removes the Prefix from the result.
- [ ] `--dry-run` prints the `mv` commands without renaming anything.
- [ ] If any target exists, the whole batch is refused and no file is renamed.
- [ ] Rename accepts real files only; Derived-view links are rejected.
- [ ] Rename is tag-agnostic: it never changes the tag store or the Derived view.
- [ ] Tests cover normalize, index, omit-prefix, dry-run, invalid Prefix, collision refusal, view-link rejection, and tag-agnostic behaviour.
