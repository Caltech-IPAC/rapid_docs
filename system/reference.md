# Reference Images

**Status: DRAFT**

Reference images are needed for image differencing. A reference image is
the coadd that is subtracted from a science image. One reference image
is made for each [sky tile](../reference/tiling) (field) and filter,
from science images acquired before the reference date of the dataset.
Each reference image is a mosaic of 9,100 x 9,100 pixels with a pixel
scale of 0.11 arcsec, centered on its sky tile, with no rotation and
north up. It is approximately 16.7 arcminutes on a side, and therefore
covers its own sky tile plus a buffer region that extends into the
neighboring tiles.

## Selection of Input Images

The candidate inputs for a reference image are the science images in the
given filter, from any SCA, that were acquired before the reference date
and that overlap any sky tile under the footprint of the mosaic. The
candidates are ordered by observation time and, within a given exposure,
by distance from the center of the mosaic. Thus, if the limit on the
number of inputs is reached partway through an exposure, the SCAs that
cover the middle of the reference image are the ones retained. A science
image whose footprint does not overlap the mosaic is skipped.

The selection stops when every pixel of the mosaic is covered by a
specified number of input images (nominally four), or when 50 input
images have been selected. Selecting the inputs by coverage, rather than
by the sky tile in which the image center falls, makes a substantial
difference. For one commissioning reference image, the 50 inputs
selected by sky tile gave a coverage depth of four or more for 2.7% of
the pixels, whereas 42 inputs selected by coverage gave that depth for
58.4% of the pixels.

A reference image is made only if the selected inputs cover at least 40%
of the mosaic. The coverage is first estimated from the corners of the
input images before coaddition, and no reference image is made for a sky
tile where this estimate falls short by more than 5 percentage points.
After coaddition, the coverage fraction is computed from the coverage
map, and the reference image is rejected if it is below the minimum.

```{note}
For a sky tile with no reference image in a given filter, there are no
difference images and no alerts in that filter.
```

## Scaling of Input Images

Each input image is divided by its exposure time and scaled to a common
flux scale prior to coaddition. An L2 science image is already a
surface-brightness map, because the flat field makes a uniform sky give
the same value in pixels of different area. The input images therefore
need only to be put in a common unit, which is the flux in one mosaic
pixel at a fixed zero point for the filter. The scale factor applied to
an input image is

    10^(0.4 (ZP_ref − ZP_image)) × A_mosaic / A_image

where:

| Term | Definition |
|---|---|
| `ZP_image` | Zero point of the input image, from its FITS header [mag] |
| `ZP_ref` | Reference zero point for the filter [mag] |
| `A_image` | Solid angle of an input-image pixel at the WCS reference pixel |
| `A_mosaic` | Solid angle of a 0.11 arcsec mosaic pixel |

A point-source zero point includes a pixel area, and dividing by
`A_image` removes it. For flight science images, the pixel area from the
WCS agrees with the pixel area in the photometry metadata of the file to
within 0.02%, and so the scale factor is proportional to the
surface-brightness calibration of the image.

The uncertainty image for each input is computed from a gain and
read-noise model (gain of 2.0 electrons/DN and read noise of 9.4
electrons), and is scaled by the same factor.

## Coaddition

The scaled input images are coadded with `awaicgen`, which is a C-code
module from the WISE mission that was modified to be a generic coadder.
Each mosaic pixel is the overlap-area-weighted mean of the input pixels
that fall on it. The mosaic is therefore in the same unit as the inputs,
and no further area factor is applied. Two ancillary images are made
with the mosaic: the coverage map, which gives the number of input
images contributing at each pixel, and the uncertainty image.

The zero point of the reference image is the reference zero point for
the filter, for the flux in one mosaic pixel. It is read in the
image-differencing step when the reference image is gain-matched to a
science image.

## Reference-Image Catalogs

Two catalogs are made from each reference image.

**SourceExtractor catalog.** This catalog is extracted with the
uncertainty image as the weight image. The magnitudes are AB magnitudes
at the zero point of the reference image. The image-quality statistics
of the reference image, namely the mode and 90th percentile of the FWHM
of the point sources, are computed from this catalog. It is also the
catalog from which stars and galaxies are cross-matched to each alert
(see [Alerts](alerts)).

**PSF-fit catalog.** This catalog is made with PhotUtils. Sources are
found with DAOStarFinder, with an upper limit on sharpness of 1.8, and
are fitted with the reference-image PSF. Two 5-sigma limiting magnitudes
are computed for the reference image with this catalog, one from the
median flux uncertainty of the fitted sources, and one from the clipped
background noise and the PSF.

## Reference-Image PSF

The reference-image PSF is precomputed, with one PSF per filter. It is
constructed to be applicable at any orientation, which is appropriate
for a north-up mosaic made from input images at different roll angles,
and the same PSF is used for all 18 SCAs. It is used for the PSF-fit
catalog of the reference image, and it is the reference-image PSF that
is input to the image-differencing methods.

The alternative is a PSF measured from the stars in each reference
image. This is not used, because a measurement from a small number of
stars is unreliable, particularly in crowded fields. Note that this
measurement is nevertheless attempted in the image-differencing step for
every resampled reference image, and whether it succeeded is recorded as
a quality flag (see [Quality Flags](../reference/quality)).

## Reference-Image InfoBits and Status

Every reference image is evaluated against a set of thresholds on its
background level, pixel noise, fraction of unusable pixels, point-source
FWHM, limiting magnitudes, numbers of catalog sources and the spread of
the input zero points. Each condition that is met sets one bit of the
reference-image InfoBits, which are listed on the
[Quality Flags](../reference/quality) page. Five of the bits are fatal:
too many unusable pixels, a PSF-fit limiting magnitude that is too
bright, too few sources in either catalog, and no PSF-fit catalog
possible. A reference image with a fatal bit set is retained for
inspection, but is never used for image differencing.

The InfoBits are written to the FITS header of the reference image along
with the definition of each bit, the number of input images coadded, the
observation times of the earliest and latest inputs, the total exposure
time, the zero point and the measured coverage fraction.
