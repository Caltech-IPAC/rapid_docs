# Quality columns and InfoBits

Read from the pipeline's `main` branch at commit `a20a0853`
(2026-12-21): `database/schema.sql`, `cdf/infobitsref.txt`,
`cdf/infobitssci.txt`, `rapidpipe/science/reference/infobits.py`,
`rapidpipe/products/diffimage.py`, `rapidpipe/foundation/gate.py`,
`rapidpipe/science/difference/metrics.py` and the `[reference.infobits]`
and `[gate]` tables of `rapidpipe/settings/base.toml`.

Three kinds of quality record exist. Each image row carries a `status`
and an InfoBits mask; a reference has a row of measurements in
`refimmeta`, and a difference one in `diffimmeta`. The difference's
InfoBits, `infobitssci`, is its grade, and the quality gate reads it
before the job's alerts are sent.

## Status and InfoBits on each image row

| Table | Column | Meaning |
|---|---|---|
| `l2files` | `status` | 1 when intake converted the file; 0 is the column's default |
| `l2files` | `infobits` | always 0: no bit is defined for an L2 image |
| `refimages` | `status` | 1, or 0 when a fatal InfoBit is set (below). A status 0 reference is published but its binding is refused, so no difference is made against it |
| `refimages` | `infobits` | the reference's InfoBits (below) |
| `diffimages` | `infobitssci` | the difference's InfoBits, its grade (below) |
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
as a `BITnn` card, its value the bit's mask value, `2**nn`, and its
comment the condition with the threshold filled in.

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

## A difference image's InfoBits

The difference job grades each difference into `diffimages.infobitssci`
before it writes the row. A bit is set when its condition holds. A
number that could not be computed sets no bit. The thresholds are
`[gate]`'s. Bits 0 to 5 are set when a differencer's SExtractor catalog
was not made (the job goes on); when ZOGY is switched off its two bits
are never set. SFFT's published difference image carries `INFOBITS` and,
read from `cdf/infobitssci.txt`, a `BITnnVAL` card for each defined bit,
its value `2**nn` and its comment the condition with the run's threshold.

| Bit | Value | Set when | Threshold |
|---|---|---|---|
| 0 | 1 | ZOGY's positive SExtractor catalog was not made | |
| 1 | 2 | ZOGY's negative SExtractor catalog was not made | |
| 2 | 4 | SFFT's positive SExtractor catalog was not made | |
| 3 | 8 | SFFT's negative SExtractor catalog was not made | |
| 4 | 16 | the naive difference's positive SExtractor catalog was not made | |
| 5 | 32 | the naive difference's negative SExtractor catalog was not made | |
| 6 | 64 | the science image's global median, `sciimage_gmedian`, is above `sciimage_gmedian_max` | 1.0 DN/s |
| 7 | 128 | its global data scale, 0.5 (p84 − p16), `sciimage_gdatascale`, is above `sciimage_gdatascale_max` | 0.1 DN/s |
| 8 | 256 | the per cent of its finite pixels at or above `[difference.sci_image] saturation_level`, `sciimage_percentpixsat`, is above `sciimage_percentpixsat_max` | 10 per cent |
| 9 | 512 | its point-source FWHM, `sciimage_fwhm`, is above `sciimage_fwhm_max` | 5.0 arcsec |
| 10 | 1024 | its 5σ limiting magnitude, from the background noise and the science PSF, is below `maglim_min` | 22.0 mag |
| 11 | 2048 | SFFT's positive SExtractor catalog has fewer rows than `sfft_n_pos_sxcat_sources_min` | 1000 |
| 12 | 4096 | the resampled reference's PSF could not be measured | |
| 13 | 8192 | `usable_fraction` is below `usable_fraction_min`, times `reference_covered_fraction` where the job recorded it | 0.9 |
| 14 | 16384 | `registration_px` is above `registration_max_px` | 0.25 px |
| 15 | 32768 | `n_xsources_snr_gt20` is above `snr_gt20_fraction_max` times `n_xsources_read_positive`, judged only when that catalog read at least `snr_gt20_min_read` rows | 0.32; 100 rows |
| 16 | 65536 | \|`core_fraction`\| is above `core_fraction_max_abs` | 0.025 |
| 17 | 131072 | \|`ring_fraction`\| is above `ring_fraction_max_abs` | 0.015 |
| 18 | 262144 | `refpsf_stars` is below `refpsf_stars_min` | 20 |
| 19 | 524288 | `ref_sci_added_variance_px2` is below `ref_sci_added_variance_min_px2` | 0.15 px² |
| 20 | 1048576 | `ref_sci_added_variance_px2` is above `ref_sci_added_variance_max_px2` | 0.50 px² |
| 21 | 2097152 | `psf_centroid_offset_radial_px` is above `psf_centroid_offset_radial_px_max` | 0.05 px |

