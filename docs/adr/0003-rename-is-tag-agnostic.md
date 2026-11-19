# Rename is tag-agnostic

Filenames are normalized before tags are applied, so rename does not need to know about the tag model. It renames files on disk and nothing else: `tags.json` and the derived view are untouched. If a tagged file is renamed anyway, its binding points at the old path, which `flow sync` and `flow doctor` report and `flow prune` clears.

## Consequences

- The workflow rule is "normalize first, then tag"; nothing enforces it.
- Rename can be used on untracked files and files outside any tag.
- Renaming a tagged file requires `prune` (and re-tagging) rather than being silently repaired.
