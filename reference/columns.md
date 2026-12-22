# Database columns

Read from the pipeline's `main` branch at commit `05337bea`: `database/schema.sql`, with its comments, and the code that writes each table.
Every table of the schema is here, each column with its type and meaning.

Conventions:

- Every product row names the `job` that wrote it; the job names its run (`jobs.run`). A row is never changed after it is published.
- Positions are right ascension and declination in degrees.
- Fluxes in these tables are instrumental, in DN/s; the alert packets calibrate them to nJy.
- A null means the value was not computed, or the row was written before the column existed.

## The official views

Each product table has a view, `<table>_official`, showing only the rows of the jobs whose bindings are open in `official`. Read the views, not the tables, unless you need every job's rows. Each view has its table's columns and two more:

| Column | Type | Meaning |
|---|---|---|
| `binding` | bigint | the open binding (`official.id`) that makes the row official |
| `run` | bigint | the run of the row's job (`jobs.run`) |

`objects_official` and `xobjects_official` have no `binding`, since an object has no binding of its own. They show an object with at least one official membership, with `run` and its official memberships' sums, from which its mean position and flux and their spreads follow:

| Column | Type | Meaning |
|---|---|---|
| `nsources` | integer | official memberships |
| `sumra`, `sumra2` | double | sum of the members' `dra`, and of its square [deg, deg²] |
| `sumdec`, `sumdec2` | double | sum of the members' `ddec`, and of its square [deg, deg²] |
| `sumflux`, `sumflux2` | double | sum of the members' `flux`, and of its square [DN/s, (DN/s)²] |

`job_metrics` is a view of each job's manifest metrics, one row per job and metric.

## Static tables

Filled when the schema is created.

### `filters`

The eight WFI imaging filters.

| Column | Type | Meaning |
|---|---|---|
| `fid` | smallint | filter id, 1 to 8 (FITS keyword `FILTERID`) |
| `filter` | varchar(16) | filter name, such as `F184` or `W146` (FITS keyword `FILTER`) |

### `scas`

The 18 detectors.

| Column | Type | Meaning |
|---|---|---|
| `sca` | smallint | SCA number, 1 to 18 |

### `surveys`

Roman programs, one row each; the simulations have negative ids.

| Column | Type | Meaning |
|---|---|---|
| `program_id` | int | Roman program number; negative for a simulation |
| `program_title` | varchar(255) | program title, from STScI's program pages |
| `category` | varchar(6) | program category: CCS, GAS, GI, CAL, COM, ENG, ..., or SIM for a simulation |
| `created` | timestamp | when the row was inserted |

### `fields`

The Roman sky tessellation, one row per field (sky tile).

| Column | Type | Meaning |
|---|---|---|
| `field` | int | the field's index in the Roman tessellation |
| `hp6` | int | level-6 nested HEALPix index of the field's centre |
| `hp9` | int | level-9 nested HEALPix index of the field's centre |
| `ra1` | float8 | lower-left corner, right ascension [deg] |
| `dec1` | float8 | lower-left corner, declination [deg] |
| `ra2` | float8 | lower-right corner, right ascension [deg] |
| `dec2` | float8 | lower-right corner, declination [deg] |
| `ra3` | float8 | upper-right corner, right ascension [deg] |
| `dec3` | float8 | upper-right corner, declination [deg] |
| `ra4` | float8 | upper-left corner, right ascension [deg] |
| `dec4` | float8 | upper-left corner, declination [deg] |
| `ra0` | float8 | centre, right ascension [deg] |
| `dec0` | float8 | centre, declination [deg] |

## Bookkeeping

Who ran what, under which settings, and which job's rows are official.

### `datasets`

The datasets, registered by `rapidpipe dataset create` before their first run.

| Column | Type | Meaning |
|---|---|---|
| `name` | text | the dataset's name, carried in every scientific key |
| `description` | text | what the dataset is |
| `created` | timestamptz | when it was registered |

