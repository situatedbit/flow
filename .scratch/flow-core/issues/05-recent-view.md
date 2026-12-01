# 05: Recent view

**What to build:** The photographer can open `recent/` and see the Tags most recently applied to images, so current work is one directory away.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming)

**Status:** ready-for-agent

- [ ] `recent/` contains one directory per Tag with a non-null `applied_at`, limited to `recent_tag_count`, newest first.
- [ ] Tags never applied do not appear; empty Tags with a past application remain eligible if they fall within the limit.
- [ ] Changing `recent_tag_count` changes the rendered set on the next view update.
- [ ] Each `recent/<tag>/` has the same link shape, absolute targets, collision naming, and `sidecars/` behaviour as `t/<tag>/`.
- [ ] Applying a new membership updates `recent/`; re-applying an existing membership does not change the order.
- [ ] Tests cover ordering, the limit, exclusion of never-applied Tags, and link correctness.
