# Flow core: tagging, derived view, and naming

Status: ready-for-agent

## Problem Statement

The photographer has a directory tree of images and a creative process built on tags, but existing photo managers either hide the library inside a proprietary database, require a mount or daemon, or make the tag structure inaccessible to ordinary filesystem tools. PhotoFS solved this with a Ruby/MySQL/FUSE tool, but its dependencies make the repository hard to move, back up, or use on a machine without MySQL and FUSE. The photographer needs a portable image repository whose tags and groupings can be read by any tool that reads a filesystem, with minimal setup.

## Solution

Flow is a command-line tool that manages an image repository. Images stay where they are. Tags and their image memberships live in a small JSON file inside the repository. Commands that edit that model change only the tag store; `flow sync` repairs a derived view: a tree of native, absolute symlinks under `t/` and `recent/` that presents images by tag, with sidecars grouped beneath each tagged image. The view is read-only and disposable; the CLI is the only way to change tags. Specs and tickets for this work live under `.scratch/flow-core/`.

## User Stories

### Repository and configuration

1. As a photographer, I want `flow init` to create the repository marker and metadata directory, so that any directory of images can become an Image repository.
2. As a photographer, I want `flow init` to write a default config and an empty tag store, so that I can start tagging without editing JSON by hand.
3. As a photographer, I want the Derived view to default to a directory inside the repository, so that it stays out of the way and travels with the repository.
4. As a photographer, I want to configure the View root elsewhere, so that I can render the view into a directory such as `~/photos`.
5. As a photographer, I want an external View root to contain a pointer back to its Image repository, so that flow commands work while I am inside that view.
6. As a photographer, I want flow to find the Image repository by walking up from my working directory, so that I do not have to pass a repository path on every command.
7. As a photographer, I want a `--repo` override, so that I can operate on a repository I am not standing in.
8. As a photographer, I want the nearest ancestor repository to win when repositories are nested, so that commands affect the repository I am working in.
9. As a photographer outside any repository and view, I want a clear error message and a non-zero exit, so that I know to run `flow init`.
10. As a photographer, I want `flow init`, `flow help`, and `flow --version` to work outside a repository, so that I can learn the tool and create the first repository.
11. As a photographer, I want `flow init` to refuse to overwrite an existing repository, so that I cannot destroy configuration or tags accidentally.
12. As a photographer, I want image paths stored relative to the repository root with `/` separators, so that the repository remains portable.
13. As a photographer, I want configuration and tag stores to carry a format version, so that future format changes can be migrated.
14. As a photographer, I want discovery to use the extension list in configuration, so that only files I consider images are tagged, linked, or treated as sidecars.
15. As a photographer, I want extension matching to be case-insensitive, so that `.JPG` and `.jpg` are both discovered.
16. As a photographer, I want hidden files and directories skipped, so that dotfiles and tool directories never become images.
17. As a photographer, I want the metadata directory and the View root skipped during discovery, so that flow never tags its own output.
18. As a photographer, I want files with unlisted extensions ignored, so that XMP, JSON, and other metadata files do not become images or sidecars.
19. As a photographer, I want `recent_tag_count` to be configurable, so that `recent/` shows the number of tags I care about.

### Tagging

20. As a photographer, I want `flow tag NAME PATH` to apply a tag to an image, so that I can organize my library.
21. As a photographer, I want to pass several image paths to one `flow tag` call, so that I can tag a selection in one operation.
22. As a photographer, I want tagging to be all-or-nothing, so that a bad path cannot leave a partial result.
23. As a photographer, I want to pass a symlink from the Derived view as an image path, so that I can tag from inside `t/` or `recent/`.
24. As a photographer, I want flow to resolve paths to their real location inside the repository, so that view links and real paths identify the same Image.
25. As a photographer, I want flow to reject paths outside the repository, so that the tag store cannot reference unrelated files.
26. As a photographer, I want flow to reject paths whose extension is not configured as an image, so that metadata files cannot be tagged.
27. As a photographer, I want tag names canonicalized to lowercase kebab-case, so that `Trees Maple`, `trees_maple`, and `trees-maple` name the same Tag.
28. As a photographer, I want invalid tag names rejected with a clear message, so that no Tag creates an unreadable directory name.
29. As a photographer, I want a Tag created implicitly on first use, so that I do not need a separate create command.
30. As a photographer, I want re-applying an existing Tag to an Image to be a successful no-op, so that repeated tagging is harmless.
31. As a photographer, I want re-applying an existing Tag not to change its recency, so that `recent/` reflects new tagging work rather than repeated commands.
32. As a photographer, I want `flow untag NAME PATH` to remove one or more image memberships, so that I can correct tags.
33. As a photographer, I want untagging to be all-or-nothing, so that a bad path cannot leave a partial result.
34. As a photographer, I want a Tag with no images to persist after untagging, so that I can keep an intended tag vocabulary.
35. As a photographer, I want `flow tag --rename OLD NEW` to move all memberships and preserve recency, so that I can refine my vocabulary without losing work.
36. As a photographer, I want renaming a Tag to fail if the new name already exists, so that two tags are never silently merged by accident.
37. As a photographer, I want `flow tag --delete NAME` to remove an empty or non-empty Tag, so that I can retire vocabulary I no longer use.
38. As a photographer, I want `flow sync` to remove a deleted Tag's directory, so that the Derived view never shows retired vocabulary once I update it.
39. As a photographer, I want `flow tags` to list tag names and image counts sorted by name, so that I can inspect the tag model from a terminal.
40. As a photographer, I want `flow tags --json`, so that scripts can consume the tag inventory.
41. As a photographer, I want empty Tags listed with a count of zero, so that I can see the full vocabulary.
42. As a photographer, I want duplicate path arguments de-duplicated, so that one command cannot create duplicate memberships.