### `runs`

A run: settings someone launched for a reason, for one survey and dataset.

| Column | Type | Meaning |
|---|---|---|
| `id` | bigint | the run's id |
| `who` | text | who created it |
| `created` | timestamptz | when it was created |
| `why` | text | why it was created |
| `revision` | text | the code revision it was created from |
| `settings` | jsonb | the full settings body, resolved from the base, the overlay or recipe and the `--set`s |
| `layers` | jsonb | the settings body's hash and the layers it was resolved from; null on earlier runs |
| `survey` | text | the survey it was run for |
| `dataset` | text | its dataset (`datasets.name`) |
| `stopped` | timestamptz | when `rapidpipe run stop` closed it to further jobs; null while it takes them |
| `stopped_by` | text | who stopped it |
| `stopped_why` | text | why it was stopped |

### `jobs`

A job: one execution of one stage under a run.

| Column | Type | Meaning |
|---|---|---|
| `id` | bigint | the job's id, which every row it publishes carries as `job` |
| `run` | bigint | its run (`runs.id`) |
| `stage` | text | the stage it runs: `import`, `intake`, `psf`, `reference`, `difference` or `packet` |
| `scope` | jsonb | what it works on, such as the scientific key of its output |
| `state` | text | `launched`, `running`, `published` or `failed` |
| `image_digest` | text | the digest of the container image it ran in; null for a local checkout |
| `instance_type` | text | the EC2 instance type it ran on; null when unknown |
| `settings_hash` | text | the hash of the settings body it ran under |
| `published_attempt` | int | the attempt whose output was published; set exactly when `state` is `published` |
| `manifest` | jsonb | the published attempt's manifest: its outputs, reads and metrics |
| `refusal` | text | why the automatic binding was refused, why Batch ended it unrecorded, or why the stage failed |
| `launched` | timestamptz | when it was recorded |
| `started` | timestamptz | when it started |
| `ended` | timestamptz | when it ended |
| `exit_code` | int | the stage's exit code (0 success, 64 usage, 65 bad input, 70 error, 75 retryable) |
| `kafka_published_at` | timestamptz | a packet job: when every packet of its set was acknowledged by the Kafka topic |
| `kafka_partition` | int | the partition the acknowledgements named |
| `kafka_first_offset` | bigint | the first offset they gave; other sets' messages may interleave |
| `kafka_last_offset` | bigint | the last offset they gave |
| `batch_job_id` | text | the AWS Batch job of its latest submission; null for a local job |
| `attempts` | jsonb | one entry per Batch submission, keyed by Batch job id |

### `official`

The official bindings. A product binding says which job's rows are official for a product and scientific key; a live binding says which run is live for a survey and dataset. A row is never changed except to close it; each change is attributed.

| Column | Type | Meaning |
|---|---|---|
| `id` | bigint | the binding's id |
| `product` | text | a product binding: the product, such as `l2files` or `diffimages` |
| `key` | jsonb | a product binding: the scientific key, a JSON object of column names and values |
| `job` | bigint | a product binding: the job whose rows are official |
| `run` | bigint | a live binding: the live run |
| `survey` | text | a live binding: its survey |
| `dataset` | text | a live binding: its dataset |
| `opened_group` | bigint | the change group that opened the binding |
| `opened_by` | text | who opened it |
| `opened_at` | timestamptz | when it was opened |
| `opened_why` | text | why it was opened |
| `closed_group` | bigint | the change group that closed it; null while it is open |
| `closed_by` | text | who closed it |
| `closed_at` | timestamptz | when it was closed |
| `closed_why` | text | why it was closed |

### `job_inputs`

A job's inputs, chosen at launch or recorded from its manifest's reads, and the bindings it expects to replace.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the job |
| `kind` | text | `input`, a set the job reads, or `expects`, the open binding it expects to replace |
| `product` | text | the product read or expected |
| `key` | jsonb | its scientific key |
| `source_job` | bigint | `input`: the job whose rows were read |
| `binding` | bigint | `expects`: the open binding (`official.id`) it expects to replace; null for none |

