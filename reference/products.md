# Products and Formats

The products written by each step of the RAPID pipeline are listed in
the tables below. What reaches users, and
where, is on [Access](access).

The product filenames are canonical and predictable: they are the same
from one sky tile or science image to the next, in different
directories. Every FITS file is stored gzipped, with `.gz`
added to the name shown. `<image>` stands for the name of the science image
as [intake](../system/intake) wrote it, `<image>.fits`: the calibrated
L2 image converted to FITS with its flagged pixels set to NaN. A name
written with `[_negative]` is two files, one for the positive
difference (science image minus reference) and one, with `_negative` in its
name, for the negative difference (reference minus science image).

## Reference

One set for each field and filter ([Reference images](../system/reference)).

| Filename | Description |
|---|---|
| `awaicgen_output_mosaic_image.fits` | Reference image: the coadded mosaic, 9,100 pixels square at 0.11 arcsec per pixel, north up, centered on the field's [tile](tiling) |
| `awaicgen_output_mosaic_cov_map.fits` | Coverage map of the reference image: the number of input images at each pixel |
| `awaicgen_output_mosaic_uncert_image.fits` | Uncertainty image of the reference image |
| `awaicgen_output_mosaic_refimsexcat.txt` | SourceExtractor catalog of the reference image, with AB magnitudes on the mosaic's zero point |
| `refimage_psf.fits` | Reference PSF used for the PSF-fit catalog |
| `refimage_psfcat.txt` | PhotUtils PSF-fit photometry catalog of the reference image, as space-delimited text |
| `refimage_psfcat_finder.txt` | PhotUtils star-finder catalog of the reference image, as space-delimited text |
| `refimage_psfcat.parquet` | The PSF-fit photometry and star-finder catalogs combined, as Parquet |
| `refimage_psfcat_residual.fits` | Residual image of the PSF fits: the reference image with the fitted sources subtracted |

## Difference

One set for each science image that is differenced
([Image differencing](../system/difference)). SFFT's files are the
published difference and the ones alerts are made from. ZOGY's files
and the naive difference image's are diagnostics.

| Filename | Description |
|---|---|
| `<image>_reformatted.fits` | Science image reformatted for the subtraction |
| `<image>_reformatted_unc.fits` | Uncertainty image of the science image, from the gain and read-noise model |
| `<image>_reformatted_pv.fits` | Reformatted science image with its distortion written as PV keywords |
| `<science PSF>_normalized.fits` | Science PSF of the image's filter and SCA, normalized to unit sum |
| `refimage_psf.fits` | Reference PSF given to the subtraction methods |
| `awaicgen_output_mosaic_image_resampled.fits` | Reference image resampled onto the science image's pixel grid and background subtracted, before gain matching |
| `awaicgen_output_mosaic_cov_map_resampled.fits` | Reference coverage map resampled onto the science image's pixel grid: the mask of every difference image |
| `awaicgen_output_mosaic_uncert_image_resampled.fits` | Reference uncertainty image resampled onto the science image's pixel grid |
| `bkg_subbed_science_image.fits` | Science image, background subtracted: the input to the subtraction, the image the science cutout is cut from, and the image forced photometry of the total flux is measured on |
| `bkg_subbed_science_image_scigainmatchsexcat.txt` | SourceExtractor catalog of the science image, used for gain matching |
| `awaicgen_output_mosaic_image_resampled_refgainmatchsexcat.txt` | SourceExtractor catalog of the resampled reference image, used for gain matching |
| `awaicgen_output_mosaic_image_resampled_gainmatched.fits` | Resampled reference image, gain matched to the science image and shifted: the input to the subtraction and the image the reference cutout is cut from |
| `awaicgen_output_mosaic_uncert_image_resampled_gainmatched.fits` | Uncertainty image of the gain-matched reference |
| `sfftdiffimage_masked[_negative].fits` | SFFT difference image, with NaN where the reference has no coverage: the published difference, which detection, the difference cutout and forced photometry use |
| `sfftdiffimage_uncert_masked.fits` | Uncertainty image of the SFFT difference image |
| `sfftdiffpsf.fits` | PSF of the SFFT difference image, which is the science PSF |
| `sfftsoln.fits` | SFFT's matching-kernel solution |
| `sfftdiffimage_masked[_negative].txt` | SourceExtractor catalog of the SFFT difference image: the detections alerts are made from |
| `sfftdiffimage_masked_psfcat[_negative].txt` | PhotUtils PSF-fit photometry catalog of the SFFT difference image, as text |
| `sfftdiffimage_masked_psfcat_finder[_negative].txt` | PhotUtils star-finder catalog of the SFFT difference image |
| `sfftdiffimage_masked_psfcat[_negative].parquet` | PSF-fit catalog of the SFFT difference image, as Parquet |
| `sfftdiffimage_masked_psfcat_residual[_negative].fits` | Residual image of the PSF fits on the SFFT difference image |
| `zogy_diffimage_masked[_negative].fits` | ZOGY difference image, with NaN where the reference has no coverage |
| `zogy_diffimage_uncert_masked.fits` | Uncertainty image of the ZOGY difference image |
| `diffpsf.fits` | PSF of the ZOGY difference image |
| `scorrimage_masked[_negative].fits` | ZOGY score (S_corr) image, with NaN where the reference has no coverage |
| `zogy_diffimage_masked[_negative].txt` | SourceExtractor catalog of the ZOGY difference image |
| `zogy_diffimage_masked_psfcat[_negative].txt` | PhotUtils PSF-fit photometry catalog of the ZOGY difference image, as text |
| `zogy_diffimage_masked_psfcat_finder[_negative].txt` | PhotUtils star-finder catalog of the ZOGY difference image |
| `zogy_diffimage_masked_psfcat[_negative].parquet` | PSF-fit catalog of the ZOGY difference image, as Parquet |
| `zogy_diffimage_masked_psfcat_residual[_negative].fits` | Residual image of the PSF fits on the ZOGY difference image |
| `naive_diffimage_masked[_negative].fits` | Naive difference image (science image minus gain-matched reference image), with NaN where the reference has no coverage |
| `naive_diffimage_uncert_masked.fits` | Uncertainty image of the naive difference image |
| `naive_diffimage_masked[_negative].txt` | SourceExtractor catalog of the naive difference image |

A sign's three PSF-fit files are written only when its PSF-fit catalog
could be made.

## Packet

One set for each difference image whose alerts are made
([Alerts](../system/alerts)).

| Filename | Description |
|---|---|
| `packets/<exposure>-<detector>-<filter>.avro` | The alert packets of the difference image, in one Avro file, schema 00.09 ([fields](../system/alerts.md#the-alert-packet)) |
| `packets.parquet` | Index of the packets: where each one lies in the Avro file |
| `forced.parquet` | The forced photometry the packets carry |
| `external.parquet` | The catalog matches the packets carry |

Each alert is also sent to the alert stream as one message.

## Fluxes and Identifiers

The fluxes in the alert packets are in nJy, each calibrated with its
own image's AB zero point (the magnitude of 1 DN/s) and the value of
the image's pixel area map at the source
([Photometry](../system/photometry)). The catalogs keep instrumental
fluxes, in DN/s.

Images and catalogs carry the pipeline's own identifiers beside the
Roman observation identifiers: one for the exposure, the same for all
18 SCAs of the exposure; one for each L2 image, reference image
and difference image; and the `field`, the [sky tile](tiling) an image
is centered on.
