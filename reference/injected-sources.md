# Injected Sources

**Status: current**

Source injection is used to test the RAPID pipeline. Artificial point
sources of known position and brightness are added to science images,
the images are processed in the same way as any others, and the
detections, photometry and alerts that result are compared with what
was injected. Note that injection is not a step of the pipeline and images
with injected sources are not a standard data product.

The sources are added to copies of the calibrated L2 science images
before the intake step. Each source is rendered from the oversampled
science-image PSF for the filter and SCA of the image (see
[Source Detection and Photometry](../system/detection.md#the-oversampled-psf)),
at its own position within the pixel.

The sources are taken from a catalog that gives each one a sky position
and a magnitude in the reference-image epochs, in the science-image
epochs, or in both. A source that is present only in the science-image
epochs is a transient, and a source that is present in both with
different magnitudes is a variable star. A catalog of every source as
it was rendered, with its pixel position, magnitude and flux, is kept as
the truth for the comparison.

