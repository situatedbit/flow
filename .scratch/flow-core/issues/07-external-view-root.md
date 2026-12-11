# 07: External View root

**What to build:** The photographer can render the Derived view outside the repository — for example in `~/photos` — and still run flow commands from inside that view, while copied links continue to resolve to the originals.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming)

**Status:** done

- [x] The config accepts a View root that is absolute or relative to the repository root; a relative default remains `.flow/view`.
- [x] Rendering works when the View root is outside the repository.
- [x] An external View root receives a `.flow-view` pointer containing the absolute repository path.
- [x] Flow commands run from inside an external view resolve the correct repository through that pointer.
- [x] A View root inside the repository is excluded from discovery.
- [x] Links in an external view remain absolute and open the originals.
- [x] Tests cover default, external, and inside-repository View roots, pointer contents, and command discovery from inside the external view.

## Comments

- Built over the range `main..feat-07-external-view-root`: `settle_view_pointer` in `src/flow/view.py` restores an external `.flow-view` pointer and removes one from a repository-local view; `render_view` calls it. Config validation now also rejects a View root that contains the repository, so flow never writes a pointer into a directory that holds the repository. Coverage in `tests/test_view_root.py` for the default, external, and inside-repository view roots, pointer contents, restoration and removal, discovery exclusion, and commands run from inside an external view.