### `exposure_ids`

The integer id handed out for each exposure's name within a dataset. Never changed or deleted, so a name keeps its id across runs.

| Column | Type | Meaning |
|---|---|---|
| `expid` | int | the exposure id; unique within a dataset |
| `dataset` | text | the dataset |
| `name` | text | the producer's own name for the exposure |
| `created` | timestamptz | when the id was handed out |

### `job_fields`

The fields under which each job's rows of the field-split tables were filed, so a reader finds a job's child tables without reading a parent.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the job |
| `parent` | text | the table: `objects`, `memberships`, `packets`, `forced`, `xobjects` or `xmemberships` |
| `field` | int | a field its rows of that table were filed under |

## Images

One row per image, with its quality record. See also [Quality columns and InfoBits](quality).

### `exposures`

One row per exposure, written by intake.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the job that wrote the row |
| `dataset` | text | the dataset; part of every scientific key |
| `expid` | int | the exposure id, from `exposure_ids` |
| `dateobs` | timestamp | exposure start, UTC (`DATE-OBS`) |
| `exptime` | real | exposure time [s] (`EXPTIME`) |
| `program_id` | int | the Roman program: the file's `PROGRAM`, or the dataset's `[intake] program_id` |
| `execution_plan` | smallint | execution plan number (`EXECPLAN`); null when the source has none |
| `pass` | smallint | pass number (`PASS`) |
| `segment` | smallint | segment number (`SEGMENT`) |
| `observation` | smallint | observation number (`OBSERVTN`) |
| `visit` | smallint | visit number (`VISIT`) |
| `exposure` | smallint | exposure number (`EXPOSURE`) |
| `visit_id` | varchar(19) | visit identifier (`VISIT_ID`) |
| `observation_id` | varchar(28) | observation identifier (`OBS_ID`) |

### `l2files`

One row per L2 image (exposure and SCA), written by intake.

| Column | Type | Meaning |
|---|---|---|
| `rid` | int | the L2 image's id |
| `job` | bigint | the job that wrote the row |
| `dataset` | text | the dataset; part of every scientific key |
| `expid` | int | the exposure id, from `exposure_ids` |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `fid` | smallint | the filter id (`filters`) |
| `field` | int | the Roman tessellation field (sky tile) of the centre ([Sky tiling](tiling)) |
| `hp6` | int | level-6 nested HEALPix index of the centre |
| `hp9` | int | level-9 nested HEALPix index of the centre |
| `dateobs` | timestamp | exposure start, UTC (`DATE-OBS`) |
| `mjdobs` | float8 | exposure start, MJD (`MJD-OBS`) |
| `exptime` | real | exposure time [s] (`EXPTIME`) |
| `infobits` | int | always 0: no bit is defined for an L2 image |
| `filename` | varchar(255) | the intake product: the gzipped FITS file's location |
| `checksum` | varchar(32) | MD5 of the gzipped FITS file |
| `status` | smallint | 1 when intake converted the file |
| `crval1` | float8 | WCS reference right ascension [deg] (`CRVAL1`) |
| `crval2` | float8 | WCS reference declination [deg] (`CRVAL2`) |
| `crpix1` | real | WCS reference pixel, x (`CRPIX1`) |
| `crpix2` | real | WCS reference pixel, y (`CRPIX2`) |
| `cd11` | float8 | WCS matrix element (`CD1_1`) [deg/pixel] |
| `cd12` | float8 | WCS matrix element (`CD1_2`) [deg/pixel] |
| `cd21` | float8 | WCS matrix element (`CD2_1`) [deg/pixel] |
| `cd22` | float8 | WCS matrix element (`CD2_2`) [deg/pixel] |
| `ra` | float8 | the target's right ascension [deg] (`TARGRA`) |
| `dec` | float8 | the target's declination [deg] (`TARGDEC`) |
| `zptmag` | real | AB zero point [mag] (`ZPTMAG`), for the image in DN/s: divide the DN pixels by `exptime` first |
| `limmag` | real | 5σ limiting magnitude [AB mag] |
| `overlapfields` | int[] | the fields the image overlaps |
| `ra0` | float8 | right ascension of the centre [deg] |
| `dec0` | float8 | declination of the centre [deg] |
| `ra1` | float8 | right ascension of corner 1 [deg] |
| `dec1` | float8 | declination of corner 1 [deg] |
| `ra2` | float8 | right ascension of corner 2 [deg] |
| `dec2` | float8 | declination of corner 2 [deg] |
| `ra3` | float8 | right ascension of corner 3 [deg] |
| `dec3` | float8 | declination of corner 3 [deg] |
| `ra4` | float8 | right ascension of corner 4 [deg] |
| `dec4` | float8 | declination of corner 4 [deg] |
| `created` | timestamp | when the row was inserted |
| `pixel_area_map` | text | the CRDS name of the image's pixel area map (`PAMREF`); null when none |
| `mjdmid` | float8 | exposure mid-time, MJD (`MJD-AVG`); null on rows stored before the column |
| `gain_eff` | real | effective gain [e-/DN] derived from the L2 file's own error arrays (`GAINEFF`); null when they are missing |
| `read_noise_eff` | real | effective readout noise [e-] derived the same way (`RDNOIEFF`); null when not derivable |

