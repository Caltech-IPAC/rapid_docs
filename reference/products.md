# Products and formats

Read from the pipeline's `rebuild` branch at commit `ce36bb4a`
(2026-11-30), from each stage module's docstring and the files it writes.
This page lists what the pipeline makes today, a placeholder until RAPID
publishes products. What reaches users, and where, is on
[Access](access).

Each stage job writes its files under its own prefix, with a
`manifest.json` written last, and declares rows in the pipeline's
database. A row names its file by path and MD5 checksum. Every FITS file
the pipeline keeps is gzipped at level 1 (`.fits.gz`).

| Stage | What it makes | Format |
|---|---|---|
| `intake` | One calibrated SOC L2 image (`<stem>_cal.asdf`) converted to FITS, the pixels its DQ bits mark set to NaN, with its limiting magnitude measured: `<stem>_cal.fits.gz` | gzipped FITS; an `l2files` row and, for one SCA of each exposure, an `exposures` row |
| `psf` | The science PSF of one filter and SCA, reduced from the CRDS ePSF reference the L2 file names, normalised to unit sum: `sciimage_psf_<filter>_sca<NN>.fits` | FITS; a `psfs` row |
| `reference` | A field's reference image, coadded by awaicgen from the L2 images that overlap the field in one filter: the mosaic, its coverage map and its uncertainty image, 9,100 pixels square at 0.11 arcsec per pixel, north up, centred on the field's [tile](tiling); the mosaic's SExtractor catalog; with the PSF-fit catalog enabled, the PSF used and the Photutils PSF-fit catalog | gzipped FITS; SExtractor text catalog; PSF-fit catalog as text and Parquet; `refimages`, `refimimages`, `refimcatalogs` and `refimmeta` rows, the last holding the [quality columns](quality) |
| `difference` | One epoch minus its reference. SFFT's positive difference image (`sfftdiffimage_masked.fits.gz`), its uncertainty, its mask and its PSF are published; ZOGY's and the naive subtraction's images are kept beside them as diagnostics. Also the background-subtracted science image and the resampled, gain-matched reference the cutouts are cut from, and the positive and negative PSF-fit catalogs of SFFT and ZOGY | gzipped FITS; PSF-fit catalogs as Parquet; a `diffimages` row; the source sets (`sources` from the PSF-fit catalogs, `xsources` from SFFT's SExtractor catalogs), and the objects and memberships each source joins |
| `packet` | The alert packets of one difference image: `packets/<expid>-<sca>-<fid>.avro`, one Avro object container, deflate level 6, one record per block, schema 00.10 ([fields](../system/alerts.md#the-alert-packet-schema-0010)); beside it `packets.parquet` (each record's block offset and length), `forced.parquet` (the forced photometry the packets carry) and `external.parquet` (the catalog matches) | Avro; Parquet |

The packet job also sends each packet, its Avro block, to the alert
topic as one message.

## Fluxes and identifiers

The fluxes in the packets are in nJy, each calibrated with its own
image's AB zero point (`zptmag`, the magnitude of 1 DN/s) and the value of
the image's pixel area map at the source. The database tables and
the Parquet files keep the instrumental fluxes.

Images and catalogs carry the pipeline's own identifiers: `expid` for an
exposure (a serial the database hands out, the same for every SCA of the
exposure, with the Roman observation identifiers beside it), `rid` for an
L2 image, `rfid` for a reference, `pid` for a difference image, and
`field` for the [sky tile](tiling) an image is centred on.
