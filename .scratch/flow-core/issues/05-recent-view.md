# 05: Recent view

**What to build:** The photographer can open `recent/` and see the Tags most recently applied to images, so current work is one directory away.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming)

**Status:** done

- [x] `recent/` contains one directory per Tag with a non-null `applied_at`, limited to `recent_tag_count`, newest first.
- [x] Tags never applied do not appear; empty Tags with a past application remain eligible if they fall within the limit.
- [x] Changing `recent_tag_count` changes the rendered set on the next view update.
- [x] Each `recent/<tag>/` has the same link shape, absolute targets, collision naming, and `sidecars/` behaviour as `t/<tag>/`.
- [x] Applying a new membership updates `recent/`; re-applying an existing membership does not change the order.
- [x] Tests cover ordering, the limit, exclusion of never-applied Tags, and link correctness.

## Comments

- Built over the range `main..feat-05-recent-view`: `TagStore.recent` selects by parsed `applied_at` instants in `src/flow/tagstore.py`, the renderer produces both `t/` and `recent/` through shared tag-tree code in `src/flow/view.py`, and `tests/test_view.py` covers ordering, ties, timestamp spellings, the limit, never-applied exclusion, empty Tags with a past application, config changes, and link/sidecar parity with `t/`.