### Derived view

43. As a photographer, I want a `t/<tag>/` directory for every Tag, so that I can browse images by tag with any file manager.
44. As a photographer, I want empty Tags rendered as empty directories, so that the view mirrors the tag vocabulary.
45. As a photographer, I want every image entry to be a symlink whose target is the absolute real path of the original, so that opening it opens the original file and copying the link elsewhere still resolves.
46. As a photographer, I want links named after the image basename, so that filenames stay recognizable.
47. As a photographer, I want duplicate basenames disambiguated by repository-relative path, so that every image in a tag directory has a unique name.
48. As a photographer, I want collision naming to be deterministic, so that rebuilding the view does not shuffle names.
49. As a photographer, I want a `sidecars/` directory inside a tag directory when related images are not themselves tagged, so that I can see derivatives alongside the tagged original.
50. As a photographer, I want a sidecar that is already displayed in the tag directory omitted from `sidecars/`, so that no image appears twice in one directory.
51. As a photographer, I want `recent/<tag>/` for the most recently applied Tags, so that I can jump back into current work.
52. As a photographer, I want `recent/` to show only Tags with a recorded application time, so that unused vocabulary does not crowd it.
53. As a photographer, I want no co-tag intersection directories, so that the view stays small and predictable.
54. As a photographer, I want no `/o` mirror, so that the view does not duplicate my whole directory tree.
55. As a photographer, I want no `tags-applied` view, so that there is one obvious place to browse each Tag.
56. As a photographer, I want no generated `stats` files, so that the view contains only directories and image links.
57. As a photographer, I want deleting a link in the view to be harmless, so that a stray `rm` cannot change my tag model.
58. As a photographer, I want moving a link in the view to be harmless, so that I can experiment without corrupting tags.
59. As a photographer, I want `flow sync` to restore deleted or moved links, so that the view is always recoverable.
60. As a photographer, I want `flow sync` to remove tag directories whose Tag is absent from the tag store, so that retired vocabulary disappears.
61. As a photographer, I want `flow sync` to repair links whose target is wrong, so that a rebuilt view always points at the right originals.
62. As a photographer, I want `flow sync` to report images whose files are missing without editing the tag store, so that I can decide when to forget them.
63. As a photographer, I want `flow sync` to restore the pointer in an external View root, so that commands keep working from inside the view.
64. As an external tool, I want the view to be ordinary directories and symlinks, so that I can read the groupings without flow.

### Image naming, reference names, and sidecars

65. As a photographer, I want the dated naming convention parsed as `YYYY-MM-DD` with two-digit month and day plus optional collection letters, so that the several forms of one photograph share a stable Reference name and separate collections on the same date stay distinct.
66. As a photographer, I want camera-prefixed names parsed by the indexed parser, so that `IMG_1234.jpg` and similar names participate in relationships.
67. As a photographer, I want any other name to fall back to the whole basename, so that ill-formed names remain usable.
68. As a photographer, I want multi-part extensions treated as one extension, so that `a.jpg.tif` parses and displays correctly.
69. As a photographer, I want a Reference name to identify one photograph conceptually and a Reference path to combine it with the parent directory, so that the forms of one photograph are grouped together.
70. As a photographer, I want the note section of a filename to distinguish derivations, so that images sharing a Reference path are treated as sidecars of the same photograph.
71. As a photographer, I want metadata files never treated as sidecars, so that the term keeps its image-only meaning.
72. As a photographer, I want Tags to bind to individual images rather than Reference paths, so that tagging an original cannot silently tag its derivatives.
73. As a photographer, I want ill-formed filenames accepted silently, so that the naming convention is an inference tool, not a validation gate.
74. As a photographer, I want indexed-parser collisions reported by `flow doctor`, so that I can rename ambiguous files when they matter.

