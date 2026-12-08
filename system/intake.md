# Intake

**Status: DRAFT**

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

The filename gives the program, pass, visit, exposure, SCA and filter.
These are checked against the metadata in the file, and processing of
the file is halted if there is a discrepancy.

## Masked Pixels

Pixels with any of the DQ flags in the following table are set to NaN
in the science, uncertainty and variance arrays, so that they are
excluded from all downstream measurements.

| DQ flag | Definition |
|---|---|
| DO_NOT_USE | Pixel marked unusable by the calibration |
| SATURATED | Pixel saturated during the exposure |
| DEAD | Dead pixel |
| HOT | Hot pixel |
| WARM | Warm pixel |
| NONLINEAR | Highly nonlinear response |
| NO_LIN_CORR | No linearity correction available |
| UNRELIABLE_FLAT | Flat field at the pixel is unreliable |
| OTHER_BAD_PIXEL | Other bad pixel |

For early flight science images, the SATURATED flag is set for 0.001%
to 0.002% of the pixels in an image. These are the cores of saturated
stars, for which the measured fluxes would otherwise be incorrect.

```{note}
SCA 12 (WFI12) has a guide-window ghost that is not flagged in the DQ
array. It is a box of near-zero signal at fixed columns, in the rows of
the guide window, and it is present in every exposure regardless of
whether the SCA is guiding. The box, which is 24 columns wide and
comprises 432 pixels total, is also set to NaN.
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
the image. All subsequent measurements made on the image are assigned
this time.

## Photometric Calibration

The zero point of a science image is taken from the photometry metadata
of its L2 file. It is the AB magnitude of a source that gives 1 DN/s.

Note that this zero point assumes that all pixels subtend the nominal
sky area of the SCA. The actual pixel area varies across an SCA, by
2.5% for WFI01 and 3.3% for WFI16. The pixel area map (PAM) from STScI
gives the area of each pixel relative to the nominal area, and there is
one PAM per SCA for all filters. The PAM applicable to the science
image, for the given SCA and exposure date, is recorded in the intake
step. Later, during alert production, each flux is multiplied by the
PAM value at the source position (see [Photometry](photometry)).

## Limiting Magnitude

The 5-sigma point-source limiting magnitude of the science image is
computed from the background noise, after 3-sigma clipping, and the
science-image PSF for the given filter and SCA (see
[Image Differencing](difference.md#the-science-psf)).

## Sky Position

The following are computed from the WCS: the sky positions of the image
center and four corners, the [sky tile](../reference/tiling) (field)
containing the image center, all sky tiles that the image overlaps
(excluding a 25-pixel border), and the HEALPix indexes of the image
center. The list of overlapped sky tiles determines the reference
images to which the science image can contribute.

## Astrometric Check

The WCS of the science image is compared with Gaia DR3. Each isolated
Gaia star in the image is propagated to the mid-exposure time using its
proper motion, its pixel position is predicted from the WCS, and the
median offset between the measured and predicted positions is recorded,
along with the number of stars used. Note that the offset is computed
as a check for every science image, and that no correction is applied.

Accounting for proper motion is important. At the Gaia DR3 epoch of
2016.0, the same comparison for early flight science images gave
offsets as large as 0.56 pixels in y, almost all of which was due to
stellar motion. With the stars propagated to the mid-exposure time, the
median offsets were −0.09 to −0.05 pixels in x and −0.06 to −0.04
pixels in y.
