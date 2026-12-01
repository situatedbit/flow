# 01: Foundation — discovery, init, config and tag stores

**What to build:** A photographer can mark a directory tree as an Image repository, receive a working config and an empty tag store, and run every repository-dependent command from anywhere inside it. Outside a repository, flow fails with the documented message instead of guessing.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] `flow init [PATH]` creates the metadata directory with a versioned config (View root `.flow/view`, `recent_tag_count` 15, default extension list) and an empty versioned tag store.
- [ ] `flow init` refuses to overwrite an existing repository, exits 1, and leaves the existing files untouched.
- [ ] Repository discovery walks up to the nearest ancestor containing the metadata directory, `--repo` overrides it, and nested repositories resolve to the nearest ancestor.
- [ ] A `.flow-view` pointer resolves the repository when the working directory is inside an external view.
- [ ] Discovery skips hidden files/directories, the metadata directory, and the configured View root when it is inside the repository.
- [ ] Outside a repository, every repository-dependent command exits 1 and prints exactly `Not in image repository. Create one with flow init.`
- [ ] `init`, `help`, `--help`, and `--version` remain usable outside a repository.
- [ ] Config and tag-store writes are atomic and carry a format version.
- [ ] Tests cover init, refusal, discovery, the failure contract, and the JSON defaults at the CLI seam.
