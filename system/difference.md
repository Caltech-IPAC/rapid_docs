# Image Differencing

**Status: current**

In the image-differencing step, the reference image for a given sky tile
is subtracted from a science image. Each science image is associated with the sky
tile closest to the center of the image. That sky tile is used to select the reference frame.
There are difference-image products (see [products](products.md)) from two different methods, SFFT and ZOGY. Only the SFFT difference image is used for source detection
and alert production.

## The Science PSF

The science-image PSF is taken from a precomputed PSF library, computed from on-orbit observations, which has
one effective PSF per filter and SCA. Each PSF is available in two
forms.

The **phase-averaged** form is the PSF of the science image sampled at the SCA
pixel scale. The phase-averaged PSF is the
average of the effective PSF over all centroid phases (with respect to the center of the pixel). It is therefore somewhat broader, with a lower peak, than the image of any single star
that is centered on a pixel. This PSF that is
used by SFFT and ZOGY and it is the PSF of the SFFT difference image.

The **oversampled** form is used for PSF fits to individual sources (see
[Source Detection and Photometry](detection.md#the-oversampled-psf)).

## Preparation of the Images

The science image is converted to units of DN/s, and an associated
uncertainty image is computed from a gain and read-noise model.
The reference image, its coverage map and its uncertainty image are
resampled onto the pixel grid of the science image with SWarp. The
background is then estimated and subtracted from both the science image
and the resampled reference image.

Gain matching puts the reference image on the flux scale of the science
image. Source Extractor is run on both images and the resulting catalogs
matched to measures the residual positional offset between the two
images. The reference image is then shifted by the median offsets.

```{Note}
Note that all difference images are on the flux scale of the science
image.
```
## Image Subtraction

### SFFT

SFFT fits a convolution kernel that
matches the reference image to the science image, and then subtracts.
SFFT is run without cross-convolution, and so the PSF of the SFFT
difference image is the science-image PSF. The kernel is fitted on the
pixels of detected point sources.

### ZOGY

ZOGY is run on the same prepared images as a second, independent image
subtraction. The ZOGY difference image, SCORR image and catalogs are
kept for comparison purposes. No alerts are produced from them.

### Masking and Negative Difference Images

Each difference image is masked where the resampled coverage of the
reference image is below 0.5. The NaN pixels of the inputs science and reference
images are propogated into the difference image. A negative difference image (reference image minus science
image) is also made in each case, so that sources that have faded can be
detected in the same way as sources that have brightened. There is an
associated uncertainty image for each difference image.

## Quality Checks

Every difference image is evaluated, and the results are stored with the
difference image as its InfoBits (see
[Quality Flags](../reference/quality)). The checks cover whether each
catalog could be made, the background level, pixel noise, saturation,
FWHM and limiting magnitude of the science image, the number of
detections, whether the PSF of the resampled reference image could be
measured, from how many stars, and how its width and centroid compare
with the science image's, residuals in the difference image, number of unusable pixels,
and mis-registration between the reference and science image.
These checks do not prevent a difference image from being made but can
prevent alerts from being published to the Kafka stream.
