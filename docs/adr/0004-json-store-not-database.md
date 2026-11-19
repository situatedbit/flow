# Tags are stored in JSON, not a database

PhotoFS required MySQL, which made the repository hard to move and bootstrap. Flow stores the tag model in `.flow/tags.json` and treats the images themselves as the source of truth for what exists. This keeps the repository portable and dependency-free at the cost of whole-file rewrites, no concurrent writers, and no query layer.

## Consequences

- Flow is single-writer; running two mutating commands at once is unsupported.
- `tags.json` must be small enough to rewrite atomically; the target scale is tens of thousands of images.
- Repository backup is just copying the directory tree.
- Hand-editing is possible but unsupported; `flow doctor` reports inconsistencies.
