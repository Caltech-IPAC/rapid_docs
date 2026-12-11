# Products and Formats

**Status: current**

The products written by each step of the RAPID pipeline are listed in
the tables below.

Notes on the tables below:
- Each filename is shown with its path within the attempt directory of
the step that wrote it. A name with no directory in front of it is at
the top level of the attempt directory.
- Every FITS file is stored gzipped, with `.gz`
added to the name shown.
- `<image>` stands for the name of the science image
-  A name written with `[_negative]` in its
name corresponds to the negative difference image. The equivalent filename
without `[_negative]` corresponds to the positive difference image.
- The fluxes in the alert packets are in nJy
(see [Source Detection and Photometry](detection.md#flux-scale) for more details).
- The catalogs are instrumental fluxes in DN/s.

## Reference

One set for each field and filter ([Reference images](reference)).

| Filename | Description |
|---|---|
| `ref/awaicgen_output_mosaic_image.fits` | Reference image: the coadded mosaic, 9,100 pixels square at 0.11 arcsec per pixel, north up, centered on the field's [tile](../reference/tiling) |
| `ref/awaicgen_output_mosaic_cov_map.fits` | Coverage map of the reference image: the number of input images at each pixel |
| `ref/awaicgen_output_mosaic_uncert_image.fits` | Uncertainty image of the reference image |
| `ref/awaicgen_output_mosaic_refimsexcat.txt` | SourceExtractor catalog of the reference image, with AB magnitudes on the mosaic's zero point |
| `ref/refimage_psf.fits` | Reference PSF used for the PSF-fit catalog |
| `ref/refimage_psfcat.txt` | PhotUtils PSF-fit photometry catalog of the reference image, as space-delimited text |
| `ref/refimage_psfcat_finder.txt` | PhotUtils star-finder catalog of the reference image, as space-delimited text |
| `ref/refimage_psfcat.parquet` | The PSF-fit photometry and star-finder catalogs combined, as Parquet |
| `ref/refimage_psfcat_residual.fits` | Residual image of the PSF fits: the reference image with the fitted sources subtracted |
| `refimages.parquet` | One row for the reference image: its identifiers, filename, status and quality InfoBits ([Quality flags](../reference/quality)) |
| `refimimages.parquet` | The input images of the reference image, one row for each |
| `refimcatalogs.parquet` | The catalogs of the reference image, one row for each: the SourceExtractor catalog and, when it was made, the PSF-fit catalog |
| `refimmeta.parquet` | One row of measurements of the reference image |
| `manifest.json` | Processing record of the step: its inputs, outputs and measurements |

## Difference

One set for each science image that is differenced
([Image differencing](difference)). SFFT's files are the
published difference and the ones alerts are made from. ZOGY's files
are diagnostics.

| Filename | Description |
|---|---|
| `diff/<image>_reformatted.fits` | Science image reformatted for the subtraction |
| `diff/<image>_reformatted_unc.fits` | Uncertainty image of the science image, from the gain and read-noise model |
| `diff/<image>_reformatted_pv.fits` | Reformatted science image with its distortion written as PV keywords |
| `diff/<science PSF>_normalized.fits` | Science PSF of the image's filter and SCA, normalized to unit sum |
| `diff/refimage_psf.fits` | Reference PSF, which is input to ZOGY |
| `diff/awaicgen_output_mosaic_image_resampled.fits` | Reference image resampled onto the science image's pixel grid and background subtracted, before gain matching |
| `diff/awaicgen_output_mosaic_cov_map_resampled.fits` | Reference coverage map resampled onto the science image's pixel grid: the mask of every difference image |
| `diff/awaicgen_output_mosaic_uncert_image_resampled.fits` | Reference uncertainty image resampled onto the science image's pixel grid |
| `diff/bkg_subbed_science_image.fits` | Science image, background subtracted: the input to the subtraction, the image the science cutout is cut from, and the image forced photometry of the total flux is measured on |
| `diff/bkg_subbed_science_image_scigainmatchsexcat.txt` | SourceExtractor catalog of the science image, used for gain matching |
| `diff/awaicgen_output_mosaic_image_resampled_refgainmatchsexcat.txt` | SourceExtractor catalog of the resampled reference image, used for gain matching |
| `diff/awaicgen_output_mosaic_image_resampled_gainmatched.fits` | Resampled reference image, gain matched to the science image and shifted: the input to the subtraction and the image the reference cutout is cut from |
| `diff/awaicgen_output_mosaic_uncert_image_resampled_gainmatched.fits` | Uncertainty image of the gain-matched reference |
| `diff/sfftdiffimage_masked[_negative].fits` | SFFT difference image, with NaN where the reference has no coverage: the published difference, which detection, the difference cutout and forced photometry use |
| `diff/sfftdiffimage_uncert_masked.fits` | Uncertainty image of the SFFT difference image |
| `diff/sfftdiffpsf.fits` | PSF of the SFFT difference image, which is the science PSF |
| `diff/sfftsoln.fits` | SFFT's matching-kernel solution |
| `diff/sfftdiffimage_masked[_negative].txt` | SourceExtractor catalog of the SFFT difference image: the detections alerts are made from |
| `diff/sfftdiffimage_masked_psfcat[_negative].txt` | PhotUtils PSF-fit photometry catalog of the SFFT difference image, as text |
| `diff/sfftdiffimage_masked_psfcat_finder[_negative].txt` | PhotUtils star-finder catalog of the SFFT difference image |
| `diff/sfftdiffimage_masked_psfcat[_negative].parquet` | PSF-fit catalog of the SFFT difference image, as Parquet |
| `diff/sfftdiffimage_masked_psfcat_residual[_negative].fits` | Residual image of the PSF fits on the SFFT difference image |
| `diff/zogy_diffimage_masked[_negative].fits` | ZOGY difference image, with NaN where the reference has no coverage |
| `diff/zogy_diffimage_uncert_masked.fits` | Uncertainty image of the ZOGY difference image |
| `diff/diffpsf.fits` | PSF of the ZOGY difference image |
| `diff/scorrimage_masked[_negative].fits` | ZOGY score (S_corr) image, with NaN where the reference has no coverage |
| `diff/zogy_diffimage_masked[_negative].txt` | SourceExtractor catalog of the ZOGY difference image |
| `diff/zogy_diffimage_masked_psfcat[_negative].txt` | PhotUtils PSF-fit photometry catalog of the ZOGY difference image, as text |
| `diff/zogy_diffimage_masked_psfcat_finder[_negative].txt` | PhotUtils star-finder catalog of the ZOGY difference image |
| `diff/zogy_diffimage_masked_psfcat[_negative].parquet` | PSF-fit catalog of the ZOGY difference image, as Parquet |
| `diff/zogy_diffimage_masked_psfcat_residual[_negative].fits` | Residual image of the PSF fits on the ZOGY difference image |
| `diffimages.parquet` | One row for the SFFT difference image: its identifiers, filename and quality InfoBits ([Quality flags](../reference/quality)) |
| `diffimmeta.parquet` | One row of measurements of the difference image, with the metrics of its quality checks |
| `xsources.parquet` | The kept detections from the SFFT positive and negative SourceExtractor catalogs, with the pixel statistics, PSF-fit photometry and real/bogus score of each: the detections alerts are made from |
| `xobjects.parquet` | The objects founded by the detections of this difference image |
| `xmemberships.parquet` | The association of each detection with its object or objects |
| `sources.parquet` | Empty|
| `objects.parquet` | Empty |
| `memberships.parquet` | Empty |
| `manifest.json` | Processing record of the step: its inputs, outputs and measurements |

A sign's four PSF-fit files are written only when its PSF-fit catalog
could be made.

## Packet

One set for each difference image for which alert packets are made
([Alerts](alerts)). The set is written whether or not the
difference image passes the quality checks that withhold its alerts from
the alert stream.

| Filename | Description |
|---|---|
| `packets/<rapid exposure ID>-<SCA>-<filter ID>.avro` | The alert packets of the difference image, in one Avro file, schema 00.10 ([fields](alerts.md#the-alert-packet)) |
| `packets.parquet` | Index of the packets: where each one lies in the Avro file |
| `forced.parquet` | The forced photometry the packets carry |
| `external.parquet` | The Gaia, NED, NED-LVS and solar-system matches the packets carry |
| `manifest.json` | Processing record of the step: its inputs, outputs and measurements |

Each alert is also sent to the alert stream as one message.

