# Sky tiling

Read from the pipeline's `rebuild` branch at commit `ce36bb4a`
(2026-11-30): `database/modules/utils/roman_tessellation.py`, the
tessellation's one source, and `rapidpipe/products/spatial.py`. The
numbers below were computed with those two modules.

RAPID divides the sky into fixed tiles and calls each one a field. A
field is the unit the pipeline works in: a reference image is made per
field and filter, centred on the field's tile, and a source is
associated against the objects of the field it falls in and of that
field's neighbours. Every L2 image and difference image row carries the
`field` its centre falls in, and every source and packet the `field` of
the source's own position. An L2 image also lists in `overlapfields`
every field that the image, less a 25-pixel border, overlaps; a field's
reference is coadded from the L2 images that list it.

## The tiles

The tiling uses the ring latitudes of HEALPix at NSIDE 512 with twice
HEALPix's resolution in right ascension, so it is not HEALPix itself.
It has 2,047 rings of latitude between two polar cap tiles, 6,291,458
tiles in all. Ring `i`, counted from the north, holds `8i` tiles in the
north polar region, 4,096 in the equatorial belt, and `8(2048 − i)` in
the south polar region. Tiles are bounded by lines of constant
declination and right ascension, and every tile has the same area to
within 0.03 per cent, about 23.6 square arcminutes.

| Where | Ring | Tiles in the ring | Height | Width |
|---|---|---|---|---|
| next to the north cap | 1 | 8 | 5.48 arcmin | 4.31 arcmin |
| edge of the equatorial belt, dec 41.8° | 512 | 4,096 | 6.00 arcmin | 3.93 arcmin |
| equator | 1,024 | 4,096 | 4.48 arcmin | 5.27 arcmin |

A tile's identifier, `rtid`, is the `field` value. Tile 1 is the north
polar cap, above declination 89.954315°; tiles 2 onwards run ring by
ring from north to south and, within a ring, eastward from right
ascension 0, so the first tile of each ring straddles RA 0; tile
6,291,458 is the south polar cap. The identifier is computed in closed
form from a position, with no table lookup, and a point on a boundary
belongs to the tile above it in declination and to the east of it in
right ascension.

A reference image, 9,100 pixels square at 0.11 arcsec per pixel, is
about 16.7 arcminutes on a side, so it covers its own tile and a margin
of neighbours around it.

## HEALPix indexes

Beside the field, rows carry `hp6` and `hp9`, the nested HEALPix
indexes of the position at order 6 (NSIDE 64, about 0.84 square degrees
a pixel) and order 9 (NSIDE 512, about 47.2 square arcminutes), for
queries by HEALPix region.
