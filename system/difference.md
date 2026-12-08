# Image differencing

**Status: DRAFT**

The difference step subtracts a field's reference image from one new
image, finds what changed, measures and scores each detection, and
groups detections at one position into an object. Its inputs are the
image as [intake](intake) left it, the [reference](reference) of the
image's field and filter with its coverage and uncertainty maps and its
catalog, the science PSF and the reference PSF.

## The science PSF

The science PSF comes from a precomputed PSF library, with one
effective PSF per filter and detector. Each has two forms.

The **oversampled** form is the effective PSF at three times the
detector's sampling. Every PSF fit to a single source uses it: the fit
at each detection, the PSF-fit catalogs and forced photometry. An
oversampled model lets the fit follow where the source sits within its
pixel.

The **phase-averaged** form is the same PSF at detector sampling,
averaged over the sub-pixel positions of a field's stars. It is the PSF
of the image as a whole: the subtraction methods use it, and it is the
PSF of the published difference image.

The two are used for different jobs because a single source has one
sub-pixel position, which an average does not describe. On flight
frames with injected sources, fits with the phase-averaged PSF read 2%
to 4.5% high on bright sources, and fits with the oversampled PSF
returned 0.99 to 1.01 of the injected flux. The injected sources were
drawn from the oversampled PSF, which favours it, so real stars are the
independent test: their reduced chi-square was 1.0 to 1.4 up to S/N 100
with the oversampled PSF against 1.5 to 3.7 with the phase-averaged
one, and 2.4 to 3.2 against 18 to 19 at S/N 100 to 300.

## Preparing the two images

The new image is converted to DN/s, with an uncertainty image from a
gain and read-noise model. A SExtractor catalog of it gives the FWHM of
its point sources, with magnitudes on the image's AB zero point.

The reference mosaic, its coverage map and its uncertainty map are
resampled onto the new image's pixel grid with SWarp. The background of
the new image and of the resampled reference is then estimated and
subtracted.

Gain matching puts the reference on the new image's flux scale and
measures the residual shift between the two. It matches the SExtractor
catalogs of the two images and takes the reference's scale factor from
the matched sources' fluxes and the shift from their median position
offsets, using the new image's zero point and the mosaic's. With too
few matched sources it falls back to the ratio of the zero points and
no shift. The reference is then shifted by the median offsets. Every
difference image is on the new image's flux scale.

## The subtraction

**SFFT** makes the difference image the pipeline publishes and detects
on. It fits a convolution kernel that matches the reference to the new
image and subtracts. It runs without cross-convolution, so the
difference image's PSF is the science PSF. The kernel is fitted on the
pixels of detected sources, leaving out the pixels that would bias it:

- a disc around each bright catalog source;
- every masked pixel (the NaN pixels are zero-filled for the fit) and
  the pixels within 2 pixels of one;
- sources whose isophotal area is 2,000 pixels or more, out to twice
  the radius of a circle of that area, which catches a saturated star
  whose missing core makes its peak look faint.

Without the last two, the kernel fit on early flight frames was
dominated by a single saturated star and by the zero-filled pixels, and
the kernel's sum came out at 1.050 where 0.997 is found with them.

**ZOGY** runs on the same prepared images as a second, independent
subtraction. Its difference image, score image and catalogs are kept
for comparison. No alert is made from them.

A plain subtraction of the gain-matched reference is also kept as a
diagnostic.

Each difference image is masked where the resampled reference's
coverage is below threshold, and the NaN pixels of the inputs are
restored. A negative copy (reference minus new image) is made of each,
so that sources that faded are detected the same way as sources that
brightened. An uncertainty image goes with each difference.

## Detection

SExtractor is run on SFFT's difference image and on its negative. The
detections it finds, of both signs, are the candidates for alerts. For
each one the pipeline measures:

- **Pixel statistics** on a 5 × 5 pixel stamp, after a local background
  (64 pixel mesh) is removed. `sumrat` is the sum of the stamp's pixels
  over the sum of their absolute values, after a 3 × 3 median filter:
  it is near 1 for a real positive source and near 0 for noise or a
  dipole. `nneg` and `nbad` count the stamp's negative and unusable
  pixels.
