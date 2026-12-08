# Intake

**Status: DRAFT**

Intake prepares one calibrated Roman image for the rest of the
pipeline. It masks the pixels the calibration flags as unusable,
converts the image to FITS with a WCS the downstream tools read, and
records where the image falls on the sky and how deep it is.

## The input image

The input is a Level 2 (L2) image from Roman's Science Operations
Center: one exposure of one Wide Field Instrument detector in one
filter, calibrated by romancal and delivered as an ASDF file. The
pipeline takes the guided exposures of a program from MAST. Each file
carries its science array with uncertainty and data-quality arrays, a
generalized WCS fitted to Gaia, and its photometric calibration.

The file's name states its program, pass, visit, exposure, detector and
filter. Intake checks these against the file's own metadata and stops
on a contradiction.

## Masked pixels

Pixels that carry any of these data-quality flags are set to NaN in the
science, uncertainty and variance arrays, so nothing downstream
measures them:

| Flag | Meaning |
|---|---|
| DO_NOT_USE | the calibration marks the pixel unusable |
| SATURATED | the pixel saturated during the exposure |
| DEAD | dead pixel |
| HOT | hot pixel |
| WARM | warm pixel |
| NONLINEAR | highly nonlinear response |
| NO_LIN_CORR | no linearity correction available |
| UNRELIABLE_FLAT | the flat field at the pixel is unreliable |
| OTHER_BAD_PIXEL | another bad pixel |

On early flight frames SATURATED marks 0.001% to 0.002% of a frame, the
cores of saturated stars, whose fluxes would otherwise be wrong.

Detector WFI12 has a guide-window ghost that the data-quality array
does not flag: a box of near-zero signal at fixed columns, in the rows
of the guide window, on every exposure whether or not the detector is
guiding. Intake sets that box, 24 columns wide and 432 pixels in all,
to NaN as well.

## Conversion

The image is written as a multi-extension FITS file. The science array
is stored in DN, and the difference step converts it to DN/s. The
file's generalized WCS is replaced by a FITS WCS with a fifth-order SIP
distortion polynomial fitted to it, held to within 0.1 pixel. On a real
file the fitted WCS reproduces the original to better than 10^-5 arcsec
at the centre and corners.

The exposure's mid-time is taken from the file's metadata and stored
with the image. It is the time every later measurement on the image
carries.

## Photometric calibration

The image's zero point is the one in its own photometry metadata: the
AB magnitude of a source that gives 1 DN/s.

That zero point assumes every pixel covers the detector's nominal sky
area. The true area varies across a detector, by 2.5% on WFI01 and 3.3%
on WFI16. STScI's pixel area map holds each pixel's area relative to
the nominal one, one map per detector for all filters. Intake records
which map applies to the image, by detector and exposure date, and the
alert step multiplies each flux by the map's value at the source's
position ([Photometry](photometry)).

## Limiting magnitude

Intake measures the image's 5σ point-source limiting magnitude from its
background noise, clipped at 3σ, and the science PSF of its filter and
detector ([Image differencing](difference.md#the-science-psf)).

## Position on the sky

From the WCS, intake derives the image's centre and four corners, the
[field](../reference/tiling) its centre falls in, every field the image
overlaps (less a 25 pixel border), and the HEALPix indexes of its
centre. The list of overlapped fields decides which reference images
the image can contribute to.

## The astrometric check

Intake compares the image's WCS with Gaia DR3. It carries each isolated
Gaia star on the frame to the exposure's mid-time by its proper motion,
predicts its pixel position through the WCS, and records the median
offset between the measured and predicted positions with the number of
stars used. The offset is a check on every image. It corrects nothing.

The proper motions matter: at Gaia DR3's 2016.0 epoch the same
comparison on early flight frames read up to 0.56 pixel in y, almost
all of it stellar motion. With the stars propagated, the median offsets
were −0.09 to −0.05 pixel in x and −0.06 to −0.04 pixel in y.
