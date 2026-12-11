# 08: Full sync

**What to build:** The photographer can repair the entire Derived view with one command after deleting links, editing config, moving the view, or removing Tags from the store, and see which images are missing without losing tag data.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming), 04 (Reference names and sidecars), 05 (Recent view), 07 (External View root)

**Status:** done

- [x] `flow sync` makes the Derived view match the tag store and config: all `t/` and `recent/` directories, links, `sidecars/`, and naming are correct.
- [x] Tag directories whose Tag is absent from the store are removed.
- [x] Tag directories left behind by a rename or delete, and links left behind by a prune, are reconciled on the next sync.
- [x] Dangling links are deleted and links with incorrect targets are repaired.
- [x] A missing or stale `.flow-view` pointer at an external View root is restored.
- [x] Missing image files are reported, but memberships are never removed and the tag store is never edited.
- [x] Sync is idempotent: a second run changes nothing and reports no repairs.
- [x] Tests cover deletion and restoration of links, removal of retired Tag directories, reconciliation after model edits, pointer restoration, missing-image reporting, and the no-edit guarantee.

## Comments

- Built over the range `main..feat-08-full-sync`: `render_view` now returns a `ViewReport` of repairs and missing images, and `flow sync` prints repairs to stdout and `Missing image:` warnings to stderr. Missing images are excluded from the desired link set, so sync deletes their dangling links instead of recreating them, and they do not take part in collision naming. An image that is already tagged keeps its link when its extension is later removed from the config list; `docs/design.md` records that rule. Coverage in `tests/test_sync.py` for deleted, moved, and incorrect links; retired and stray Tag directories; rename reconciliation; links left by a model edit; missing or stale external pointers; missing-image reporting with the tag store byte-for-byte unchanged; never linking a missing image; retained links after an extension change; and idempotency.
