# Quality Flags

Each reference image and each difference image carries an InfoBits
mask: one bit per quality check, set when the check fails. A
measurement that could not be made sets no bit. The image's FITS header
holds the mask as `INFOBITS`, with each bit's definition and threshold
beside it.

## A Reference Image's InfoBits

Every newly generated reference image is evaluated in the
[reference-image](../system/reference) step.
The thresholds are provisional, set loose enough that a normal
reference raises no bit. A reference with a fatal bit is not
differenced against. Bits not listed are reserved.

| Bit | Value | Set when | Threshold | Fatal |
|---|---|---|---|---|
| 0 | 1 | the mosaic's median background is high | above 1.0 DN/s | |
| 1 | 2 | the robust pixel noise, 0.5 (p84 − p16), is high | above 0.1 DN/s | |
| 2 | 4 | too many of the covered pixels are NaN or saturated | more than 65 percent | yes |
| 3 | 8 | the mode of the point sources' FWHM in the SourceExtractor catalog is large | above 1.0 arcsec | |
| 4 | 16 | the 90th percentile of the same sources' FWHM is large | above 2.0 arcsec | |
| 5 | 32 | the limiting magnitude from the PSF-fit catalog's flux uncertainties is bright | below 15.0 mag | yes |
| 6 | 64 | the limiting magnitude from the background noise and the PSF is bright | below 15.0 mag | |
| 7 | 128 | the PSF-fit catalog has too few sources | fewer than 10 | yes |
| 8 | 256 | the SourceExtractor catalog has too few sources | fewer than 10 | yes |
| 10 | 1024 | the robust spread of the coadded images' zero points is large | above 3.5 mag | |
| 16 | 65536 | the PSF-fit catalog could not be made | | yes |

Pixel values are in DN/s at the filter's reference zero point, and
both limiting magnitudes are at S/N 5.

## A Difference Image's InfoBits

Every difference image is evaluated in the
[image-differencing](../system/difference) step.
Bits 0 to 5 say that a catalog could not be made, bits 6 to 10 describe
the science image, and bits 11 to 17 the subtraction.

| Bit | Value | Set when |
|---|---|---|
| 0, 1 | 1, 2 | ZOGY's positive, negative SourceExtractor catalog was not made |
| 2, 3 | 4, 8 | SFFT's positive, negative SourceExtractor catalog was not made |
| 4, 5 | 16, 32 | the naive difference image's positive, negative SourceExtractor catalog was not made; never set, because the naive difference image is not made |
| 6 | 64 | the science image's median is above 1 DN/s |
| 7 | 128 | its robust pixel noise, 0.5 (p84 − p16), is above 0.1 DN/s |
| 8 | 256 | more than 10 percent of its finite pixels are at or above the saturation level |
| 9 | 512 | its point-source FWHM is above 5 arcsec |
| 10 | 1024 | its 5σ limiting magnitude is brighter than 22 mag |
| 11 | 2048 | SFFT's positive SourceExtractor catalog has fewer than 1,000 detections |
| 12 | 4096 | the resampled reference's PSF could not be measured from its stars |
| 13 | 8192 | the usable fraction, the pixels that are finite and covered by the reference, is below 0.9 |
| 14 | 16384 | the registration offset between the science image and the reference is above 0.25 pixel |
| 15 | 32768 | the kept positive detections above PSF-fit S/N 20 are more than 0.32 of the positive SourceExtractor detections, judged when there are at least 100 |
| 16 | 65536 | the core residual at bright stars is beyond ±0.025 of their flux |
| 17 | 131072 | the ring residual at bright stars is beyond ±0.015 of their flux |

## The Checks That Hold Alerts Back

A difference image's alerts are not sent when any of bits 13 to 17 is
set. The difference image and its catalogs are kept either way. How
each of the five is measured, and the recorded values the bounds come
from, are on the
[Image differencing](../system/difference.md#quality-checks) page.
