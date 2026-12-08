# Products and formats

This page lists what each step of the pipeline makes, a placeholder
until RAPID publishes products. What reaches users, and where, is on
[Access](access).

Every FITS image the pipeline keeps is gzipped (`.fits.gz`).

| Step | What it makes | Format |
|---|---|---|
| [Intake](../system/intake) | One calibrated L2 image converted to FITS, with its flagged pixels set to NaN | gzipped FITS |
| [Reference](../system/reference) | A field's reference image in one filter: the mosaic, its coverage map and its uncertainty map, 9,100 pixels square at 0.11 arcsec per pixel, north up, centred on the field's [tile](tiling); the mosaic's SExtractor catalog; the PSF-fit catalog with its residual image; the reference PSF used | gzipped FITS; SExtractor text catalog; PSF-fit catalog as text and Parquet |
| [Difference](../system/difference) | One image minus its reference. SFFT's difference image with its uncertainty, its coverage mask and its PSF; the background-subtracted new image and the resampled, gain-matched reference that the cutouts are cut from; SFFT's SExtractor and PSF-fit catalogs, positive and negative. ZOGY's difference, score image and catalogs and the plain subtraction are kept beside them as diagnostics | gzipped FITS; SExtractor text catalogs; PSF-fit catalogs as Parquet |
| [Alerts](../system/alerts) | The alert packets of one difference image, in one file, with an index of the packets, the forced photometry they carry and their catalog matches | Avro, schema 00.09; Parquet |

Each alert is also sent to the alert stream as one message.

## Fluxes and identifiers

The fluxes in the alert packets are in nJy, each calibrated with its
own image's AB zero point (the magnitude of 1 DN/s) and the value of
the image's pixel area map at the source
([Photometry](../system/photometry)). The catalogs keep instrumental
fluxes, in DN/s.

Images and catalogs carry the pipeline's own identifiers beside the
Roman observation identifiers: one for the exposure, the same for all
18 detectors of the exposure; one for each L2 image, reference image
and difference image; and the `field`, the [sky tile](tiling) an image
is centred on.
