# Sky Tiling

The RAPID pipeline divides the sky into fixed tiles and calls each one a field. A
field is the unit the pipeline works in and is associated with different products
in different ways. One reference image is made per
field and filter, centered on the field's tile.
Every L2 image and difference image is associated with the
`field` its center falls in. In every detection and alert, `field`
is the field of the detection's own position. An L2 image also lists every field
that the image, less a 25-pixel border, overlaps, and those lists
decide which images a reference can be built from.

## The Tiles

The tiling uses the ring latitudes of HEALPix at NSIDE 512 with twice
HEALPix's resolution in right ascension.
Tiles are bounded by lines of constant
declination and right ascension, and every tile has the same area to
within 0.03 percent, about 23.6 square arcminutes.

A tile's identifier is the `field` value. Tile 1 is the north
polar cap, above declination 89.954315°; tiles 2 onwards run ring by
ring from north to south and, within a ring, eastward from right
ascension 0, so the first tile of each ring straddles RA 0; tile
6,291,458 is the south polar cap.

## HEALPix Indexes
Beside the field, images, detections and alerts carry `hp6` and `hp9`, the nested HEALPix
indexes of the position at order 6 (NSIDE 64, about 0.84 square degrees
a pixel) and order 9 (NSIDE 512, about 47.2 square arcminutes), for
queries by HEALPix region.