### Maintenance

75. As a photographer, I want `flow prune` to remove memberships whose image files no longer exist, so that the tag store reflects reality.
76. As a photographer, I want `flow prune [PATH]` to limit pruning to a path prefix, so that I can clean part of a large repository.
77. As a photographer, I want pruning to leave Tags in place, so that vocabulary decisions remain mine.
78. As a photographer, I want pruning to change only the tag store, so that model edits and view updates stay separate and I can choose when to run `flow sync`.
79. As a photographer, I want `flow doctor` to be read-only, so that diagnosis can never change my data.
80. As a photographer, I want `doctor` to report memberships whose files are missing, so that I know what `prune` would remove.
81. As a photographer, I want `doctor` to report dangling or incorrect view links, so that I know what `sync` would repair.
82. As a photographer, I want `doctor` to report tag directories that are not in the tag store, so that I know what `sync` would remove.
83. As a photographer, I want `doctor` to report Reference-name collisions, so that I know which files are ambiguously related.
84. As a photographer, I want `doctor` to report duplicate canonical Tags in a hand-edited tag store, so that I can repair the file.
85. As a photographer, I want `doctor` to end with the command that fixes each finding, so that I know what to run next.

### Rename

86. As a photographer, I want `flow rename` to normalize filenames against a date Prefix, so that new images adopt the convention before tagging.
87. As a photographer, I want the Prefix taken from the parent directory by default, so that a dated directory names all its images.
88. As a photographer, I want an explicit prefix path, so that I can normalize files held elsewhere.
89. As a photographer, I want an invalid date Prefix to abort the batch, so that names are never half-normalized.
90. As a photographer, I want an `--index` action that prepends a zero-padded index and sanitizes the note, so that arbitrary filenames can be ordered and cleaned.
91. As a photographer, I want `--omit-prefix`, so that I can normalize a name without embedding the date.
92. As a photographer, I want `--dry-run` to print the `mv` commands without renaming, so that I can review a destructive operation.
93. As a photographer, I want rename to refuse the whole batch if any target exists, so that no file is overwritten.
94. As a photographer, I want rename to lowercase and sanitize names according to the index action, so that the result is filesystem-safe.
95. As a photographer, I want rename to reject Derived-view links, so that renaming through a link cannot ambiguously target a symlink instead of an image.
96. As a photographer, I want rename to be tag-agnostic, so that I can normalize before tagging without coupling the two systems.
97. As a photographer, I want rename not to update the tag store or view, so that its behaviour stays predictable; `sync`, `prune`, and `doctor` surface any stale memberships.

## Implementation Decisions

### Modules

Build these deep modules behind the CLI. Each hides its internals; the CLI is the only public interface.

- **Repository discovery**: resolve `--repo`, walk ancestors for `.flow/` or `.flow-view`, and return the repository root, View root, config, and tag store. Raises a single user-facing failure when nothing is found.
- **Config store**: read and write the versioned config, fill defaults, and validate the View root and extension list.
- **Tag store**: load and save the versioned tag file atomically; canonicalize names; apply, remove, rename, and delete tags; maintain `applied_at`.
- **Image locator**: resolve argument paths to repository-relative real paths, accept paths inside the View root, enforce repository containment and configured extensions, and scan the repository for discovery.
- **Naming**: the three reference-name parsers, extension splitting, Reference path, and Reference-name collision detection.
- **View renderer**: compute the desired `t/` and `recent/` tree, the sidecar sets, and deterministic link names; reconcile the filesystem to that desired state; write or restore the external pointer.
- **Rename service**: normalize and index actions, Prefix validation, collision checks, and `mv` execution or dry-run printing.
- **CLI**: argument parsing, command dispatch, human output, and exit codes.

### Data contracts

Config, stored in the repository metadata directory:

```json
{
  "version": 1,
  "view": ".flow/view",
  "recent_tag_count": 15,
  "extensions": ["cr2", "gif", "heic", "jpg", "jpeg", "png", "psd", "raf", "tiff", "tif", "xcf", "webp"]
}
```

- `view` is resolved against the repository root when relative; absolute is allowed; it must not equal the repository root or contain it.
- `extensions` are written without leading dots and matched case-insensitively.
- `flow init` writes this default; it refuses to run when the metadata directory already exists.

