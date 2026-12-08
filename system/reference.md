# Reference images

**Status: DRAFT**

A reference image is the coadd that new images are subtracted from.
The pipeline makes one for each [field](../reference/tiling) and
filter, from images taken before the dataset's reference date. Each
reference is a mosaic 9,100 pixels square at 0.11 arcsec per pixel,
north up and centred on its field's tile, about 16.7 arcminutes on a
side, so it covers its own tile and a margin of its neighbours.

## Which images go in

The candidates are the images in the reference's filter, from any
detector, that were taken before the reference date and overlap any
tile under the mosaic's footprint. They are taken in order of
observation time, and within one exposure in order of distance from the
mosaic's centre, so that when the limit cuts an exposure short the
detectors covering the middle of the reference are kept. An image whose
footprint misses the mosaic is skipped.

Selection stops when every pixel of the mosaic is covered by a set
number of images (four by default) or when 50 images have been chosen.
Choosing by coverage rather than by field membership matters: on one
commissioning reference, 50 images chosen by field left 2.7% of the
pixels four deep, and 42 chosen by coverage left 58.4%.

A reference is made only when the chosen images cover at least 40% of
the mosaic. The coverage is estimated from the images' corners before
coadding, and a field whose estimate falls more than 5 percentage
points short gets no reference. After coadding, the fraction is
measured on the coverage map itself and the reference is rejected if it
falls short. A field without a reference has no difference images and
no alerts in that filter.

## Scaling the inputs

Each input image is divided by its exposure time and put on a common
scale before coadding. An L2 image is already a surface-brightness map,
because the flat field makes a uniform sky read the same in pixels of
different area, so the images need only a common unit: the flux in one
mosaic pixel, on a fixed zero point for the filter. The factor applied
to an image is

    10^(0.4 (ZP_ref − ZP_image)) × A_mosaic / A_image

where `ZP_image` is the image's own zero point from its header,
`A_image` is its pixel's solid angle at the WCS reference pixel,
`A_mosaic` is the area of a 0.11 arcsec mosaic pixel and `ZP_ref` is
the filter's reference zero point. A point-source zero point carries a
pixel area, and dividing by `A_image` takes it out. On flight files the
WCS pixel area matches the area in the file's photometry metadata to
0.02%, so the factor is proportional to the image's surface-brightness
calibration.

Each image's uncertainty comes from a gain and read-noise model (2.0
electrons per DN, 9.4 electrons) and is scaled by the same factor.

## The coadd

The scaled images are coadded with awaicgen. Each mosaic pixel is the
overlap-weighted mean of the input pixels that fall on it, so the
mosaic stays in the inputs' unit and no further area factor is applied.
Two maps are made with it: the coverage map, the number of images
contributing at each pixel, and the uncertainty map.

The mosaic's zero point is the filter's reference zero point, for flux
in one mosaic pixel. The difference step reads it when it matches the
reference's flux scale to a new image.

## The reference catalogs

Two catalogs are made from each mosaic.

**The SExtractor catalog** is extracted with the uncertainty map as
weight. Its magnitudes are AB, on the mosaic's zero point. It gives the
reference's image-quality statistics, the mode and 90th percentile of
the point sources' FWHM, and it is the catalog whose stars and galaxies
are matched to each alert ([Alerts](alerts)).

**The PSF-fit catalog** is made with photutils: sources are found with
DAOStarFinder, with a sharpness ceiling of 1.8, and fitted with the
reference PSF. With it the pipeline computes two 5σ limiting
magnitudes for the mosaic, one from the median flux uncertainty of the
fitted sources and one from the clipped background noise and the PSF.

## The reference PSF

The reference PSF is precomputed, one per filter. It is built to apply
at any orientation, so it suits a north-up mosaic made from images at
different roll angles, and the same PSF serves all 18 detectors. It is
used for the reference's PSF-fit catalog and is the reference PSF given
to the differencing methods.

A PSF measured from each mosaic's own stars is the alternative. It is
not used because a measurement from a handful of stars is unreliable,
and worst in crowded fields. The difference step still attempts that
measurement on every resampled reference and records whether it
succeeded as a quality flag ([Quality flags](../reference/quality)).

## The grade

Each reference is graded against a set of thresholds on its background,
noise, fraction of unusable pixels, point-source FWHM, limiting
magnitudes, catalog source counts and the spread of its inputs' zero
points. Each failed check sets one bit of the reference's InfoBits,
listed on the [Quality flags](../reference/quality) page. Five of the
checks are fatal: too many unusable pixels, a PSF-fit limiting
magnitude that is too bright, too few sources in either catalog, or no
PSF-fit catalog at all. A reference with a fatal bit is kept for
inspection and never differenced against.

The mosaic's header records the grade with each bit's definition, the
number of images coadded, the first and last observation times, the
total exposure time, the zero point and the measured coverage fraction.
