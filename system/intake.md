# Intake

**Status: current**

The intake step prepares a calibrated Roman science image for the
downstream pipeline steps. Pixels flagged as unusable by the
calibration are masked, the image is converted to FITS format with a
WCS that the downstream software can read, and the sky position and
depth of the image are computed.

## Input Science Image

The input is a Level 2 (L2) science image from the Roman Science
Operations Center (SOC). It is one exposure of one SCA of the Wide
Field Instrument (WFI) in one filter, calibrated by `romancal` and
delivered as an ASDF file. The guided exposures of a given program are
downloaded from MAST. Each file contains the science image with its
associated uncertainty and data-quality (DQ) arrays, a generalized WCS
that has been fitted to Gaia, and the photometric calibration.

## Masked Pixels

Pixels with any of the DQ flags in the following table are set to NaN
in the science, uncertainty and variance arrays, so that they are
excluded from all downstream measurements. The flags are the Roman
pixel DQ flags, which are defined on the
[Data Quality Information](https://roman-docs.stsci.edu/data-handbook/wfi-data-levels-and-products/data-quality-information)
page of the Roman documentation (RDox).

| Bit | Value | DQ flag | Definition |
|---|---|---|---|
| 0 | 1 | DO_NOT_USE | Pixel marked unusable by the calibration |
| 1 | 2 | SATURATED | Pixel saturated during the exposure |
| 10 | 1024 | DEAD | Dead pixel |
| 11 | 2048 | HOT | Hot pixel |
| 12 | 4096 | WARM | Warm pixel |
| 16 | 65536 | NONLINEAR | Highly nonlinear response |
| 20 | 1048576 | NO_LIN_CORR | No linearity correction available |
| 25 | 33554432 | UNRELIABLE_FLAT | Flat field at the pixel is unreliable |
| 30 | 1073741824 | OTHER_BAD_PIXEL | Other bad pixel |

The sum of these values, 1108417539, is the bitmask that is applied to
the DQ array.

```{note}
SCA 12 (WFI12) has a guide-window ghost that is not flagged in the DQ
array. It is a box of near-zero signal at fixed columns, in the rows of
the guide window, and it is present in every exposure regardless of
whether the SCA is guiding. The box, which is 24 columns wide and
spans the rows of the guide window plus two more, is also set to NaN.
```

## Conversion to FITS

The science image is written as a multi-extension FITS file. The image
data are stored in units of DN, and are converted to DN/s in the
image-differencing step. The generalized WCS is replaced by a FITS WCS
with a fifth-order SIP distortion polynomial, which is fitted to the
generalized WCS with a tolerance of 0.1 pixels. For a flight science
image, the fitted WCS reproduces the original to better than 10^-5
arcsec at the image center and corners.

The mid-exposure time is taken from the file metadata and stored with
the image. It is the observation time reported for each detection
and forced-photometry measurement made on the image.

## Photometric Calibration

The zero point of a science image is taken from the photometry metadata
of its L2 file. It is the AB magnitude of a source that gives 1 DN/s.

## Limiting Magnitude

The 5-sigma point-source limiting magnitude of the science image is
computed from the background noise, after 3-sigma clipping, and the
science-image PSF for the given filter and SCA (see
[Image Differencing](difference.md#the-science-psf)).

## Sky Position

The RAPID pipeline divides the sky into fixed [sky tiles](../reference/tiling) and calls each one a field.
The following are computed from the WCS: the sky positions of the image
center and four corners, the field
containing the image center, all sky tiles that the image overlaps
(excluding a 25-pixel border), and the HEALPix indexes of the image
center.

## Astrometric Check

The WCS of each science image is checked. The median offset between every isolated
Gaia star in the image and its pixel position calculated and recorded
along with the number of stars used.