# Reference Images

**Status: DRAFT**

A reference image is
the coadd that is subtracted from a science image. One reference image
is made for each [sky tile](../reference/tiling) (field) and filter,
from science images acquired before the reference date of the dataset.
Each reference image is a mosaic of 9,100 x 9,100 pixels with a pixel
scale of 0.11 arcsec, centered on its sky tile, with no rotation and
north up. The reference image size is set so that it covers any incoming
science image orientation in any region of the sky.

## Selection of Input Images

The candidate inputs for a reference image are the science images in the
given filter, from any SCA, that were acquired before the reference date
and that overlap with the reference image footprint. The
candidates are ordered by observation time and, within a given exposure,
by distance from the center of the mosaic.

The selection stops when all available images have been added.
The selection will terminate early if every pixel of the mosaic is covered by a
specified number of input images (nominally 12), or when 120 input
images have been selected. A reference image is made only if the selected inputs cover at least 40% of the mosaic.

The number of input images coadded, the
observation times of the earliest and latest inputs, the total exposure
time, and the measured coverage fraction are written to the reference image header.

## Scaling of Input Images

Each input image is divided by its exposure time and scaled to a common
flux scale prior to coaddition. The scale factor applied to
an input image is

    10^(0.4 (ZP_ref − ZP_image)) × A_mosaic / A_image

where:

 `ZP_image` is Zero point of the input image, from its FITS header [mag],
 `ZP_ref` is Reference zero point for the filter [mag],
 `A_image` is Solid angle of an input-image pixel at the WCS reference pixel, and
 `A_mosaic` is Solid angle of a 0.11 arcsec mosaic pixel.
`ZP_image` is computed in the intake step from the photometry metadata of
the L2 file as

    ZP_image = −2.5 log10(conversion_megajanskys × 10^6 × pixel_area / 3631)

where
`meta.photometry.conversion_megajanskys` is the surface brightness that gives 1 DN/s in a pixel [MJy/sr] and `meta.photometry.pixel_area` is the nominal solid angle of a pixel [sr]. This is stored in the image header during intake in the `ZPTMAG` keyword.

The reference zero point, `ZP_ref`, is a fixed value for each filter and does not
depend on the input images:

| Filter | `MAGZP` [AB mag] |
|---|---|
| F062 | 25.8939023158 |
| F087 | 25.5924495668 |
| F106 | 25.6351909166 |
| F129 | 25.6306327632 |
| F158 | 25.6549325807 |
| F184 | 25.1999194557 |
| F213 | 25.1449429981 |
| F146 | 26.8630336165 |


It is written to the FITS header of the reference image as the `MAGZP` keyword.


```{note}
During the differencing stage, the reference file is resampled and gain-matched to a science image.
```

The uncertainty image for each input is computed from a gain and
read-noise model (gain of 2.0 electrons/DN and read noise of 9.4
electrons), and is scaled by the same factor.

## Coaddition

The scaled input images are coadded into a north-up mosaic with `awaicgen`, which is a C-code
module from the WISE mission that was modified to be a generic coadder.
Each mosaic pixel is the overlap-area-weighted mean of the input pixels
that fall on it. Two ancillary images are made
with the mosaic: the coverage map, which gives the number of input
images contributing at each pixel, and the uncertainty image.


## Reference-Image Catalogs

Two catalogs are made from each reference image.

**SourceExtractor catalog.**
The reference image is smoothed with a 3x3 kernel (FWHM 2 pixels). A detection is required to have least 5 connected pixels at 2.5 sigma above the local background, with the uncertainty image as the per-pixel noise. Deblendeding parameters are set to 32 levels with a minimum contrast of 0.005. The magnitudes are AB magnitudes
at the zero point of the reference image. This
catalog is used to cross match alerts to stars and galaxies (see [Alerts](alerts)).

**PSF-fit Photutils catalog.** Sources are detected using DAOStarFinder with a matched filter with a 2-pixel Gaussian kernel. Sources are required to be 5 times the sigma-clipped standar deviation of the full image with sharpness between 0.2 and 1.8 and roundness between -1 and 1. PSF photometry is then performed on the detected sources using the reference image PSF.

## Reference-Image PSF

The reference-image PSF is precomputed from on-orbit data, with one PSF per filter. It is angle averaged to represent the combination of images taken at
different roll angles which are coadded to replicate `awaicgen`'s resampling.
It is used for the PSF-fit
catalog of the reference image, and it is the reference-image PSF that
is input to the image-differencing methods.

## Reference-Image Quality Checks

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
with the definition of each bit.
