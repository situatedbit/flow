# 07: External View root

**What to build:** The photographer can render the Derived view outside the repository — for example in `~/photos` — and still run flow commands from inside that view, while copied links continue to resolve to the originals.

**Blocked by:** 03 (Browsing `t/<tag>` and collision naming)

**Status:** ready-for-agent

- [ ] The config accepts a View root that is absolute or relative to the repository root; a relative default remains `.flow/view`.
- [ ] Rendering works when the View root is outside the repository.
- [ ] An external View root receives a `.flow-view` pointer containing the absolute repository path.
- [ ] Flow commands run from inside an external view resolve the correct repository through that pointer.
- [ ] A View root inside the repository is excluded from discovery.
- [ ] Links in an external view remain absolute and open the originals.
- [ ] Tests cover default, external, and inside-repository View roots, pointer contents, and command discovery from inside the external view.