### `refimages`

One row per reference image (field and filter), written by the reference job.

| Column | Type | Meaning |
|---|---|---|
| `rfid` | int | the reference image's id |
| `job` | bigint | the job that wrote the row |
| `dataset` | text | the dataset; part of every scientific key |
| `field` | int | the reference's field |
| `fid` | smallint | the filter id (`filters`) |
| `filename` | varchar(255) | the mosaic's location |
| `checksum` | varchar(32) | MD5 of the mosaic file |
| `status` | smallint | 1, or 0 when a fatal InfoBit is set; a status 0 reference is not differenced against |
| `infobits` | int | the reference's InfoBits ([Quality columns and InfoBits](quality)) |
| `nframes` | smallint | L2 images in the stack |
| `cov5percent` | real | coverage-depth metric: the summed coverage, each pixel's capped at 5, as a percentage of 5 on every pixel |
| `created` | timestamp | when the row was inserted |

### `refimimages`

The L2 images each reference was built from, one row each.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the reference's job |
| `rfid` | int | the reference (`refimages.rfid`) |
| `rid` | int | an L2 image it was built from (`l2files.rid`) |

### `refimcatalogs`

A reference's mosaic catalogs, one row per catalog.

| Column | Type | Meaning |
|---|---|---|
| `rfcatid` | int | the catalog's id |
| `job` | bigint | the reference's job |
| `rfid` | int | the reference (`refimages.rfid`) |
| `cattype` | smallint | the catalog type: 1 is the mosaic's SExtractor catalog |
| `filename` | varchar(255) | the catalog file's location |
| `checksum` | varchar(32) | MD5 of the catalog file |

### `refimmeta`

A reference's quality measurements, one row per reference.

Its columns are described on [Quality columns and InfoBits](quality).

### `psfs`

One row per PSF: a science PSF per filter and SCA, or a reference PSF of an imported set.

| Column | Type | Meaning |
|---|---|---|
| `psfid` | int | the PSF's id |
| `job` | bigint | the job that wrote the row |
| `dataset` | text | the dataset; part of every scientific key |
| `fid` | smallint | the filter id (`filters`) |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `kind` | text | `science`, a science image's PSF, or `reference`, a reference's |
| `psf_set` | text | the imported set a reference PSF belongs to; null for a science PSF |
| `filename` | varchar(255) | the PSF file's location |
| `checksum` | varchar(32) | MD5 of the PSF file |
| `status` | smallint | 1 when the PSF was made |
| `created` | timestamp | when the row was inserted |

