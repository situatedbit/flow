# Keep photofs's data model, not its storage or FUSE layer

Flow ports [photofs](https://github.com/situatedbit/photofs) (Ruby, MySQL, FUSE) to Python. We keep the parts that define the user's data — flat tags with many-to-many image membership, the three reference-name parsers, reference-path sidecars, and the dated filename convention — and replace the parts that imposed dependencies: MySQL becomes `.flow/tags.json`, and the FUSE-rendered tree becomes native symlinks rebuilt by the CLI. The alternative, a line-for-line port, would have carried a database and a mount requirement into a tool whose point is portability.

## Consequences

- Photofs's `/o` mirror, `tags-applied` view, and co-tag permutation directories are deliberately not rendered; they only existed because FUSE made interactive queries cheap.
- Behaviour that depended on FUSE callbacks (delete = untag, move into a tag directory = tag) is replaced by CLI commands (see ADR 0001).
- `photo_flow`'s rename/index semantics are the reference for the naming commands.
- License lineage is unresolved: photofs is GPL-3.0-or-later, `photo_flow` is GPL-3.0, and flow currently ships under MIT. This must be settled before publishing.
