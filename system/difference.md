# Image Differencing

**Status: DRAFT**

In the image-differencing step, the reference image for a given sky tile
is subtracted from a science image. Sources are then detected and
measured on the resulting difference image (see
[Source Detection and Photometry](detection)). The inputs are the
science image from the [intake](intake) step, the
[reference image](reference) for the sky tile and filter of the science
image along with its coverage map, uncertainty image and catalog, the
science-image PSF and the reference-image PSF.

There are difference-image products from two different methods, SFFT
and ZOGY. Only the SFFT difference image is used for source detection
and alert production.

## The Science PSF

The science-image PSF is taken from a precomputed PSF library, which has
one effective PSF per filter and SCA. Each PSF is available in two
forms.

The **oversampled** form is the effective PSF at three times the
sampling of the SCA pixels. It is used for all PSF fits to individual
sources on the SFFT difference image, namely the fit at each detection,
the SFFT PSF-fit catalogs and forced photometry. The ZOGY PSF-fit
catalogs are fitted with the ZOGY difference-image PSF. With an oversampled model, the fit can account for
the position of the source within its pixel.

The **phase-averaged** form is the same PSF at the sampling of the SCA
pixels, averaged over the sub-pixel positions of the stars in a field.
It is the PSF of the image as a whole. It is the PSF used by the
image-differencing methods, and it is the PSF of the SFFT difference
image.

The two forms are used for different purposes because an individual
source has a single sub-pixel position, which is not represented by an
average. The following results were obtained for flight science images:

| Test | Phase-averaged PSF | Oversampled PSF |
|---|---|---|
| Recovered flux of bright injected sources, relative to injected flux | 1.02 to 1.045 | 0.99 to 1.01 |
| Reduced chi-square of real stars, up to S/N of 100 | 1.5 to 3.7 | 1.0 to 1.4 |
| Reduced chi-square of real stars, S/N of 100 to 300 | 18 to 19 | 2.4 to 3.2 |

Note that the injected sources were generated from the oversampled PSF,
which favors that form, and so the real stars are the independent test.

## Preparation of the Images

The science image is converted to units of DN/s, and an associated
uncertainty image is computed from a gain and read-noise model. A
SourceExtractor catalog is made from the science image, from which the
FWHM of its point sources is computed. The magnitudes in this catalog
are at the AB zero point of the science image.

The reference image, its coverage map and its uncertainty image are
resampled onto the pixel grid of the science image with SWarp. The
background is then estimated and subtracted from both the science image
and the resampled reference image.

Gain matching puts the reference image on the flux scale of the science
image, and measures the residual positional offset between the two
images. The SourceExtractor catalogs from the two images are matched.
The scale factor for the reference image is the median of the ratios of
the aperture fluxes of the matched sources in the two images, and the
offset is computed from the median of their position differences. If
there are fewer than 20 matched sources, the scale factor is computed
from the zero points of the science image and the reference image
instead, and no offset is applied.
The reference image is then shifted by the median offsets.

Note that all difference images are on the flux scale of the science
image.

## Image Subtraction

### SFFT

The SFFT difference image is the published difference image, and the
one on which sources are detected. SFFT fits a convolution kernel that
matches the reference image to the science image, and then subtracts.
SFFT is run without cross-convolution, and so the PSF of the SFFT
difference image is the science-image PSF. The kernel is fitted on the
pixels of detected sources, excluding the following pixels that would
bias the fit:

- A disc around each bright catalog source.
- All masked pixels (NaN pixels are zero-filled for the fit) and the
  pixels within 2 pixels of a masked pixel.
- Sources with an isophotal area of 2,000 pixels or more, out to twice
  the radius of a circle of that area or 100 pixels, whichever is
  larger. This excludes saturated stars,
  for which the missing core makes the peak appear faint.

Without the last two exclusions, the kernel fit for early flight science
images was dominated by a single saturated star and by the zero-filled
pixels, and the kernel sum was 1.050, compared with 0.997 with the
exclusions applied.

### ZOGY

ZOGY is run on the same prepared images as a second, independent image
subtraction. The ZOGY difference image, SCORR image and catalogs are
kept for comparison purposes. No alerts are produced from them.

### Masking and Negative Difference Images

Each difference image is masked where the coverage of the resampled
reference image is below threshold, and the NaN pixels of the inputs are
restored. A negative difference image (reference image minus science
image) is also made in each case, so that sources that have faded are
detected in the same way as sources that have brightened. There is an
associated uncertainty image for each difference image.

## Quality Checks

Every difference image is evaluated, and the results are stored with the
difference image as its InfoBits (see
[Quality Flags](../reference/quality)). The checks cover whether each
catalog could be made, the background level, pixel noise, saturation,
FWHM and limiting magnitude of the science image, the number of
detections, whether the PSF of the resampled reference image could be
measured, and the following five metrics of the image subtraction
itself:

| Check | Metric | Alerts withheld when |
|---|---|---|
| Usable fraction | Fraction of difference-image pixels that are finite and covered by the reference image | < 0.9 |
| Registration | Median offset between the star centroids in the science image and the resampled reference image [pixels] | > 0.25 |
| Bright fraction | Number of kept positive detections with PSF-fit S/N > 20, divided by the number of all positive SourceExtractor detections (evaluated only when there are at least 100) | > 0.32 |
| Core residual | Difference-image flux within 2.5 pixels of the 30 brightest isolated stars, divided by the reference-image flux of those stars | outside ±0.025 |
| Ring residual | Same as above, between 2.5 and 6 pixels | outside ±0.015 |

For a clean image subtraction, the core and ring residuals are near
zero. A large bright fraction indicates that the subtraction left
residuals at the positions of stars, since few real transients are that
bright. When any of the five checks fails, the difference image and its
catalogs are still kept, but its alerts are not sent.

The thresholds were derived from the results of earlier processing.
Usable fractions for good difference images ranged from 0.94 to 1.0,
registration offsets were at most 0.12 pixels and core residuals were at
most 0.022. For a set of 3,794 difference images, the bright fraction
was at most 0.288, apart from two bad epochs with values of 0.35 and
0.40.
