# Source Detection and Photometry

**Status: DRAFT**

Sources are detected on the SFFT difference image of each science image
(see [Image Differencing](difference)). Each detection is measured and
scored, and detections at the same sky position are associated together
and with prior detections as an astronomical object.

## The Oversampled PSF

The science-image PSF is available in two forms (see
[Image Differencing](difference.md#the-science-psf)). The oversampled
form is the same effective PSF as the phase-averaged form, at three
times the sampling of the SCA pixels and without the average over
sub-pixel phase. With an oversampled model, a fit can evaluate the PSF
at the position of the source within its pixel. It is used for all PSF
fits to individual sources on the SFFT difference image, namely the fit
at each detection, the SFFT PSF-fit catalogs and
[forced photometry](forced-photometry). The ZOGY PSF-fit catalogs are
fitted with the ZOGY difference-image PSF.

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

Source detection is also performed with PhotUtils DAOStarFinder,
with an upper limit on sharpness of 1.8. Masked
pixels are filled from their neighbors so that a source adjacent to a
masked pixel is still found. A filled value is never used in the fit
itself and a source whose peak pixel is masked is still missed.



## Source Photometry

The flux of a detection is computed from a PSF fit on the positive and negative difference
images, starting from the SourceExtractor position of the detection and
with the position free, using the oversampled
science-image PSF (see [above](#the-oversampled-psf)). The outputs of the
fit are the flux and its uncertainty, the fitted position, the reduced
chi-square, the number of pixels used and a set of fit flags. The
signal-to-noise ratio of the detection is the fitted flux divided by its
uncertainty.

The SourceExtractor flux in an aperture of 3 pixels in diameter is also
reported. In cases where the PSF fit did not return a finite flux or
signal-to-noise ratio, the aperture flux
and its uncertainty are substituted for the PSF-fit flux, and the fit
flags are set to 0.

Photutils is also used to perform PSF photometry on the sources detected with
DAOStarFinder providing an independent detection catalog.

## The Real/Bogus Score

Each source detection is scored by RuBR-AT, which is a classifier that takes
the measurements of the detection and cutouts of the science, reference
and difference images as input and outputs a score from 0
(bogus) to 1 (real).

```{note}
The model was trained on SFFT difference images of simulated data, for
positive sources made with previous versions of the RAPID pipeline. As
more on-orbit data is acquired with survey quality, calibration reference
files are refined, and the RAPID pipeline development becomes stable, the
model will be retrained. For this reason, the threshold of the model for classifying a
detection as real is 0.5134 is not currently used by the pipeline.
Only detections with a score of 0 or below
are dropped. The score, the threshold, and the model version are
included in every alert packet so that the user can apply the cut.
```

## Objects

Each source detection is associated with an object, which is the record of all
detections at a given sky position. Detections with clean
SourceExtractor flags are matched against
the existing objects. A detection
is associated with every object within 0.055 arcsec of it, corresponding to
half of an SCA pixel. A detection with no match creates a new
object. The position of an object is the position of its first detection and it is the position
at which [forced photometry](forced-photometry) is computed.

## Flux Scale

Fluxes are measured on the images in units of DN/s. Fluxes are converted
to nJy during alert production using:
- The AB zero point of the science image from the photometry metadata of the L2 file
  (see [Intake](intake)).
- The value of the pixel area map (PAM) calibration reference file
  at the source position, which
  is a factor near 1 that corrects for the actual sky area of the
  pixel.

 A flux `f` in nJy corresponds to an AB magnitude of
`31.4 − 2.5 log10(f)`.

Note that a difference image is on the flux scale of the science image
from which it was made, and so the zero point of that science image is
used for difference-image fluxes.
