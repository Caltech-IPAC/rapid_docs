# System

These pages describe what the RAPID pipeline does to a Roman image on
its way to an alert: the measurements it makes, the choices behind
them, and the numbers a reader of the data needs. They describe the
processing of one dataset of flight images. How the pipeline is run and
operated is not covered here.

Each calibrated Roman image is one exposure of one detector in one
filter. The pipeline takes it through four steps.

1. **Intake** masks the image's flagged pixels, converts it to FITS and
   places it on the sky.
2. **Reference** coadds earlier images of the same sky and filter into
   a reference image for each field.
3. **Difference** subtracts the reference from each new image, detects
   what changed, measures each detection and groups detections at one
   position into an object.
4. **Alerts** packages each detection with its object's history, forced
   photometry, cutouts and catalog matches, and sends it to the alert
   stream.

A date divides a dataset's images in two. Images taken before it build
the references, and images taken on or after it are differenced, so no
image is subtracted from a reference that contains it.

| Page | Covers |
|---|---|
| [Intake](intake) | The input image, the pixels masked, the astrometry and its check, the zero point and the limiting magnitude |
| [Reference images](reference) | Which images a reference is built from, their scaling and coaddition, the reference catalogs, the reference PSF and the reference's grade |
| [Image differencing](difference) | The science PSF, the subtraction, detection and its cuts, the real/bogus score, association into objects and the difference's quality checks |
| [Photometry](photometry) | The flux scale, the photometry of a detection and forced photometry |
| [Alerts](alerts) | What triggers an alert, what it carries, and every field of the alert packet |

```{toctree}
:hidden:

intake
reference
difference
photometry
alerts
```
