# 02: Tagging and tag listing

**What to build:** A photographer can apply and remove Tags on individual Images by passing either a real path or a link from the Derived view, and inspect the resulting Tag vocabulary and counts. No view is rendered yet; the tag store is the observable result.

**Blocked by:** 01 (Foundation — discovery, init, config and tag stores)

**Status:** done

- [x] `flow tag NAME PATH...` applies a Tag to every resolved Image, creating the Tag implicitly when needed.
- [x] `flow untag NAME PATH...` removes memberships and errors when the Tag or a membership does not exist.
- [x] Both commands are all-or-nothing: one invalid path leaves the tag store unchanged.
- [x] Argument paths are resolved with `realpath`, so Derived-view links identify the same Image as the original path.
- [x] Paths outside the repository and paths whose extension is not configured are rejected.
- [x] Tag names are canonicalized (trim, lowercase, whitespace/underscore to hyphen, collapse hyphens) and invalid names are rejected with a clear message.
- [x] Duplicate path arguments are de-duplicated.
- [x] `applied_at` is set when a Tag gains a new membership; re-applying an existing membership is a successful no-op that does not change it.
- [x] The tag store contains repository-relative, `/`-separated, sorted image paths and is written atomically.
- [x] `flow tags` prints `name<TAB>count` sorted by name, including empty Tags with count zero; `flow tags --json` emits the equivalent JSON.
- [x] Table-driven tests cover canonicalization and rejection; CLI tests cover tagging, untagging, counts, no-op re-application, and all-or-nothing behaviour.

## Comments

- Built over the range `main..feat-02-tagging-and-tag-listing`: `tag`, `untag`, and `tags --json` in `src/flow/cli.py`; canonicalization and membership operations in `src/flow/tagstore.py`; argument-path resolution in `src/flow/images.py`; tests in `tests/test_tagging.py` and `tests/test_tag_names.py`.