### `diffimages`

One row per difference image (SFFT's positive difference), written by the difference job.

| Column | Type | Meaning |
|---|---|---|
| `pid` | int | the difference image's id |
| `job` | bigint | the job that wrote the row |
| `dataset` | text | the dataset; part of every scientific key |
| `expid` | int | the exposure id, from `exposure_ids` |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `fid` | smallint | the filter id (`filters`) |
| `rid` | int | the L2 image it differenced (`l2files.rid`) |
| `rfid` | int | the reference it used (`refimages.rfid`) |
| `field` | int | the field of its centre |
| `jd` | float8 | Julian date of the exposure start |
| `ra0` | float8 | right ascension of the centre [deg] |
| `dec0` | float8 | declination of the centre [deg] |
| `ra1` | float8 | right ascension of corner 1 [deg] |
| `dec1` | float8 | declination of corner 1 [deg] |
| `ra2` | float8 | right ascension of corner 2 [deg] |
| `dec2` | float8 | declination of corner 2 [deg] |
| `ra3` | float8 | right ascension of corner 3 [deg] |
| `dec3` | float8 | declination of corner 3 [deg] |
| `ra4` | float8 | right ascension of corner 4 [deg] |
| `dec4` | float8 | declination of corner 4 [deg] |
| `infobitssci` | int | the difference's InfoBits, its grade ([Quality columns and InfoBits](quality)) |
| `infobitsref` | int | the InfoBits of the reference it was made against |
| `filename` | text | the difference image's location |
| `checksum` | varchar(32) | MD5 of the difference image file |
| `status` | smallint | 1 when the difference job finished |
| `created` | timestamp | when the row was inserted |

### `diffimmeta`

A difference image's measurements, with the numbers its InfoBits are set from, one row per difference.

Its columns are described on [Quality columns and InfoBits](quality).

## Catalogs

Detections on the difference images and the objects they are associated into. Fluxes are instrumental, in DN/s. `sources` and `xsources` keep their rows in child tables, one per UT observation date and SCA (`sources_<yyyymmdd>_<sca>`); `objects`, `memberships`, `xobjects` and `xmemberships` in one per field (`objects_<field>`). The parent tables hold no rows.

### `sources`

The PhotUtils PSF-fit detections on SFFT's positive and negative difference images. The packet stage does not read it: the alerts are made from `xsources` (rapid_docs decision-packets-from-xsources).

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the source set's job (the difference job) |
| `sid` | bigint | the source's id within its set |
| `dataset` | text | the dataset; part of every scientific key |
| `expid` | int | the exposure id, from `exposure_ids` |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `fid` | smallint | the filter id (`filters`) |
| `pid` | int | the difference image it was found on (`diffimages.pid`) |
| `id` | int | its id in the PhotUtils catalog |
| `isdiffpos` | boolean | true: found on the positive difference; false: on the negative |
| `field` | int | the field of its position |
| `hp6` | int | level-6 nested HEALPix index of its position |
| `hp9` | int | level-9 nested HEALPix index of its position |
| `mjdobs` | float8 | exposure start of its image, MJD |
| `ra` | float8 | right ascension [deg] |
| `dec` | float8 | declination [deg] |
| `xfit` | real | the PSF fit's x [pixels, zero-based] |
| `yfit` | real | the PSF fit's y [pixels, zero-based] |
| `xerr` | real | uncertainty of `xfit` [pixels] |
| `yerr` | real | uncertainty of `yfit` [pixels] |
| `fluxfit` | real | the PSF fit's flux [DN/s] |
| `fluxerr` | real | uncertainty of `fluxfit` [DN/s] |
| `flags` | smallint | PhotUtils' fit flags (bits to 2048), and 16384 for a source in a bright reference source's footprint, which is informational |
| `qfit` | real | PhotUtils' quality-of-fit metric |
| `cfit` | real | PhotUtils' fit quality at the central pixel |
| `redchi` | real | reduced χ² of the fit |
| `npixfit` | smallint | pixels used in the fit |
| `sharpness` | real | DAOStarFinder sharpness |
| `roundness1` | real | DAOStarFinder roundness from symmetry |
| `roundness2` | real | DAOStarFinder roundness from marginal fits |
| `peak` | real | peak pixel value [DN/s] |
| `sumrat` | real | sum(p) / sum(|p|) over a 5 × 5 stamp after a 64 px local background: near 1 for a point source, near 0 for noise or a dipole; null where unmeasurable |
| `nneg` | smallint | the stamp's finite pixels below 0 |
| `nbad` | smallint | the stamp's non-finite pixels |
| `rb` | real | RuBR-AT real/bogus score; null when not computed |
| `rblabel` | smallint | RuBR-AT label: 1 real, 0 bogus, -1 not scored; null when not computed |

### `xsources`

The SExtractor detections on SFFT's positive and negative difference images that pass the 2 px edge cut and the prefilter: the detections alerts are made from.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the source set's job (the difference job) |
| `xsid` | bigint | the xsource's id within its set |
| `dataset` | text | the dataset; part of every scientific key |
| `expid` | int | the exposure id, from `exposure_ids` |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `fid` | smallint | the filter id (`filters`) |
| `pid` | int | the difference image it was found on (`diffimages.pid`) |
| `num` | int | its `NUMBER` in its SExtractor catalog (one catalog per sign) |
| `isdiffpos` | boolean | true: the positive catalog; false: the negative |
| `ra` | float8 | right ascension [deg] (`ALPHAWIN_J2000`) |
| `dec` | float8 | declination [deg] (`DELTAWIN_J2000`) |
| `x` | real | x [pixels, one-based] (`XWIN_IMAGE`) |
| `y` | real | y [pixels, one-based] (`YWIN_IMAGE`) |
| `fluxap` | real | flux in the 2 px diameter aperture [DN/s] (`FLUX_APER`) |
| `fluxap1` | real | flux in the 3 px aperture [DN/s] (`FLUX_APER_1`) |
| `fluxap2` | real | flux in the 4 px aperture [DN/s] |
| `fluxap3` | real | flux in the 6 px aperture [DN/s] |
| `fluxap4` | real | flux in the 10 px aperture [DN/s] |
| `fluxap5` | real | flux in the 14 px aperture [DN/s] |
| `fluxerrap` | real | uncertainty of `fluxap` [DN/s] (`FLUXERR_APER`) |
| `fluxerrap1` | real | uncertainty of `fluxap1` [DN/s] |
| `fluxerrap2` | real | uncertainty of `fluxap2` [DN/s] |
| `fluxerrap3` | real | uncertainty of `fluxap3` [DN/s] |
| `fluxerrap4` | real | uncertainty of `fluxap4` [DN/s] |
| `fluxerrap5` | real | uncertainty of `fluxap5` [DN/s] |
| `awinimage` | real | windowed semi-major axis [pixels] (`AWIN_IMAGE`) |
| `bwinimage` | real | windowed semi-minor axis [pixels] (`BWIN_IMAGE`) |
| `fwhmimage` | real | FWHM [pixels] (`FWHM_IMAGE`) |
| `classstar` | real | star/galaxy classifier, 1 star-like (`CLASS_STAR`) |
| `flags` | smallint | SExtractor's `FLAGS` |
| `field` | int | the field of its position |
| `hp6` | int | level-6 nested HEALPix index of its position |
| `hp9` | int | level-9 nested HEALPix index of its position |
| `mjdobs` | float8 | exposure start of its image, MJD |
| `rb` | real | RuBR-AT real/bogus score; null when not computed |
| `nneg` | smallint | finite pixels below 0 in a 5 × 5 stamp after a 64 px local background |
| `nbad` | smallint | non-finite pixels in the same stamp |
| `sumrat` | real | sum(p) / sum(|p|) over the same stamp: near 1 for a point source, near 0 for noise or a dipole |
| `sharpness` | real | DAOStarFinder sharpness at the nearest peak |
| `roundness1` | real | DAOStarFinder roundness from symmetry |
| `roundness2` | real | DAOStarFinder roundness from marginal fits |
| `fluxfit` | real | a PSF fit's flux [DN/s]; null where not fitted |
| `snrfit` | real | the PSF fit's S/N |
| `redchi` | real | the PSF fit's reduced χ² |
| `npixfit` | smallint | pixels used in the PSF fit |
| `flagsfit` | smallint | the PSF fit's PhotUtils flags |
| `cfit` | real | the PSF fit's quality at the central pixel |
| `rblabel` | smallint | RuBR-AT label: 1 real, 0 bogus, -1 not scored |
| `errx2win` | real | variance of the windowed x position [pixel²] (`ERRX2WIN_IMAGE`) |
| `erry2win` | real | variance of the windowed y position [pixel²] (`ERRY2WIN_IMAGE`) |
| `errxywin` | real | covariance of the windowed position [pixel²] (`ERRXYWIN_IMAGE`) |
| `errawinworld` | real | position error ellipse, semi-major axis [deg] (`ERRAWIN_WORLD`) |
| `errbwinworld` | real | position error ellipse, semi-minor axis [deg] (`ERRBWIN_WORLD`) |
| `errthetawinworld` | real | position error ellipse, angle from the RA axis [deg] (`ERRTHETAWIN_WORLD`) |
| `x2win` | real | windowed second moment in x [pixel²] (`X2WIN_IMAGE`) |
| `y2win` | real | windowed second moment in y [pixel²] (`Y2WIN_IMAGE`) |
| `xywin` | real | windowed cross moment [pixel²] (`XYWIN_IMAGE`) |
| `xfit` | real | the PSF fit's x [pixels, zero-based]; null where not fitted |
| `yfit` | real | the PSF fit's y [pixels, zero-based] |

### `objects`

The object catalog of `sources`: each object founded by the difference job whose unmatched source it was. Its id is a hash of that position. Not read by the packet stage.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the difference job that founded it |
| `aid` | bigint | the object's id |
| `dataset` | text | the dataset; part of every scientific key |
| `field` | int | the field of its founding position |
| `ra0` | float8 | founding position, right ascension [deg]: the origin of its members' offsets |
| `dec0` | float8 | founding position, declination [deg] |

### `memberships`

Each source of a difference job in each object it matched.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the difference job |
| `object_job` | bigint | the object's founding job |
| `aid` | bigint | the object (`objects.aid`) |
| `field` | int | the object's field |
| `source_job` | bigint | the source set's job (the same difference job) |
| `sid` | bigint | the source (`sources.sid`) |
| `dra` | float8 | the source's offset from the object's founding position in RA [deg], wrapped into [-180, 180) |
| `ddec` | float8 | the offset in declination [deg] |
| `flux` | float8 | the source's `fluxfit` [DN/s] |

### `xobjects`

The object catalog of `xsources`, made as `objects` is.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the difference job that founded it |
| `xaid` | bigint | the xobject's id |
| `dataset` | text | the dataset; part of every scientific key |
| `field` | int | the field of its founding position |
| `ra0` | float8 | founding position, right ascension [deg]: the origin of its members' offsets |
| `dec0` | float8 | founding position, declination [deg] |
| `flux0` | real | the founding xsource's `fluxap` [DN/s] |

### `xmemberships`

Each xsource of a difference job in each xobject it matched.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the difference job |
| `object_job` | bigint | the xobject's founding job |
| `xaid` | bigint | the xobject (`xobjects.xaid`) |
| `field` | int | the xobject's field |
| `source_job` | bigint | the source set's job, whose xsources these are |
| `xsid` | bigint | the xsource (`xsources.xsid`) |
| `dra` | float8 | the xsource's offset from the xobject's founding position in RA [deg], wrapped into [-180, 180) |
| `ddec` | float8 | the offset in declination [deg] |
| `flux` | float8 | the xsource's `fluxap` [DN/s] |

## Alerts

Written by the packet job, one set per difference image. `packets` and `forced` keep their rows in one child table per field, as `objects` does.

### `packets`

The packet index: one row per alert, locating its Avro bytes.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the packet set's job |
| `dataset` | text | the dataset; part of every scientific key |
| `expid` | int | the exposure id, from `exposure_ids` |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `fid` | smallint | the filter id (`filters`) |
| `object_job` | bigint | the xobject's founding job |
| `aid` | bigint | the xobject (`xobjects.xaid`) |
| `field` | int | the xobject's field |
| `source_job` | bigint | the source set's job |
| `sid` | bigint | the triggering xsource (`xsources.xsid`) |
| `trigger_mjd` | float8 | the packet's `midpointMjd`: the trigger's exposure start plus half its exposure time |
| `band` | varchar(16) | the filter name |
| `schema_version` | text | the alert schema version |
| `filename` | text | the packet file holding the alert |
| `byte_offset` | bigint | where the alert starts in the file [bytes] |
| `byte_length` | bigint | its length [bytes] |

### `forced`

Forced photometry of a packet set's objects: one row per object and image.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the packet set's job |
| `forced_id` | bigint | the measurement's id: a hash of the image, the object and the position |
| `aid` | bigint | the xobject (`xobjects.xaid`) |
| `field` | int | the xobject's field |
| `rid` | int | the L2 image measured (`l2files.rid`) |
| `pid` | int | the difference image measured (`diffimages.pid`) |
| `expid` | int | the exposure id, from `exposure_ids` |
| `sca` | smallint | the detector, SCA 1 to 18 |
| `fid` | smallint | the filter id (`filters`) |
| `band` | varchar(16) | the filter name |
| `mjdobs` | float8 | exposure start of the image, MJD |
| `ra` | float8 | the position measured, right ascension [deg] |
| `dec` | float8 | the position measured, declination [deg] |
| `x` | real | x on the difference image [pixels, zero-based] |
| `y` | real | y on the difference image [pixels, zero-based] |
| `psf_flux` | float8 | forced PSF flux on the difference image [DN/s]; null when not finite |
| `psf_fluxerr` | float8 | its uncertainty [DN/s] |
| `science_flux` | float8 | forced PSF flux on the background-subtracted science image [DN/s]; null when not measured |
| `science_fluxerr` | float8 | its uncertainty [DN/s] |
| `flags` | int | the PhotUtils flags of both fits combined; 65536 for a non-finite fit |
| `time_proc` | float8 | when the packet set was made, MJD |
| `mjdmid` | float8 | the image's `l2files.mjdmid`; null on rows measured before the column |

### `external`

A packet set's matches to external catalogs (Gaia, NED, NED-LVS).

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the packet set's job |
| `source_job` | bigint | the source set's job |
| `sid` | bigint | the xsource matched (`xsources.xsid`) |
| `catalog_job` | bigint | the job that imported the catalog matched against (`catalogs.job`) |
| `catid` | text | the catalog's own id: Gaia's `source_id` or NED's preferred name |
| `ra` | float8 | the catalog source's right ascension [deg] |
| `dec` | float8 | the catalog source's declination [deg] |
| `sep` | float8 | separation from the detection [arcsec] |
| `pa` | float8 | position angle from the detection, east of north [deg] |

### `catalogs`

The external catalogs imported as products: Gaia, NED, NED-LVS and solar-system predictions.

| Column | Type | Meaning |
|---|---|---|
| `job` | bigint | the import job |
| `dataset` | text | the dataset; part of every scientific key |
| `name` | text | the catalog's name |
| `version` | text | its version |
| `location` | text | where its copy is stored |
