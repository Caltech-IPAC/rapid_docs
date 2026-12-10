# Source Detection and Photometry

**Status: DRAFT**

Sources are detected on the SFFT difference image of each science image
(see [Image Differencing](difference)). Each detection is measured and
scored, and detections at the same sky position are associated with an
object. The photometry described on this page is measured at the
position where a source was detected on a single difference image.
Photometry at the fixed position of an object on every science image
that covers it is described in [Forced Photometry](forced-photometry).

## Detection

SourceExtractor is run on the SFFT positive and negative difference
images. The resulting detections, of both signs, are the candidates for
alerts. The following are computed for each detection:

- **Pixel statistics** on a 5 x 5 pixel stamp, after subtraction of a
  local background (64-pixel mesh). `sumrat` is the sum of the pixel
  values in the stamp divided by the sum of their absolute values, after
  a 3 x 3 median filter. It is near 1 for a real positive source and
  near 0 for noise or a dipole. `nneg` and `nbad` are the numbers of
  negative and unusable pixels in the stamp.
- **Shape parameters**: the SourceExtractor windowed position and axes
  and, for the detections that are fitted, the DAOFIND sharpness and two
  roundness statistics.
- **Photometry**: an aperture flux and a PSF-fit flux (see
  [below](#photometry-of-a-detection)).
- **Real/bogus score** (see [below](#the-realbogus-score)).

A detection is kept if all of the following conditions are met:

| Quantity | Condition |
|---|---|
| Distance from the image edge | > 2 pixels |
| `sumrat` | > 0.4 |
| S/N in the 3-pixel-diameter aperture | > 5 |
| Real/bogus score, if available | > 0 |

The conditions are applied in the order listed. The PSF fit is done for
the detections that pass the first three conditions, and the real/bogus
score, which takes the results of the fit as input, is computed and
applied last. A condition is not applied to a detection for which the
quantity is not finite.

PhotUtils PSF-fit catalogs are also made from the SFFT positive and
negative difference images (DAOStarFinder, with an upper limit on
sharpness of 1.8), and are kept as files. For the star finder, masked
pixels are filled from their neighbors so that a source adjacent to a
masked pixel is still found. A filled value is never used in the fit
itself. Note that a source whose peak pixel is masked is still missed.

## Photometry of a Detection

The flux of a detection is computed from a PSF fit on the difference
image, starting from the SourceExtractor position of the detection and
with the position free, using the oversampled
science-image PSF (see
[Image Differencing](difference.md#the-science-psf)). The outputs of the
fit are the flux and its uncertainty, the fitted position, the reduced
chi-square, the number of pixels used and a set of fit flags. The
signal-to-noise ratio of the detection is the fitted flux divided by its
uncertainty.

The SourceExtractor flux in an aperture of 3 pixels in diameter is also
reported. In cases where the PSF fit did not return a finite flux or
signal-to-noise ratio, the aperture flux
and its uncertainty are substituted for the PSF-fit flux, and the fit
flags are set to 0.

A detection on the negative difference image corresponds to a source
that is fainter than in the reference image. Its flux is measured on the
negative difference image, and it is marked as negative in the alert
packet.

## The Real/Bogus Score

Each detection is scored by RuBR-AT, which is a classifier that takes
the measurements of the detection and cutouts of the science, reference
and difference images as input and outputs a score from 0
(bogus) to 1 (real). The threshold of the model for classifying a
detection as real is 0.5134. Detections are not filtered at that
threshold in the pipeline. Only detections with a score of 0 or below
are dropped, and the score, the threshold and the model version are
included in every alert packet so that the user can apply the cut.

```{note}
The model was trained on SFFT difference images of simulated data, for
positive sources. Negative detections are scored on the negative
difference image. The reduced chi-square and the flags of the PSF fit
are among the inputs to the model, and their values change with the
oversampled PSF.
```

## Objects

Each detection is associated with an object, which is the record of all
detections at a given sky position in a dataset. Detections with clean
SourceExtractor flags are grouped by the
[sky tile](../reference/tiling) (field) in which each one falls,
regardless of its location on the science image, and are matched against
the existing objects in that sky tile and its neighbors. A detection
is associated with every object within 0.055 arcsec of it, which is
half of an SCA pixel. A detection with no match founds a new
object at its own position.

The founding position of an object never changes, and it is the position
at which [forced photometry](forced-photometry) is computed. The mean
position of the object and its scatter are computed from the offsets of
its member detections from the founding position. Offsets are used
because the scatter, which is approximately 10^-5 degrees, would be lost
to rounding in sums of the sky coordinates themselves.

Because detections are associated by the sky tile in which they fall,
every accepted detection belongs to an object and can produce an alert,
including a detection near the edge of a science image that is centered
on a different sky tile. Under an earlier rule, in which a detection
outside the sky tile of its science image could only be associated with
an existing object, alerts were produced for 40% of the injected sources
on one SCA footprint, whereas 96% were detected. Under the current rule,
alerts are produced for 97% of the detected sources.

## Flux Scale

Fluxes are measured on the images in units of DN/s, and are converted
to nJy using the calibration of the image on which they were measured:

- The AB zero point of the science image, which is the magnitude of a
  source that gives 1 DN/s, from the photometry metadata of the L2 file
  (see [Intake](intake)).
- The value of the pixel area map (PAM) at the source position, which
  is a factor near 1 that corrects for the actual sky area of the
  pixel.

Note that the zero point assumes that all pixels subtend the nominal
sky area of the SCA. The actual pixel area varies across an SCA, by
2.5% for WFI01 and 3.3% for WFI16. The pixel area map (PAM) from STScI
gives the area of each pixel relative to the nominal area, and there is
one PAM per SCA for all filters. The PAM applicable to the science
image, for the given SCA and exposure date, is recorded in the
[intake](intake) step. Later, during alert production, each flux is
multiplied by the PAM value at the source position.

Every detection and forced-photometry flux in an alert packet is
accompanied by the zero point and the PAM factor that were used, so that the conversion can be reversed or
redone. A flux `f` in nJy corresponds to an AB magnitude of
`31.4 − 2.5 log10(f)`.

Note that a difference image is on the flux scale of the science image
from which it was made, and so the zero point of that science image is
used for difference-image fluxes.