Tag store, also in the repository metadata directory:

```json
{
  "version": 1,
  "tags": {
    "trees-maple": {
      "applied_at": "2026-11-12T14:03:11Z",
      "images": ["2026-10-02-2343-some-note.jpg"]
    },
    "abstract": {"applied_at": null, "images": []}
  }
}
```

- Image entries are repository-relative, `/`-separated, and sorted.
- `applied_at` is UTC ISO 8601 and is set only when a Tag gains a new image membership. Re-applying does not change it. Removing memberships does not clear it.
- A Tag rename preserves `images` and `applied_at`. A Tag delete removes the entry.
- Writes are atomic: write a sibling temporary file, then replace the original.
- The file is CLI-owned; hand edits are unsupported but `doctor` detects inconsistent ones.

External View root pointer, a file named `.flow-view` containing:

```json
{"repository": "/absolute/path/to/repository"}
```

### Tag canonicalization

1. Trim surrounding whitespace.
2. Lowercase.
3. Convert whitespace and underscores to hyphens.
4. Collapse repeated hyphens.
5. Reject empty names, `.`, `..`, `/`, `\`, NUL, control characters, leading or trailing hyphens, and any remaining character outside `[a-z0-9-]`.

The canonical name is the Tag's identity.

### Repository discovery and failure

- `--repo PATH` wins when present.
- Otherwise walk from the working directory toward the filesystem root. At each level, a directory containing `.flow/` is the repository; a file named `.flow-view` supplies an external repository path. The nearest hit wins.
- If nothing is found, every repository-dependent command exits 1 and prints exactly: `Not in image repository. Create one with flow init.`
- `init`, `help`, `--help`, and `--version` are exempt.

### Image identity and discovery

- An argument path is resolved with `realpath`. It is valid when the resolved path is inside the repository and its final dot-separated extension is configured. Discovery therefore matches `a.foo.jpg` when `jpg` is configured.
- Discovery scans the repository, skipping hidden files and directories, the metadata directory, and the View root when it is inside the repository.
- Paths stored in the tag store are relative to the repository root.

### Reference names

Parsers are tried in order:

1. **Normalized**: a leading `YYYY-MM-DD` date — month and day always two digits — with optional collection letters, a hyphen, and digits for the frame; the Reference name is `<prefix>-<frame>`.
2. **Indexed**: leading letters followed by digit groups separated by optional `-` or `_`; the Reference name is the digits with separators removed.
3. **Irregular**: the whole basename.

The optional collection letters distinguish collections that share a date, such as separate rolls of film. A Reference name identifies one photograph conceptually. Multiple Images may share it: they are that photograph's forms, distinguished by file type (the extension) and by the note section after the frame. A note never changes the Reference name. Dates with a single-digit month or day do not match the Normalized parser and fall through to the Indexed or Irregular parser.

For a Reference name, the extension is everything after the first dot in the basename, so `a.foo.jpg` and `a.jpg` share the Reference name `a`. Discovery is separate: it matches the final dot-separated extension against the configured list. Reference path = parent directory + Reference name. Sidecars are other discovered images in the same directory with an equal Reference path. Indexed-parser collisions are accepted silently and reported by `doctor`.

### Derived view

- Layout: `t/<tag>/<image link>`, `t/<tag>/sidecars/<image link>`, and the same shape under `recent/<tag>/`.
- A tag directory is created for every Tag, including empty ones.
- `sidecars/` is created only when the tag directory has at least one sidecar, and contains only images not already displayed in that directory.
- `recent/` contains the `recent_tag_count` Tags with the newest non-null `applied_at`, newest first. Tags never applied do not appear.
- Every link is absolute and targets the real path of the original image.
- Link names use the image basename. When two or more displayed images in one directory share a basename, each is named by its repository-relative path with `/` replaced by `-`, extension preserved. Root-level images therefore keep their basename. Remaining ties receive `-2`, `-3`, … in sorted path order.
- The View root is fully derived: `sync` removes tag directories absent from the tag store, repairs links, deletes dangling links, and restores the external pointer.
- The tag store is the source of truth. Commands that edit it (`tag`, `untag`, `tag --rename`, `tag --delete`, and `prune`) do not render the view; run `flow sync` to create or update it. `sync` is the only command that writes the view and the full repair path.

### Command contracts

- `flow init [PATH]`: create the metadata directory, default config, empty tag store, default view root, and external pointer when needed. Refuse if the metadata directory exists.
- `flow tag NAME PATH...`: resolve all paths first; create the Tag if needed; apply to every image; update `applied_at` only if at least one membership is new. It does not render the view; run `flow sync` to update it. All-or-nothing.
- `flow untag NAME PATH...`: resolve all paths; error if the Tag or a membership does not exist; remove memberships. It does not render the view; run `flow sync` to update it. All-or-nothing.
- `flow tag --rename OLD NEW`: canonicalize both; fail if OLD is absent or NEW exists; move the entry and preserve `applied_at`. It does not render the view; run `flow sync` to update it.
- `flow tag --delete NAME`: fail if absent; remove the entry. It does not render the view; run `flow sync` to update it.
- `flow tags [--json]`: print `name<TAB>count`, sorted, or a JSON object keyed by name with counts.
- `flow sync`: render and repair the view; report missing images; never edit the tag store.
- `flow prune [PATH]`: remove memberships for missing images, optionally scoped to a repository-relative path prefix; never remove Tags. It does not render the view; run `flow sync` to update it.
- `flow doctor`: read-only; report missing images, dangling or incorrect links, unexpected tag directories, Reference-name collisions, and duplicate canonical Tags; end with the fixing command for each category.
- `flow rename [-d|--dry-run] [-o|--omit-prefix] [--index] [PREFIX_PATH] PATH...`: operate on real files only, never view links. Prefix comes from the parent directory unless an explicit prefix path is given, and must be `YYYY-MM-DD` with two-digit month and day, optionally followed by collection letters. Normalize builds `<prefix>-<frame><notes><ext>`, lowercased. Index builds `<prefix>-<padded index>-<sanitized note><ext>`. Refuse the whole batch if any target exists. Dry-run prints `mv` commands. Tag-agnostic: never changes the tag store or view.
- Exit code 0 on success, 1 on user error. Errors print to standard error.

### Related ADRs

- ADR 0001: the Derived view is read-only and disposable.
- ADR 0002: absolute link targets and a configurable external View root.
- ADR 0003: rename is tag-agnostic.
- ADR 0004: JSON tag store, not a database.
- ADR 0005: keep photofs's data model, not its storage or FUSE layer.

## Testing Decisions

- **One seam: the CLI.** Tests create a temporary Image repository on disk, invoke the `flow` executable as a subprocess, and assert exit codes, standard error, the resulting config and tag store, and the Derived view's directory shape and symlink targets. Tests must inspect `readlink`/`lstat` results rather than only asserting that a link exists.
- **What makes a good test:** it asserts externally observable behaviour — the filesystem after a command, the JSON contract, exit status, and the user-facing error text. It does not import internal modules to assert private state or call private methods.
- **Pure-function tests:** tag canonicalization, the three reference-name parsers, extension splitting, and collision naming get table-driven unit tests, including the PhotoFS examples, the two-digit date rule (single-digit month/day cases must fall through), and collection-letter cases, because a CLI round-trip would obscure the rule. These do not add an architectural seam.
- **View renderer tests:** until `flow sync` provides the CLI entry point, the renderer is exercised directly; once `sync` lands, its behaviour is covered at the CLI seam.
- **Coverage expectations:** every command contract, every all-or-nothing guarantee, the discovery failure message, view repair/removal, symlink target correctness, rename collision refusal, and `doctor`'s report categories.
- **Prior art:** none. This is the first test suite; it establishes pytest and temporary-directory fixtures as the convention.
- **Isolation:** each test owns its temporary repository and never touches the real home directory. External View roots are tested inside the temporary tree.

## Out of Scope

- The processing and print tools: `reference`, `suffix`, `scale`, `montage`, `print`, `grid`, `flipbook`, `order`, `reverse-scans`, and the existing `prune` script.
- The `/o` mirrored directory tree, the `tags-applied` view, co-tag intersection/permutation directories, and generated `stats` files.
- Direct-manipulation tagging (moving or deleting links changes tags), filesystem watchers, and inbox directories.
- Metadata sidecars such as XMP, DOP, PP3, JSON, or text files.
- Windows support; symlink and path-length behaviour targets macOS and Linux.
- Concurrent writers; the tag store is single-writer.
- A GUI, a server, or a FUSE mount.
- Resolving the license question; it is recorded but not part of this build.
- Migrating an existing PhotoFS MySQL repository.

## Further Notes

- This is a port of [photofs](https://github.com/situatedbit/photofs) (gem 0.6.1, commit `c90858b`). Provenance and the kept/replaced boundary are recorded in `docs/design.md` and ADR 0005.
- The design record is `docs/design.md`; terminology is `GLOSSARY.md`.
- License lineage is unresolved: photofs is GPL-3.0-or-later, `photo_flow` is GPL-3.0, and flow currently ships under MIT. Settle before publishing.
