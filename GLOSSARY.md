# Flow

Command-line tools for a photographic creative process: processing images, applying tags to images, and exposing those tags as a browsable arrangement of the repository.

## Language

**Image**:
A visual file stored in an image repository that flow manages and can tag. Its identity is its location in the repository.
_Avoid_: Photo, asset, file

**Image repository**:
A directory tree of images that flow manages as one unit, rooted at the directory containing flow's configuration.
_Avoid_: Library, catalog, album, collection

**Tag**:
A single, flat name applied to any number of images. Tags never contain other tags, and an image may carry several tags.
_Avoid_: Label, keyword, category, hierarchy, tag path

**Prefix**:
The date portion taken from an image's parent directory and used as the leading part of a conventional filename.
_Avoid_: Date, date stamp, timestamp

**Reference name**:
A name derived from an image's filename by convention, used to associate an image with the other files that share its identity.
_Avoid_: Key, stem, base name, normalized name

**Reference path**:
An image's directory joined with its reference name. Two images in the same directory with the same reference path are related by convention.
_Avoid_: Sidecar key, group

**Sidecar**:
An image related to another image in the same directory by sharing its reference path, typically a derivative of the same shot. A metadata file is not a sidecar.
_Avoid_: XMP sidecar, metadata file, attachment

**View root**:
The directory where a repository's derived view is rendered. It lives inside the repository by default and may be configured elsewhere.
_Avoid_: Mount point, output directory, tag tree

**Derived view**:
The read-only arrangement of a repository's images, organized by tag, that flow produces from the tag model and can rebuild at any time. It is never edited directly.
_Avoid_: Mount, virtual filesystem, index, cache
