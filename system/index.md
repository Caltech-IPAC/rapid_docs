# System

The RAPID pipeline processes each Roman science image from the
calibrated L2 file through to the alert packets. The processing of a
single dataset of flight images is as follows.

```{note}
The pipeline design is evolving and subject to change. Pages marked
DRAFT have not yet been reviewed by the RAPID team.
```

## Overview

The input to the pipeline is a calibrated L2 science image, which is one
exposure of one SCA in one filter. Each science image is processed in
the following four steps:

1. **Intake.** Flagged pixels in the science image are masked, the image
   is converted to FITS format, and its sky position is computed.
2. **Reference-image generation.** Earlier science images covering the
   same sky tile in the same filter are coadded to make a reference
   image.
3. **Image differencing.** The reference image is subtracted from the
   science image, sources are detected on the difference image, each
   detection is measured, and detections at the same sky position are
   associated with an object.
4. **Alert production.** Each detection is packaged with the history of
   its object, forced photometry, image cutouts and catalog
   cross-matches, and is sent to the alert stream.

A dataset has a reference date. Science images acquired before the
reference date are used as reference-image inputs, and science images
acquired on or after it are differenced. This ensures that a science
image is never differenced against a reference image that includes it.

## Contents

| Page | Covers |
|---|---|
| [Intake](intake) | The input science image, the pixels masked, the astrometry and its check, the zero point and the limiting magnitude |
| [Reference Images](reference) | Selection of the reference-image inputs, their scaling and coaddition, the reference-image catalogs, the reference-image PSF and the reference-image quality flags |
| [Image Differencing](difference) | The science-image PSF, the image subtraction, source detection and filtering, the real/bogus score, association of detections into objects and the difference-image quality checks |
| [Photometry](photometry) | The flux scale, the photometry of a detection and forced photometry |
| [Alerts](alerts) | The conditions under which an alert is produced, the contents of an alert, and every field of the alert packet |

```{toctree}
:hidden:

intake
reference
difference
photometry
alerts
```
