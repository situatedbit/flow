# 03: Browsing `t/<tag>` and collision naming

**What to build:** After tagging, the photographer can browse `t/<tag>/` with any filesystem tool and open the originals through links named after the images. Duplicate basenames get stable, deterministic names.

**Blocked by:** 02 (Tagging and tag listing)

**Status:** done

- [x] The View root contains one `t/<tag>/` directory for every Tag, including Tags with no images.
- [x] Every image entry is a symlink whose target is the absolute real path of the original.
- [x] Links use the image basename when it is unique within the tag directory.
- [x] When a basename collides, every member of the collision group is named by its repository-relative path with `/` replaced by `-`, keeping its extension; root-level images naturally keep their basename, and remaining ties receive `-2`, `-3`, … in sorted path order.
- [x] Collision naming is deterministic across rebuilds.
- [x] `tag` and `untag` immediately update the affected `t/` directories.
- [x] Deleting or moving a link does not change the tag store.
- [x] Tests assert link targets with `readlink`/`lstat`, empty Tag directories, and collision naming cases.

## Comments

- Built over the range `main..feat-03-tag-view-and-collision-naming`: the `t/` renderer and deterministic link naming in `src/flow/view.py`; `tag` and `untag` now render the view after saving the store in `src/flow/cli.py`; tests in `tests/test_view.py`, with the view-link untag test updated in `tests/test_tagging.py`.
