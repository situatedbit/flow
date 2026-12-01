# 01: Foundation — discovery, init, config and tag stores

**What to build:** A photographer can mark a directory tree as an Image repository, receive a working config and an empty tag store, and run every repository-dependent command from anywhere inside it. Outside a repository, flow fails with the documented message instead of guessing.

**Blocked by:** None (can start immediately)

**Status:** done

- [x] `flow init [PATH]` creates the metadata directory with a versioned config (View root `.flow/view`, `recent_tag_count` 15, default extension list) and an empty versioned tag store.
- [x] `flow init` refuses to overwrite an existing repository, exits 1, and leaves the existing files untouched.
- [x] Repository discovery walks up to the nearest ancestor containing the metadata directory, `--repo` overrides it, and nested repositories resolve to the nearest ancestor.
- [x] A `.flow-view` pointer resolves the repository when the working directory is inside an external view.
- [x] Discovery skips hidden files/directories, the metadata directory, and the configured View root when it is inside the repository.
- [x] Outside a repository, every repository-dependent command exits 1 and prints exactly `Not in image repository. Create one with flow init.`
- [x] `init`, `help`, `--help`, and `--version` remain usable outside a repository.
- [x] Config and tag-store writes are atomic and carry a format version.
- [x] Tests cover init, refusal, discovery, the failure contract, and the JSON defaults at the CLI seam.

## Comments

- Built in `5f40cd8` ("Implement repository foundation: init, discovery, config and tag stores") — `src/flow/{cli,config,repository,tagstore,jsonio,images,errors}.py` plus `tests/test_init.py`, `tests/test_discovery.py`, `tests/test_images.py`.
- Closed retroactively on `main`; this is the one-time exception to recording completion on the implementing branch (see `docs/agents/issue-tracker.md`).
