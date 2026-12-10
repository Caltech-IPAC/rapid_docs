# RAPID Pipeline

The RAPID pipeline processes each Roman science image from the
calibrated level 2 (L2) file through to the alert packets.

```{note}
The pipeline design is evolving and subject to change. Pages marked
DRAFT have not yet been reviewed by the RAPID team.
```

## Overview

The input to the pipeline is a calibrated L2 science image, which is one sensor chip assembly (SCA; aka detector) of one exposure in one filter.
Each science image is processed in the following four steps:

1. [**Intake:**](intake) Flagged pixels in the science image are masked and the image
   is converted to FITS format
2. [**Reference-image generation:**](reference) Earlier science images covering the
   same sky tile in the same filter are coadded to make a reference
   image
3. [**Image differencing:**](difference) The reference image is subtracted from the
   science image
4. [**Source Detection**](detection) sources are detected on the difference image and photometry measured. Detections across multiple epochs and filters at the same sky position are associated with a single object.
5. [**Alert production:**](alerts) Each detection is packaged with the history of
   its object, forced photometry, image cutouts and catalog
   cross-matches, and is sent to the alert stream.

```{toctree}
:hidden:

intake
reference
difference
detection
alerts
forced-photometry
injected-sources
```
