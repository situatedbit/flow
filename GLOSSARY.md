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
The `YYYY-MM-DD` date, optionally followed by collection letters, taken from an image's parent directory and used as the leading part of a conventional filename. Month and day are always two digits.
_Avoid_: Date, date stamp, timestamp

**Collection letter**:
One or more optional lowercase letters after a Prefix's date that distinguish collections sharing that date, such as separate rolls of film.
_Avoid_: Suffix, roll number, batch letter

**Reference name**:
The name that identifies one photograph conceptually, derived from its filename by convention. The photograph's several forms share it.
_Avoid_: Key, stem, base name, normalized name, photo id

**Note**:
The part of a filename after the frame that distinguishes one derivation of a photograph from another.
_Avoid_: Suffix, description, comment

**Derivation**:
A form of a photograph produced by a distinct treatment, such as a scan, crop, or edit, distinguished by its note while sharing the photograph's reference name.
_Avoid_: Version, variant, derivative

**Reference path**:
An image's directory joined with its reference name. Two images in the same directory with the same reference path are forms of one photograph.
_Avoid_: Sidecar key, group

**Sidecar**:
A form of the same photograph as another image in the same directory, sharing its reference path. A metadata file is not a sidecar.
_Avoid_: XMP sidecar, metadata file, attachment

**View root**:
The directory where a repository's derived view is rendered. It lives inside the repository by default and may be configured elsewhere.
_Avoid_: Mount point, output directory, tag tree

**Derived view**:
The read-only arrangement of a repository's images, organized by tag, that flow produces from the tag model and can rebuild at any time. It is never edited directly.
_Avoid_: Mount, virtual filesystem, index, cache
