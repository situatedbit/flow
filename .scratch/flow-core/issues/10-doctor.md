# 10: Doctor

**What to build:** The photographer can ask what is inconsistent between the tag store, the images, and the Derived view, and be told which command fixes each category, without the diagnosis changing anything.

**Blocked by:** 04 (Reference names and sidecars), 08 (Full sync)

**Status:** ready-for-agent

- [ ] `flow doctor` is read-only: it never changes the tag store, config, images, or view.
- [ ] It reports memberships whose image files are missing.
- [ ] It reports dangling links and links whose targets do not match the expected original.
- [ ] It reports Tag directories that are not in the tag store.
- [ ] It reports Reference-name collisions in the repository.
- [ ] It reports duplicate canonical Tags in a hand-edited tag store.
- [ ] The report ends with the fixing command for each finding category (`sync`, `prune`, or manual repair).
- [ ] Tests create each inconsistency in a temporary repository, run `doctor`, and assert both the finding and the suggested fix.
