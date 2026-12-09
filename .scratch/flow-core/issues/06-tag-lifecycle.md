# 06: Tag lifecycle

**What to build:** The photographer can rename or delete a Tag and have the Derived view follow immediately, so the vocabulary can evolve without hand-editing JSON or the filesystem.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming), 05 (Recent view)

**Status:** done

- [x] `flow tag --rename OLD NEW` moves all image memberships and preserves `applied_at`.
- [x] Renaming fails when OLD does not exist or NEW already exists, leaving the store unchanged.
- [x] `flow tag --delete NAME` removes the Tag and all its memberships; it fails when the Tag does not exist.
- [x] Both commands canonicalize their tag-name arguments before acting.
- [x] Renaming updates `t/` and `recent/` immediately; deleting removes the Tag's directories from both.
- [x] Empty Tags remain valid after lifecycle operations.
- [x] Tests cover rename, rename refusals, delete, view updates, and preservation of recency.

## Comments

- Built over the range `main..feat-06-tag-lifecycle`: `TagStore.rename` and `TagStore.delete` in `src/flow/tagstore.py`, lifecycle command modes and canonicalization in `src/flow/cli.py`, affected-directory moves and removals in `src/flow/view.py`, and coverage in `tests/test_tag_lifecycle.py`.
