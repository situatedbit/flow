# 03: Browsing `t/<tag>` and collision naming

**What to build:** After tagging, the photographer can browse `t/<tag>/` with any filesystem tool and open the originals through links named after the images. Duplicate basenames get stable, deterministic names.

**Blocked by:** 02 (Tagging and tag listing)

**Status:** ready-for-agent

- [ ] The View root contains one `t/<tag>/` directory for every Tag, including Tags with no images.
- [ ] Every image entry is a symlink whose target is the absolute real path of the original.
- [ ] Links use the image basename when it is unique within the tag directory.
- [ ] When a basename collides, every member of the collision group is named by its repository-relative path with `/` replaced by `-`, keeping its extension; root-level images naturally keep their basename, and remaining ties receive `-2`, `-3`, … in sorted path order.
- [ ] Collision naming is deterministic across rebuilds.
- [ ] `tag` and `untag` immediately update the affected `t/` directories.
- [ ] Deleting or moving a link does not change the tag store.
- [ ] Tests assert link targets with `readlink`/`lstat`, empty Tag directories, and collision naming cases.
