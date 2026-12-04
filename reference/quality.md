# Quality columns and InfoBits

Read from the pipeline's `rebuild` branch at commit `ce36bb4a`
(2026-11-30): `database/schema.sql`, `cdf/infobitsref.txt`,
`rapidpipe/science/reference/infobits.py`,
`rapidpipe/products/diffimage.py`,
`rapidpipe/science/difference/metrics.py` and the `[reference.infobits]`
and `[gate]` tables of `rapidpipe/settings/foundation-thin.toml`.

Three kinds of quality record exist. Each image row carries a `status`
and an InfoBits mask; a reference also has a row of measurements; and
each difference job records quality numbers that the quality gate reads
before the job's alerts are sent.

## Status and InfoBits on each image row

| Table | Column | Meaning |
|---|---|---|
| `l2files` | `status` | 1 when intake converted the file; 0 is the column's default |
| `l2files` | `infobits` | always 0: no bit is defined for an L2 image |
| `refimages` | `status` | 1, or 0 when a fatal InfoBit is set (below). A status 0 reference is published but its binding is refused, so no difference is made against it |
| `refimages` | `infobits` | the reference's InfoBits (below) |
| `diffimages` | `infobitssci` | the catalog-outcome mask (below) |
| `diffimages` | `infobitsref` | the InfoBits of the reference it was made against |
| `diffimages` | `status` | 1 when the difference job finished |
| `psfs` | `status` | 1 when the PSF was made |

## A reference's InfoBits

The reference stage grades each new reference. A bit is set when its
condition holds. A measurement that could not be made sets no bit. The
thresholds are `[reference.infobits]`'s, values the pipeline inherited as
provisional ("loose enough that a normal reference image raises no
bit"). Bits 5, 6, 7 and 16 are evaluated only when the reference's
PSF-fit catalog is enabled (`[reference.psfcat] enabled`): a catalog that
was not attempted is not one that failed. The bits listed in
`fatalinfobits` set the reference's status to 0. The bits not listed are
reserved. The mosaic's FITS header carries each defined bit's definition
as a `BITnn` card, with the threshold filled in.

| Bit | Value | Set when | Threshold |
|---|---|---|---|
| 0 | 1 | the mosaic's median background is above `t00` | 1.0 DN/s |
| 1 | 2 | the robust pixel noise, 0.5 (p84 − p16), is above `t01` | 0.1 DN/s |
| 2 | 4 | NaN or saturated pixels are more than `t02` per cent of the covered pixels | 65 per cent |
| 3 | 8 | the mode of the point sources' FWHM in the SExtractor catalog is above `t03` | 1.0 arcsec |
| 4 | 16 | the 90th percentile of the same sources' FWHM is above `t04` | 2.0 arcsec |
| 5 | 32 | the limiting magnitude from the PSF-fit catalog's flux uncertainties is below `t05` | 15.0 mag |
| 6 | 64 | the limiting magnitude from the background noise and the PSF is below `t06` | 15.0 mag |
| 7 | 128 | the PSF-fit catalog has fewer than `t07` sources | 10 |
| 8 | 256 | the SExtractor catalog has fewer than `t08` sources | 10 |
| 10 | 1024 | the robust spread, 0.5 (p84 − p16), of the coadded frames' zero points is above `t10` | 3.5 mag |
| 16 | 65536 | the PSF-fit catalog could not be made | |

Pixels are in DN/s at the filter's reference zero point, and both
limiting magnitudes are at S/N 5 (`maglim_snr`).

## A difference image's catalog-outcome mask

`diffimages.infobitssci` has one bit for each differencer and sign, set
when no Photutils PSF-fit catalog was produced for that image and sign.
When ZOGY is switched off its two bits are never set.

| Bit | Value | No PSF-fit catalog for |
|---|---|---|
| 0 | 1 | ZOGY, positive |
| 1 | 2 | ZOGY, negative |
| 2 | 4 | SFFT, positive |
| 3 | 8 | SFFT, negative |
| 4 | 16 | naive subtraction, positive |
| 5 | 32 | naive subtraction, negative |

## A reference's measurements: `refimmeta`

One row per reference, the columns of the pipeline it was ported from.

| Column | Meaning |
|---|---|
| `field`, `fid` | the reference's sky tile and filter |
| `hp6`, `hp9` | the level-6 and level-9 nested HEALPix indexes of its centre |
| `nframes` | images in the stack |
| `mjdobsmin`, `mjdobsmax` | the earliest and latest MJD of the input images |
| `npixnan` | NaN pixels in the reference image |
| `clmean`, `clstddev`, `clnoutliers` | the pixel mean after clipping, the standard deviation after clipping and reinflating, and the pixels clipping discarded |
| `gmedian` | the global pixel median |
| `datascale` | the global robust spread, 0.5 (p84 − p16) |
| `gmin`, `gmax` | the global minimum and maximum pixel values |
| `cov5percent` | the coverage-depth metric, for a depth of at least 5 |
| `medncov` | the median of the depth-of-coverage image |
| `medpixunc` | the median of the uncertainty image |
| `fwhmmedpix`, `fwhmminpix`, `fwhmmaxpix` | the median, minimum and maximum `FWHM_IMAGE` of the SExtractor catalog's point sources, in pixels |
| `nsxcatsources` | sources in the SExtractor catalog |
| `npucatsources` | sources in the Photutils PSF-fit catalog when it was attempted; null when none is made |

## A difference job's quality numbers

The difference job records these in its manifest's `metrics`, and the
database's `job_metrics` view exposes them. A number the job could not
measure, for too few stars or no sources, is absent, never zero.

| Metric | Meaning |
|---|---|
| `core_fraction`, `ring_fraction` | at isolated bright reference stars, the difference image's sum within the core radius, and between it and the ring radius, over the star's reference flux; each the median over the stars used, counted in `n_residual_stars`. Near zero for a clean subtraction |
| `registration_dx_px`, `registration_dy_px` | the median centroid of the science image minus the reference's at the reference stars, in pixels, counted in `n_registration_stars` |
| `usable_fraction` | the difference image's pixels that are finite and at or above the coverage threshold, over all its pixels |
| `n_sources`, `n_sources_snr_gt20` | the sources kept, and those whose fit flux over its error is above 20 |
| `on_reference_star_fraction` | the share of the sources within a few pixels of a reference catalog source |
| `n_in_bright_footprint`, `bright_footprint_fraction` | the sources inside a bright reference source's footprint, and their share of the sources above the bright S/N cut |
| `sci_star_sigma_px` | the median second-moment width of the registration stars on the science image, beside the ePSF's `sci_psf_sigma_px` |
| `n_sources_near_bright_px`, `n_sources_ring_snr_gt20` | sources near a bright reference pixel, and bright sources in a ring around the brightest stars, two counts of subtraction residuals |

The quality gate holds a difference image's alerts back when its
`n_xsources_snr_gt20` (the kept positive xsources above PSF-fit S/N 20)
is above `[gate] snr_gt20_fraction_max` times its
`n_xsources_read_positive` (the positive SExtractor catalog's rows), its
`core_fraction` or `ring_fraction` is beyond its bound, its
`usable_fraction` is below `usable_fraction_min`, or its registration
offset is above `registration_max_px`.
