# 06: Tag lifecycle

**What to build:** The photographer can rename or delete a Tag without hand-editing JSON, so the vocabulary can evolve. These commands change only the tag store; `flow sync` updates the Derived view.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming), 05 (Recent view)

**Status:** done

- [x] `flow tag --rename OLD NEW` moves all image memberships and preserves `applied_at`.
- [x] Renaming fails when OLD does not exist or NEW already exists, leaving the store unchanged.
- [x] `flow tag --delete NAME` removes the Tag and all its memberships; it fails when the Tag does not exist.
- [x] Both commands canonicalize their tag-name arguments before acting.
- [x] Both commands change only the tag store; the Derived view is left untouched and updated by `flow sync`.
- [x] Empty Tags remain valid after lifecycle operations.
- [x] Tests cover rename, rename refusals, delete, the untouched view, the view after a later sync, and preservation of recency.

## Comments

- Built over the range `main..feat-06-tag-lifecycle`: `TagStore.rename` and `TagStore.delete` in `src/flow/tagstore.py`, lifecycle command modes and canonicalization in `src/flow/cli.py`, and coverage in `tests/test_tag_lifecycle.py`.
- Review follow-up: kept lifecycle commands store-only, removing the targeted view edits. `flow sync` is now the only command that writes the view; `spec.md`, `docs/design.md`, and the remaining view-related tickets were updated to match.
