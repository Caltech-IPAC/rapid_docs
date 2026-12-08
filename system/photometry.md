# Photometry

**Status: DRAFT**

Two kinds of photometry are produced by the RAPID pipeline. Detection
photometry is measured at the position where a source was detected on a
single difference image. Forced photometry is measured at the fixed
position of an object on every science image that covers it, regardless
of whether a source was detected there. Both are reported in units of
nJy.

## Flux Scale

Fluxes are measured on the images in units of DN/s, and are converted
to nJy using the calibration of the image on which they were measured:

- The AB zero point of the science image, which is the magnitude of a
  source that gives 1 DN/s, from the photometry metadata of the L2 file
  (see [Intake](intake)).
- The value of the pixel area map (PAM) at the source position, which
  is a factor near 1 that corrects for the actual sky area of the
  pixel. The pixel area varies by up to 3.3% across an SCA.

Every flux in an alert packet is accompanied by the zero point and the
PAM factor that were used, so that the conversion can be reversed or
redone. A flux `f` in nJy corresponds to an AB magnitude of
`31.4 − 2.5 log10(f)`.

Note that a difference image is on the flux scale of the science image
from which it was made, and so the zero point of that science image is
used for difference-image fluxes.

## Photometry of a Detection

The flux of a detection is computed from a PSF fit on the difference
image at the position of the detection, using the oversampled
science-image PSF (see
[Image Differencing](difference.md#the-science-psf)). The outputs of the
fit are the flux and its uncertainty, the reduced chi-square, the number
of pixels used and a set of fit flags. The signal-to-noise ratio of the
detection is the fitted flux divided by its uncertainty.

The SourceExtractor flux in a 3-pixel aperture is also reported. In
cases where the PSF fit did not return a finite flux, the aperture flux
and its uncertainty are substituted for the PSF-fit flux, and the fit
flags are set to 0.

A detection on the negative difference image corresponds to a source
that is fainter than in the reference image. Its flux is measured on the
negative difference image, and it is marked as negative in the alert
packet.

## Forced Photometry

For each object for which an alert is produced, PSF-fit photometry is
computed at the founding position of the object (see
[Image Differencing](difference.md#objects)) on every science image from
the previous 30 days whose footprint contains that position, regardless
of the sky tile on which the image is centered. There is one record per
science image, with two fluxes:

- The flux on the **difference image**, computed with the
  difference-image uncertainty image. This is the change in the object
  relative to the reference image.
- The flux on the **background-subtracted science image**. This is the
  total flux at the position, including the flux in the reference image.

Both fits use the oversampled science-image PSF. Note that the
difference-image PSF is the same as the science-image PSF, because SFFT
is run without cross-convolution.

Forced-photometry measurements that were made for earlier alerts of the
same object are reused, and only the science images not already measured
are processed.
