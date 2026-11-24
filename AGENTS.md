## Agent skills

### Issue tracker

Issues and specs live as Markdown files under `.scratch/`. See `docs/agents/issue-tracker.md`.

### Triage labels

The default five triage role strings. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context: `GLOSSARY.md` and `docs/adr/` at the repo root. See `docs/agents/domain.md`.

## Upstream

Flow is a Python port of [photofs](https://github.com/situatedbit/photofs) (Ruby/MySQL/FUSE). It keeps photofs's tag model, reference-name parsers, and directory conventions, and replaces MySQL with JSON and FUSE with native symlinks. See `docs/design.md` (Provenance) before changing naming or tag semantics. License lineage is unresolved: photofs is GPL-3.0-or-later, `photo_flow` is GPL-3.0, and flow is currently MIT.