- **Shape**: the DAOFIND sharpness and two roundness statistics, and
  SExtractor's windowed position and axes.
- **Aperture flux** in SExtractor's 3 pixel aperture.
- **A PSF fit** with the oversampled science PSF, giving the flux, its
  uncertainty, the fitted position, the reduced chi-square and the
  fit's flags.
- **A real/bogus score** ([below](#the-realbogus-score)).

A detection is kept when it lies more than 2 pixels from the image's
edge, its `sumrat` is above 0.4, its 3 pixel aperture S/N is above 5,
and its real/bogus score, when it has one, is above 0. The PSF fit is
made on the kept detections.

PSF-fit catalogs of the difference image and its negative are also
made with photutils (DAOStarFinder, sharpness ceiling 1.8) and kept as
files. The finder sees masked pixels filled from their neighbours so
that a source beside a masked pixel is still found, and the fit itself
never uses a filled value. A source whose own peak pixel is masked is
still missed.

## The real/bogus score

Each detection is scored by RuBR-AT, a classifier that takes the
detection's measurements and returns a score from 0 (bogus) to 1
(real). The model's own threshold for calling a detection real is
0.5134. The pipeline does not cut at that threshold: it drops only
detections scored 0 or below, and every alert carries the score, the
threshold and the model's version so that a consumer can make the cut.

The model was trained on SFFT differences of simulated images, on
positive sources. Negative detections are scored on the negated
difference image. The fit's chi-square and flags are among the model's
inputs and shift with the oversampled PSF, so the model is to be
retrained on data processed this way.

## Objects

A detection is associated with an object: the pipeline's record of
everything detected at one position in a dataset. Detections with clean
SExtractor flags are grouped by the [field](../reference/tiling) each
falls in, wherever that is on its image, and matched against the
objects already known in that field and its neighbours. A detection
within 0.055 arcsec of an object, half a detector pixel, joins it. A
detection that matches nothing founds a new object at its own position.

An object's founding position never moves, and it is where forced
photometry is measured. The object's mean position and its scatter are
computed from its members' offsets from the founding position. Offsets
are used because the scatter, about 10^-5 degrees, would be lost to
rounding in sums of raw coordinates.

Associating by the field a detection falls in means that every accepted
detection belongs to an object and can raise an alert, including one
near the edge of an image centred on another field. Under an earlier
rule, where a detection outside its image's own field could only join
an existing object, 40% of injected sources on one detector footprint
were alerted while 96% were detected; under the present rule 97% of
the detected are alerted.

## Quality checks

Each difference is graded, and the grade travels with the difference
image as its InfoBits ([Quality flags](../reference/quality)). The
checks cover whether each catalog could be made, the new image's
background, noise, saturation, FWHM and limiting magnitude, and five
measurements of the subtraction itself:

| Check | Measurement | Alerts held when |
|---|---|---|
| usable fraction | pixels of the difference that are finite and covered by the reference | below 0.9 |
| registration | median offset between the new image's and the resampled reference's star centroids | above 0.25 pixel |
| bright fraction | kept positive detections above PSF-fit S/N 20, over all positive SExtractor detections (judged when there are at least 100) | above 0.32 |
| core residual | difference flux within 2.5 pixels of the 30 brightest isolated stars, over the stars' reference flux | beyond ±0.025 |
| ring residual | the same between 2.5 and 6 pixels | beyond ±0.015 |

A clean subtraction leaves the core and ring residuals near zero. A
large bright fraction means the subtraction left residuals at the
stars, since few real transients are that bright. When any of the five
fails, the difference image and its catalogs are still kept and its
alerts are not sent.

The bounds come from recorded runs. Healthy differences had usable
fractions from 0.94 to 1.0, registration offsets of at most 0.12 pixel
and core residuals of at most 0.022. Over 3,794 differences the bright
fraction was at most 0.288, apart from two bad epochs at 0.35 and 0.40.
