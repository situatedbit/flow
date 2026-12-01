# 02: Tagging and tag listing

**What to build:** A photographer can apply and remove Tags on individual Images by passing either a real path or a link from the Derived view, and inspect the resulting Tag vocabulary and counts. No view is rendered yet; the tag store is the observable result.

**Blocked by:** 01 (Foundation — discovery, init, config and tag stores)

**Status:** ready-for-agent

- [ ] `flow tag NAME PATH...` applies a Tag to every resolved Image, creating the Tag implicitly when needed.
- [ ] `flow untag NAME PATH...` removes memberships and errors when the Tag or a membership does not exist.
- [ ] Both commands are all-or-nothing: one invalid path leaves the tag store unchanged.
- [ ] Argument paths are resolved with `realpath`, so Derived-view links identify the same Image as the original path.
- [ ] Paths outside the repository and paths whose extension is not configured are rejected.
- [ ] Tag names are canonicalized (trim, lowercase, whitespace/underscore to hyphen, collapse hyphens) and invalid names are rejected with a clear message.
- [ ] Duplicate path arguments are de-duplicated.
- [ ] `applied_at` is set when a Tag gains a new membership; re-applying an existing membership is a successful no-op that does not change it.
- [ ] The tag store contains repository-relative, `/`-separated, sorted image paths and is written atomically.
- [ ] `flow tags` prints `name<TAB>count` sorted by name, including empty Tags with count zero; `flow tags --json` emits the equivalent JSON.
- [ ] Table-driven tests cover canonicalization and rejection; CLI tests cover tagging, untagging, counts, no-op re-application, and all-or-nothing behaviour.