Bits 22 to 31 are reserved. The science image's median, data scale and
saturated pixels are measured on the L2 image's finite pixels, in DN
divided by its `EXPTIME`. The measurement behind bits 12 and 18 to 21 is
made under every `[difference] reference_psf` mode; it fails below 10
stars, setting bit 12 with bit 18.

A difference published before 2026-12-06 carries only bits 0 to 5, and
with the older meaning: no Photutils PSF-fit catalog for that
differencer and sign. One published before 2026-12-08 carries none of
bits 18 to 21.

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

## A difference's measurements: `diffimmeta`

One row per difference, written by its job, keyed by `pid`. The first
columns are those of the pipeline it was ported from; the rest, nullable,
are the numbers the InfoBits are set from, null when the job could not
compute them. A difference published before 2026-12-04, or imported, has
no row; the columns added later are null on rows written before them.

| Column | Meaning |
|---|---|
| `field`, `fid`, `sca` | the difference image's sky tile, filter and SCA |
| `hp6`, `hp9` | the level-6 and level-9 nested HEALPix indexes of the field's centre |
| `nsexcatsources` | rows of SFFT's positive and negative SExtractor catalogs together, before the edge cut and the prefilter (the ported pipeline counts the positive catalog alone) |
| `scalefacref` | the gain match's scale factor for the reference image |
| `dxmedianfin`, `dymedianfin` | the gain match's median astrometric offsets |
| `dxrmsfin`, `dyrmsfin` | the gain match's astrometric RMS, as measured |
| `n_xsources_read_positive` | rows read from SFFT's positive SExtractor catalog, before the 2 px edge cut and the prefilter |
| `n_xsources_prefiltered` | the positive xsources kept after the edge cut and the prefilter |
| `n_xsources_snr_gt20` | the kept positive xsources with PSF-fit S/N above 20 (bit 15) |
| `usable_fraction` | the difference image's pixels that are finite and covered, over all its pixels (bit 13) |
| `registration_px` | `hypot(registration_dx_px, registration_dy_px)`, in pixels (bit 14) |
| `core_fraction`, `ring_fraction` | the median residual within 2.5 px of a reference star, and from 2.5 to 6 px, over the star's flux (bits 16, 17) |
| `sciimage_gmedian`, `sciimage_gdatascale` | the science image's global median and 0.5 (p84 − p16), in DN/s (bits 6, 7) |
| `sciimage_percentpixsat` | the per cent of the science image's finite pixels saturated (bit 8) |
| `sciimage_fwhm` | the science image's point-source FWHM, in arcsec (bit 9) |
| `refpsf_stars` | the stars the resampled reference's PSF is built from, or that passed its cuts when it could not be built (bit 18) |
| `refpsf_sigma_px` | the built reference PSF stamp's second-moment sigma |
| `ref_sigma_px` | the median second-moment sigma of the chosen stars on the resampled reference |
| `sci_psf_sigma_px` | the science PSF stamp's second-moment sigma |
| `ref_sci_sigma_ratio` | `ref_sigma_px / sci_psf_sigma_px`, recorded, grading nothing |
| `psf_centroid_offset_x_px`, `psf_centroid_offset_y_px` | the reference PSF stamp's centroid minus the science stamp's |
| `psf_centroid_offset_radial_px` | the radial offset, `sqrt(x² + y²)` of the two (bit 21) |
| `sci_star_sigma_px` | the median sigma of the science image's own stars at the chosen stars' positions |
| `ref_sci_added_variance_px2` | `ref_sigma_px² − sci_star_sigma_px²`, the blur the coadd and the resample added, in px² (bits 19, 20) |

Widths and offsets are in pixels. When the reference PSF measurement
fails, every one of its columns but `sci_psf_sigma_px` is null, except
`refpsf_stars` on too few stars.

## A difference job's quality numbers

The difference job also records these in its manifest's `metrics`, and
the database's `job_metrics` view exposes them. A number the job could not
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

The stars behind `core_fraction`, `ring_fraction` and, when the job takes
them from the reference mosaic's catalog, the registration offset are the
30 brightest that are isolated, clear of the edge and without a hole in the
core: no pixel masked in the science image or uncovered in the reference
within the core radius, 2.5 px, of the star's measured centroid. A star
with one is passed over and the next one down is asked, among the 2,000
brightest. On flight a saturated core is masked, so a saturated star has one
unless its centroid falls clear of the mask.

## The quality gate

The quality gate holds a difference image's alerts back, unsent, when
`infobitssci & [gate] fatal_infobitssci_bit_mask` is nonzero. The shipped
mask, 253952, is bits 13 to 17: the usable fraction, the registration
offset, the S/N 20 fraction, and the core and ring residuals. The other
bits are recorded but hold nothing until the mask includes them. A held
set stays official; nothing is deleted. Each bound reads the difference's
own numbers, never another job's. A difference published before
2026-12-06 has none of bits 13 to 17, so the gate holds none of its sets.
