# Photometry

**Status: DRAFT**

The pipeline reports two kinds of photometry. A detection's photometry
is measured where the source was found on one difference image. Forced
photometry is measured at an object's fixed position on every image
that covers it, whether or not anything was detected there. Both are
reported in nanojanskys.

## The flux scale

Fluxes are measured on the images in DN/s and converted to nJy with the
image's own calibration:

- the image's AB zero point, the magnitude of a source that gives
  1 DN/s, from the L2 file's photometry metadata ([Intake](intake));
- the pixel area map's value at the source's position, a factor near 1
  that corrects for the pixel's true sky area, which varies by up to
  3.3% across a detector.

Every flux in an alert carries the zero point and the pixel area factor
that were used, so the conversion can be undone or redone. A flux `f`
in nJy corresponds to an AB magnitude of `31.4 − 2.5 log10(f)`.

A difference image is on the flux scale of the new image it was made
from, so a difference flux uses that image's zero point.

## Photometry of a detection

A detection's flux is a PSF fit on the difference image at the
detection's position, with the oversampled science PSF
([Image differencing](difference.md#the-science-psf)). The fit returns
the flux and its uncertainty, the reduced chi-square, the number of
pixels used and a set of flags. The detection's signal-to-noise ratio
is the fitted flux over its uncertainty.

SExtractor's 3 pixel aperture flux is reported beside the fit. Where
the fit gave no finite flux, the aperture flux and its uncertainty
stand in for the PSF flux, and the fit's flags read 0.

A detection on the negative difference is a source that is fainter than
in the reference. Its flux is measured on the negated image, and the
alert marks it as negative.

## Forced photometry

For each object that raises an alert, the pipeline measures PSF
photometry at the object's founding position
([Image differencing](difference.md#objects)) on every image of the
previous 30 days whose footprint contains that position, whichever
field the image is centred on. Each image gives one row with two
fluxes:

- the flux on the **difference image**, measured with the difference
  image's uncertainty map: the object's change relative to the
  reference;
- the flux on the **background-subtracted new image**: the total flux
  at the position, the reference's included.

Both fits use the oversampled science PSF. The difference image's PSF
is the science PSF, because the subtraction runs without
cross-convolution.

An alert reuses the forced measurements that earlier alerts of the same
object already made and measures only the images they do not hold.

Forced photometry is made for objects that alert. Forced photometry at
an arbitrary list of sky positions is not available.
