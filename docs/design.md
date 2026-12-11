# Flow — design draft

Status: approved. Implementation not started.

## Provenance

Flow is a Python port of [photofs](https://github.com/situatedbit/photofs) (`situatedbit/photofs`, gem 0.6.1, commit `c90858b`). It also draws on the local `~/src/photo_flow` tool for the rename/index behaviour and the processing commands.

Kept from photofs:

- the flat tag model and many-to-many image membership;
- the reference-name parsers and the reference-path definition of sidecars;
- the `YYYY-MM-DD-...` naming convention and the `frame`/`notes` filename shape;
- the derived-view vocabulary (`t/`, `recent/`, `sidecars/`).

Deliberately replaced:

- MySQL with `.flow/tags.json`;
- FUSE with native symlinks, so the view is read-only and rebuilt only by `flow sync` (ADR 0001);
- the `/o` mirror and `tags-applied` view, which only paid for themselves in FUSE;
- co-tag permutation directories; v1 renders single-level tag directories.

### License lineage

photofs is GPL-3.0-or-later and `photo_flow` is GPL-3.0. Flow currently ships under MIT (`LICENSE`). A faithful port of GPL-licensed code is likely a derivative work, so this is unresolved: settle it before publishing flow, most likely by relicensing flow to GPL-3.0-or-later.

## First build scope

In scope: the tagging system, the derived view, and the naming commands that feed it.

- `init`, `tag`, `untag`, `tags`, `tag --rename`, `tag --delete`
- `rename` (normalize and index actions)
- `sync`, `prune`, `doctor`
- repository discovery and failure behaviour

Deferred: `reference`, `suffix`, `scale`, `montage`, `print`, `grid`, `flipbook`, `order`, `reverse-scans`, and the current `prune` script.

## Repository layout

```
<repository>/
├── .flow/
│   ├── config.json
│   ├── tags.json
│   └── view/            # default view root (derived)
└── …images and directories…
```

`.flow/` is the repository marker. Nothing in `.flow/` is an image source.

## Repository discovery

1. `--repo PATH` if given.
2. Otherwise walk up from the working directory:
   - a directory containing `.flow/` is the repository;
   - a file named `.flow-view` is an external view pointer; read it and use the repository it names.
3. Otherwise fail:

```
Not in image repository. Create one with flow init.
```

Exit code 1. `flow init`, `flow help`, and `flow --version` are exempt.

External view roots get a `.flow-view` file:

```json
{ "repository": "/absolute/path/to/repository" }
```

## `.flow/config.json`

```json
{
  "version": 1,
  "view": ".flow/view",
  "recent_tag_count": 15,
  "extensions": [
    "cr2", "gif", "heic", "jpg", "jpeg",
    "png", "psd", "raf", "tiff", "tif", "xcf", "webp"
  ]
}
```

- `view`: view root. Relative paths resolve against the repository root; absolute paths are allowed. Must not equal the repository root or contain it.
- `recent_tag_count`: number of recently applied tags under `recent/`.
- `extensions`: the image extensions discovery picks up, matched case-insensitively, without leading dots. `flow init` writes the default list shown above; editing the list changes what counts as an image.

## `.flow/tags.json`

```json
{
  "version": 1,
  "tags": {
    "abstract": {
      "applied_at": null,
      "images": []
    },
    "trees-maple": {
      "applied_at": "2026-11-12T14:03:11Z",
      "images": [
        "2026-10-02-2343-some-note.jpg",
        "trips/2026/2026-10-02-2343.jpg"
      ]
    }
  }
}
```

- Image entries are repository-relative paths with `/` separators, sorted.
- `applied_at` is set when a tag gains a *new* image binding. Re-applying a tag an image already has does not change it. UTC, ISO 8601.
- Empty tags are allowed and persist until `tag --delete`.
- `tags.json` is CLI-owned; hand-editing is not a supported workflow, though `doctor` reports inconsistencies if it happens.
- A tag rename preserves its images and `applied_at`.

## Tag names

Canonical name is the identity:

1. Trim whitespace.
2. Lowercase.
3. Convert whitespace and underscores to hyphens.
4. Collapse repeated hyphens.
5. Reject empty names, `.`, `..`, `/`, `\`, NUL, control characters, and leading or trailing hyphens.
6. Reject any remaining character outside `[a-z0-9-]`.

`Trees Maple`, `trees_maple`, and `trees-maple` are the same tag. Creating one implicitly is normal.

## Image identity and naming convention

An image is identified by its repository-relative real path. Any argument path is resolved with `realpath`; if the resolved path is inside the repository, the image is the resolved path. This allows tagging through links in the derived view.

Discovery matches the final dot-separated extension against the `extensions` list from `.flow/config.json`, case-insensitively. A multi-part name therefore matches on its last extension: `a.foo.jpg` is discovered because `jpg` is configured. Files whose extension is not in the list are not discovered, cannot be newly tagged, and are not treated as sidecars. An image that was already tagged remains tagged and keeps its view link when its extension is later removed from the list.

Hidden files and directories are skipped, as are `.flow/` and the view root when inside the repository.

The three PhotoFS/photo_flow parsers are retained, in order:

| Parser | Example | Reference name |
| --- | --- | --- |
| Normalized | `2019-07-04a-001-scan-2400dpi.tiff.jpg` | `2019-07-04a-001` |
| Indexed | `IMG_1234.jpg` | `1234` |
| Irregular (fallback) | `diane-arbus-03-medium.webp` | `diane-arbus-03-medium` |

- For reference names, the extension is everything after the first dot in the basename, so `a.jpg.tif` has extension `.jpg.tif`. This means `a.foo.jpg` and `a.jpg` share the reference name `a`, even though discovery matches them by their final extensions.
- The Normalized parser requires `YYYY-MM-DD`; month and day are always two digits. One or more collection letters may follow the date to distinguish collections sharing a date, such as separate rolls of film. Single-digit dates fall through to the next parser.
- A reference name identifies one photograph conceptually; its several forms share it. File type is carried by the extension, and the note section distinguishes derivations. A note never changes the reference name.
- Reference path = parent directory + reference name.
- Related images must share a directory.
- Indexed-parser collisions are accepted silently; `doctor` reports them.

## Sidecars

Two images in the same directory are sidecars when their reference paths are equal: they are forms of the same photograph. A sidecar must itself be an image in the repository. Metadata files (XMP, JSON, DOP) are not sidecars.

Tags bind to individual images, never to reference paths. An untagged sidecar appears only under `<tag>/sidecars/`; it never inherits the original's tag.

## Derived view

```
<view root>/
├── t/
│   └── <tag>/
│       ├── <image link>
│       └── sidecars/
│           └── <image link>
├── recent/
│   └── <tag>/           # same shape as t/<tag>
└── .flow-view           # only when the view root is outside the repository
```

- Only single-level tag directories: no co-tag intersections, no `tags-applied`, no `/o` mirror, no `stats` files.
- Only `flow sync` writes the view. Commands that edit the tag model leave it untouched.
- Empty tags appear under `t/` as empty directories.
- `recent/` contains the `recent_tag_count` tags with the newest non-null `applied_at`, newest first. Tags never applied do not appear.
- Links point at absolute real paths of the original images.
- Links are named by basename. When several displayed images in one directory share a basename, each is named by its repository-relative path with `/` replaced by `-`, extension preserved. Root-level images naturally keep their basename. Ties after that get `-2`, `-3`, … in sorted path order.

Examples of collision naming:

```
photo.jpg            (repository root)
a/photo.jpg      →   a-photo.jpg
b/photo.jpg      →   b-photo.jpg
```

## Command synopses

```
flow [--repo PATH] init [PATH]
flow [--repo PATH] tag NAME PATH...
flow [--repo PATH] untag NAME PATH...
flow [--repo PATH] tag --rename OLD NEW
flow [--repo PATH] tag --delete NAME
flow [--repo PATH] tags
flow [--repo PATH] rename [-d|--dry-run] [-o|--omit-prefix] [--index] [PREFIX_PATH] PATH...
flow [--repo PATH] sync
flow [--repo PATH] prune [PATH]
flow [--repo PATH] doctor
flow help | --help | --version
```

## Command behaviour

- **`tag` / `untag`**: resolve every argument to a real path inside the repository; all-or-nothing. Create tags implicitly. They change only the tag store; run `flow sync` to update the view.
- **`tag --rename OLD NEW` / `tag --delete NAME`**: canonicalize the supplied name or names before acting. Rename moves the Tag's memberships and preserves `applied_at`; it fails when OLD is absent or NEW exists. Delete removes the Tag and all its memberships; it fails when the Tag is absent. Both change only the tag store; run `flow sync` to update the view.
- **`tags`**: list canonical name and image count, sorted, as `name<TAB>count`. `--json` for machine output.
- **`sync`**: rebuild/repair the view from `tags.json`. Removes tag directories whose tag is absent from `tags.json`, removes stale and dangling links, restores the external pointer, and reports missing images. Never edits `tags.json`.
- **`prune [PATH]`**: remove bindings whose images no longer exist, optionally limited to a path prefix. Never deletes tags. Changes only the tag store; run `flow sync` afterwards.
- **`doctor`**: read-only. Reports missing images, dangling links, tag directories not in `tags.json`, reference-name collisions, and duplicate canonical tags in `tags.json`. Ends with the command that would fix each finding.
- **`rename`**: tag-agnostic; does not touch `tags.json` or the view. Accepts real files only; a derived-view link is rejected because renaming through a link is ambiguous. Prefix comes from the parent directory (or an explicit prefix path) and must be `YYYY-MM-DD` with two-digit month and day, optionally followed by collection letters. `normalize` is the default action; `--index` prepends a zero-padded index and sanitizes the name. Lowercases the result. Refuses the whole batch if any target exists. Prints `mv` commands with `--dry-run`.

## ADRs

- [`0001`](adr/0001-derived-view-is-read-only.md) — the derived view is read-only and disposable.
- [`0002`](adr/0002-absolute-links-and-external-view-root.md) — absolute link targets, configurable view root, `.flow-view` pointer.
- [`0003`](adr/0003-rename-is-tag-agnostic.md) — rename does not touch tags or the view; normalize before tagging.
- [`0004`](adr/0004-json-store-not-database.md) — tags live in `tags.json`; no database.
- [`0005`](adr/0005-port-photofs-data-model-not-storage.md) — keep photofs's data model, not its storage or FUSE layer; license lineage unresolved.
