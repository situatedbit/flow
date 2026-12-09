# 08: Full sync

**What to build:** The photographer can repair the entire Derived view with one command after deleting links, editing config, moving the view, or removing Tags from the store, and see which images are missing without losing tag data.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming), 04 (Reference names and sidecars), 05 (Recent view), 07 (External View root)

**Status:** ready-for-agent

- [ ] `flow sync` makes the Derived view match the tag store and config: all `t/` and `recent/` directories, links, `sidecars/`, and naming are correct.
- [ ] Tag directories whose Tag is absent from the store are removed.
- [ ] Tag directories left behind by a rename or delete, and links left behind by a prune, are reconciled on the next sync.
- [ ] Dangling links are deleted and links with incorrect targets are repaired.
- [ ] A missing or stale `.flow-view` pointer at an external View root is restored.
- [ ] Missing image files are reported, but memberships are never removed and the tag store is never edited.
- [ ] Sync is idempotent: a second run changes nothing and reports no repairs.
- [ ] Tests cover deletion and restoration of links, removal of retired Tag directories, reconciliation after model edits, pointer restoration, missing-image reporting, and the no-edit guarantee.
