# The derived view is read-only and disposable

PhotoFS used FUSE, so deleting a link untagged an image and moving one into a tag directory tagged it. Flow renders native symlinks, which cannot intercept those operations. We therefore treat the derived view as read-only output: tags change only through the CLI, deleting or moving a link has no meaning, and `flow sync` restores the view. This deliberately gives up PhotoFS's direct-manipulation flow in exchange for a view any filesystem tool can read without a mount.

## Consequences

- A user who deletes a link loses nothing; the next `flow sync` puts it back.
- Tagging from inside the view still works, but by passing the visible link to `flow tag` rather than by moving files.
- The view can always be deleted wholesale and rebuilt.
