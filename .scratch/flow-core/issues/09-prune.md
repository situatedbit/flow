# 09: Prune missing images

**What to build:** The photographer can clean up memberships whose image files no longer exist, either across the whole repository or within one directory subtree, without losing Tag vocabulary.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming), 05 (Recent view)

**Status:** ready-for-agent

- [ ] `flow prune` removes memberships whose image files are missing across the whole repository.
- [ ] `flow prune [PATH]` limits removal to repository-relative paths under that prefix.
- [ ] Pruning never deletes a Tag, even when its last membership is removed.
- [ ] The tag store is written atomically; the Derived view is left untouched and updated by `flow sync`.
- [ ] A prune with nothing to remove succeeds without changing the store.
- [ ] Tests cover whole-repository pruning, scoped pruning, Tag retention, and the view staying stale until sync.
