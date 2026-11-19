# Symlink targets are absolute and the view root is configurable

The derived view may be rendered anywhere, including outside the image repository, because we want to copy link trees into external collections and still resolve them. Links therefore point at absolute real paths, and the view root is a config option (`view`) rather than a fixed location. A `.flow-view` pointer at an external view root lets flow commands run from inside that view.

## Consequences

- Moving the repository breaks every link until `flow sync` runs; this is accepted because repository locations are stable.
- Copying a link (or a whole tree of links) elsewhere still resolves to the original image.
- The view root must be excluded from image discovery when it lives inside the repository.
