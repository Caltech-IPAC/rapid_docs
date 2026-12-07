# The alerts stage and the alert packet

**Status: retired** (the stage); the alert packet section is current, read from `rebuild` at `ce36bb4a` (2026-11-30)

The module this page describes was retired from the `rebuild` branch with
the run model. The [foundation](foundation) page states what replaced it;
this page stays as the record of the port until the replacement's own page
supersedes it. Its first section, the alert packet, describes what the
`packet` stage that replaced it writes today.

## The alert packet, schema 00.09

Each alert is one Avro record of the schema `rapid.v00_09`, version
`00.09`. The schema files are
`rapid_alert_packet/schema/00/09/rapid.v00_09.<record>.avsc` in the
pipeline repository, nine records in all, and they are written from one
source, `rapidpipe/science/alerts/param_registry.py`. The tables below
are generated from that registry at commit `ce36bb4a`, where
`gen_schema --check` finds the files and the registry identical; the two
`diaSourceId` rows are from rapid pull request 665, and the three cutout
rows are 00.09's, the only fields it changes from 00.08
({ref}`compressed cutouts <decision-compressed-cutouts>`). Each
field's meaning is the schema's own `doc` string, with its unit in
square brackets.

The `packet` stage writes one Avro object container per difference
image, deflate at level 6, with one record in each block. The triggers
are the SExtractor sources of the published SFFT difference image,
positive and negative, each with its object and that object's other
detections.
Every flux in a packet is in nJy, calibrated with its own image's zero
point and pixel area map, and every record that carries a flux also
carries the `zeroPoint` and `pixelAreaFactor` used.

The Filled column says whether the pipeline sets the field. "No, always
null" marks a field the schema declares that the pipeline does not yet
fill. A nullable field marked "yes" is still null where its doc string
says so, for example a cross-match that did not run. The nested records
follow the alert record, in the order the registry declares them.

Where the code says more than the doc string, or says something else:

- `diaSourceId`, in the alert and in each `diaSource`, is the source's
  set and its id within the set packed into one positive 64-bit `long`
  ({ref}`ruling <decision-packed-dia-source-id>`): the pipeline numbers
  the sources of each set from 1 (`xsid`), so `xsid` alone repeats
  between sets, and the set's job id goes in the bits above it:

  ```
  diaSourceId = job * 2**24 + xsid      # job << 24 | xsid
  job         = diaSourceId >> 24
  xsid        = diaSourceId & (2**24 - 1)   # & 0xFFFFFF
  ```

  The low 24 bits hold `xsid` (up to 16,777,215, 2,094 times the
  largest set on the deployed database on 2026-12-01, 8,012 sources)
  and the 39 above them the job (up to about 5.5 × 10^11, 3.4 million
  times its largest job id then, 161,137); the sign bit stays clear. The
  same source has the same id in every packet that carries it, as
  trigger or as previous detection, and two detections in one packet's
  `prvDiaSources` never share one. The pipeline refuses a job or `xsid`
  past its width rather than wrap it. The packet index's `sid` column
  stays the bare `xsid`, beside its `source_job`.
  `diaObjectId` is the object's `xaid`, which the database keys together
  with the object's dataset, field and founding job.
- `pid` is the identifier of the difference image the source was found
  on (the `diffimages` row), not of the science image.
- `nDiaSources` counts the object's detections up to and including the
  trigger. The doc string's "over the whole history" is the older
  wording, kept with the schema files.
- `prvDiaSources` holds the object's other detections within
  `[packet] prv_window_days` before the trigger; `prvDiaForcedSources`
  holds forced photometry at the object's founding position on every
  difference image of the last `[packet] forced_window_days` whose
  footprint holds it.
- `apFlux`, `apFluxErr` in `diaSource` and `scienceFlux`,
  `scienceFluxErr` in `diaForcedSource` are filled although their doc
  strings still say "(stub)": the aperture flux is SExtractor's 3 pixel
  aperture, and the science flux is forced PSF photometry on the
  background-subtracted science image. The `ssMatch` record's own doc
  says "(stub)" as well; its fields are filled when the solar-system
  match runs (`[packet] ss_match`, on in the shipped settings), on kete
  1.1.5 with the kernels the image carries ({ref}`ruling <decision-kete-1x>`).
- A source triggers a packet when its SExtractor `FLAGS` are 0, of
  either sign, and at most `[packet] max_alerts` (2,000) packets are made
  per source set, the highest absolute S/N first. `psfFitFlags` is the
  separate Photutils PSF fit's flag mask on that source, 0 when the
  fit gave no flux, so it, `centroid_flag` and `psfFlux_flag` can be
  set on a packet. A source with no finite fit flux or S/N carries its
  3 pixel aperture flux in `psfFlux` and `psfFluxErr`. RAPID's
  bright-footprint bit, `1 << 14`, is never set on these sources.
- `psfCfit` is the fit's `cfit` value; the code gives it no meaning
  beyond the doc string's "PSF-fit chi parameter".

### The `alert` record

Top-level alert record.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `schemaVersion` | string, nullable | yes | Version of the alert schema used to serialize this packet |
| `pipelineVersion` | string, nullable | no, always null | Version of the RAPID pipeline that produced this alert (stub) |
| `diaSourceId` | long | yes | Identifier for the triggering diaSource: the source set's job and the source's id within the set packed as job * 2^24 + xsid; decode with job = id >> 24, xsid = id & (2^24 - 1) |
| `diaSource` | diaSource | yes | Triggering source detection |
| `prvDiaSources` | array of diaSource, nullable | yes | Previous detections of the same object |
| `diaObject` | diaObject, nullable | yes | Summary object record |
| `prvDiaForcedSources` | array of diaForcedSource, nullable | yes | Forced photometry history at the object position |
| `ssMatches` | array of ssMatch, nullable | when the solar-system match runs | Nearest known solar system objects (max 3) within the cutout radius (SS_MATCH_RADIUS_ARCSEC, ~7 arcsec) of the triggering source; null if association was not run, empty if none found |
| `refStarMatches` | array of refMatch, nullable | yes | Nearest star-classified reference-catalog sources (max 3, nearest first) within REF_MATCH_RADIUS_ARCSEC of the triggering source; null if matching was not run (catalog unavailable), empty if none within the radius; a full array (3) means the neighborhood may extend beyond what is reported (crowding) |
| `refGalaxyMatches` | array of refMatch, nullable | yes | Nearest galaxy-classified reference-catalog sources (max 3, nearest first) within REF_MATCH_RADIUS_ARCSEC of the triggering source; null/empty semantics as refStarMatches |
| `nedMatches` | array of nedMatch, nullable | yes | Nearest NED candidate host galaxies (max 3, nearest first) within NED_MATCH_RADIUS_ARCSEC of the triggering source; null if matching was not run (disabled, or NED unavailable/unreachable), empty if none within the radius; a full array (3) means the neighborhood may extend beyond what is reported. Restricted to host candidates by providers.select_host_candidates; an unrestricted NED match is ~98% non-galaxy at this depth |
| `lvsMatches` | array of lvsMatch, nullable | yes | Nearest NED-LVS galaxies (max 3, nearest first) within LVS_MATCH_RADIUS_ARCSEC (30 arcsec) of the triggering source; NED's vetted local-volume sample (D < 1000 Mpc) with distances, angular diameters, photometry, SFR and stellar mass; null if matching was not run (disabled, or the table unavailable), empty if none within the radius; a full array (3) means the neighborhood may extend beyond what is reported. Joins to nedMatches by prefName |
| `gaiaMatches` | array of gaiaMatch, nullable | yes | Nearest Gaia DR3 sources (max 3, nearest first) within GAIA_MATCH_RADIUS_ARCSEC (1 arcsec) of the triggering source, with catalog positions propagated by proper motion to its epoch; a known-star veto and variable/non-single-star tag (Gaia reaches G ~ 21, so most detections match nothing); null if matching was not run (disabled, or the copy unavailable), empty if none within the radius. In the bulge the chance-coincidence rate at 1 arcsec is ~0.3 per detection: cut on sep |
| `cutoutDifference` | bytes, nullable | yes | RICE-compressed FITS cutout of difference image: an empty primary HDU and the image as a tile-compressed extension (HDU 1), as fpack writes; lossy, pixels quantized to a quarter of the background noise |
| `cutoutScience` | bytes, nullable | yes | RICE-compressed FITS cutout of science image: an empty primary HDU and the image as a tile-compressed extension (HDU 1), as fpack writes; lossy, pixels quantized to a quarter of the background noise |
| `cutoutReference` | bytes, nullable | yes | RICE-compressed FITS cutout of reference image: an empty primary HDU and the image as a tile-compressed extension (HDU 1), as fpack writes; lossy, pixels quantized to a quarter of the background noise |
| `observation_reason` | string, nullable | no, always null | Reason for observation (e.g. survey, ToO) |
| `target_name` | string, nullable | no, always null | Target name if targeted observation |

### The `diaSource` record

Individual source detection on a difference image.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaSourceId` | long | yes | Unique identifier for this source detection: the source set's job and the source's id within the set packed as job * 2^24 + xsid; decode with job = id >> 24, xsid = id & (2^24 - 1) |
| `expId` | long | yes | RAPID-assigned exposure identifier (pipeline database serial, not a Roman SOC identifier; see observation_id) |
| `detector` | int | yes | Detector (SCA) number |
| `diaObjectId` | long | yes | Associated diaObject identifier |
| `midpointMjd` | double | yes | Effective mid-observation time: the exposure start plus half the exposure time (UTC scale) [MJD] |
| `timeProcessedMjd` | double, nullable | yes | Time alert was processed (UTC scale) [MJD] |
| `exposureTime` | float, nullable | yes | Exposure time [s] |
| `ra` | double | yes | Right ascension; ICRS [deg] |
| `dec` | double | yes | Declination; ICRS [deg] |
| `x` | float | yes | x-pixel position on detector [pixels] |
| `y` | float | yes | y-pixel position on detector [pixels] |
| `xErr` | float, nullable | no, always null | Uncertainty in x [pixels] |
| `yErr` | float, nullable | no, always null | Uncertainty in y [pixels] |
| `raErr` | float, nullable | no, always null | Uncertainty in ra [deg] |
| `decErr` | float, nullable | no, always null | Uncertainty in dec [deg] |
| `band` | string, nullable | yes | Filter band name (F062, F087, F106, F129, F146, F158, F184, F213) |
| `psfFlux` | float, nullable | yes | Flux from PSF-fit on difference image [nJy] |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `snr` | float, nullable | yes | Signal-to-noise ratio (psfFlux / psfFluxErr) |
| `isNegative` | boolean | yes | true if source is from negative (ref minus sci) subtraction |
| `apFlux` | float, nullable | yes | Aperture flux on difference image (stub) [nJy] |
| `apFluxErr` | float, nullable | yes | Uncertainty in apFlux (stub) [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on: the magnitude of 1 DN/s [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the source position, a factor in the fluxes; null when the image has no map |
| `scienceFlux` | float, nullable | no, always null | Forced PSF flux on science image (stub) [nJy] |
| `scienceFluxErr` | float, nullable | no, always null | Uncertainty in scienceFlux (stub) [nJy] |
| `refFlux` | float, nullable | no, always null | Forced PSF flux on reference image (stub) [nJy] |
| `refFluxErr` | float, nullable | no, always null | Uncertainty in reference Flux (stub) [nJy] |
| `diffimglimmag` | float, nullable | no, always null | Expected 5-sigma limiting magnitude of difference image (stub) [mag] |
| `psfQfit` | float, nullable | no, always null | PSF-fit quality parameter |
| `psfCfit` | float, nullable | yes | PSF-fit chi parameter |
| `psfRChi2` | float, nullable | yes | Reduced chi-square of PSF fit |
| `psfNdata` | int, nullable | yes | Number of pixels used in PSF fit |
| `sharpness` | float, nullable | yes | DAOFIND sharpness: the central pixel's excess over its neighbors, over the smoothed peak; high for a cosmic ray, low for an extended source |
| `roundness1` | float, nullable | yes | DAOFIND roundness from the source's symmetry about its center (SROUND); 0 is round |
| `roundness2` | float, nullable | yes | DAOFIND roundness: the difference of the Gaussian fit heights along x and y over their mean (GROUND); 0 is round |
| `elongation` | float, nullable | yes | Ratio of the source's windowed long to short width (AWIN_IMAGE / BWIN_IMAGE); 1 is round |
| `peak` | float, nullable | no, always null | Peak pixel value in source stamp [DN] |
| `extendedness` | float, nullable | no, always null | Probability of being extended (stub) |
| `reliability` | float, nullable | yes | Real/bogus score from the RuBR-AT classifier, 0 (bogus) to 1 (real); null when the detection was not scored |
| `reliabilityThreshold` | float, nullable | yes | Score at or above which the classifier calls a detection real |
| `reliabilityVersion` | string, nullable | yes | Identifier of the real/bogus model that produced the score |
| `ixx` | float, nullable | no, always null | Adaptive second moment Ixx (stub) [arcsec^2] |
| `iyy` | float, nullable | no, always null | Adaptive second moment Iyy (stub) [arcsec^2] |
| `ixy` | float, nullable | no, always null | Adaptive second moment Ixy (stub) [arcsec^2] |
| `ixxErr` | float, nullable | no, always null | Uncertainty in ixx (stub) [arcsec^2] |
| `iyyErr` | float, nullable | no, always null | Uncertainty in iyy (stub) [arcsec^2] |
| `ixyErr` | float, nullable | no, always null | Uncertainty in ixy (stub) [arcsec^2] |
| `elong` | float, nullable | no, always null | Elongation of source: ratio of major to minor axis (stub) |
| `psfFitFlags` | long | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags; bit definitions follow the photutils version used by the pipeline |
| `pixelFlags_saturated` | boolean, nullable | no, always null | Source has saturated pixels (stub) |
| `pixelFlags_bad` | boolean, nullable | no, always null | Source has bad pixels (stub) |
| `pixelFlags_edge` | boolean, nullable | no, always null | Source is near detector edge (stub) |
| `pixelFlags_cr` | boolean, nullable | no, always null | Source has cosmic ray pixels (stub) |
| `centroid_flag` | boolean, nullable | yes | Centroid measurement failed (position outside image, at a fit bound, or non-finite) |
| `apFlux_flag` | boolean, nullable | no, always null | Aperture flux measurement failed (stub) |
| `psfFlux_flag` | boolean, nullable | yes | PSF flux measurement failed (non-positive or non-finite flux, non-convergence, or missing covariance) |
| `scienceFlux_flag` | boolean, nullable | no, always null | Science flux measurement failed (stub) |
| `refFlux_flag` | boolean, nullable | no, always null | Reference flux measurement failed (stub) |
| `isSSCandidate` | boolean, nullable | yes | Suspected solar system object: a known SS object is predicted within SS_CANDIDATE_SEP_ARCSEC of this source (see ssMatches); null if association was not run for this detection |
| `firstRefMjd` | double, nullable | yes | Start MJD of the earliest exposure, among those coadded into the reference image this detection was made against, whose footprint holds this position; null if none does (UTC scale) [MJD] |
| `lastRefMjd` | double, nullable | yes | Start MJD of the latest exposure, among those coadded into the reference image this detection was made against, whose footprint holds this position; null if none does (UTC scale) [MJD] |
| `refMayContainObject` | boolean, nullable | no, always null | true if the object was first detected at or before lastRefMjd, so its light may be in the template; a date comparison, not a measurement (stub) |
| `field` | int | yes | Roman field identifier |
| `hp6` | int | yes | HEALPix index at nside=64 (order 6) |
| `hp9` | int | yes | HEALPix index at nside=512 (order 9) |
| `pid` | long | yes | Processing ID for science image |
| `observation_id` | string, nullable | yes | Roman observation ID: concatenated observation hierarchy including the exposure counter; uniquely identifies the Roman exposure |
| `program` | int, nullable | yes | Roman program number (negative for simulations) |
| `plan` | int, nullable | yes | Roman execution plan number |
| `pass` | int, nullable | yes | Roman pass number |
| `segment` | int, nullable | yes | Roman segment number |
| `observation` | int, nullable | yes | Roman observation number within the segment |
| `visit` | int, nullable | yes | Roman visit number; a visit groups multiple exposures, so this is NOT a per-image identifier; use expId or observation_id for that |
| `exposure` | int, nullable | yes | Roman exposure counter within the visit |
| `survey` | string, nullable | yes | Survey title of the program (null when the program is not yet in the Surveys table) |

Declared but not in the schema: `ssObjectId`, `timeWithdrawnMjd`, `trailFlux`, `trailFluxErr`, `trailLength`, `trailAngle`, `dipoleMeanFlux`, `dipoleFluxErr`, `dipoleLength`, `dipoleAngle`.

### The `diaForcedSource` record

Forced photometry measurement at a diaObject position.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaForcedSourceId` | long | yes | Unique identifier for this forced source measurement |
| `diaObjectId` | long | yes | Associated diaObject identifier |
| `expId` | long | yes | RAPID-assigned exposure identifier |
| `detector` | int | yes | Detector (SCA) number |
| `ra` | double | yes | Right ascension of forced measurement position; ICRS [deg] |
| `dec` | double | yes | Declination of forced measurement position; ICRS [deg] |
| `band` | string, nullable | yes | Filter band name |
| `psfFlux` | float, nullable | yes | Forced PSF flux on difference image [nJy] |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `scienceFlux` | float, nullable | yes | Forced PSF flux on science image (stub) [nJy] |
| `scienceFluxErr` | float, nullable | yes | Uncertainty in scienceFlux (stub) [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on: the magnitude of 1 DN/s [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the measured position, a factor in the fluxes; null when the image has no map |
| `midpointMjd` | double | yes | Effective mid-observation time: the exposure start plus half the exposure time (UTC scale) [MJD] |
| `timeProcessedMjd` | double | yes | Time measurement was processed (UTC scale) [MJD] |

Declared but not in the schema: `timeWithdrawnMjd`.

### The `diaObject` record

Astronomical object derived from DIASources.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaObjectId` | long | yes | Unique identifier for this object |
| `ra0` | double | yes | First measured right ascension of object centroid; ICRS [deg] |
| `dec0` | double | yes | First measured declination of object centroid; ICRS [deg] |
| `meanRa` | double, nullable | yes | Mean right ascension of object centroid; ICRS [deg] |
| `meanDec` | double, nullable | yes | Mean declination of object centroid; ICRS [deg] |
| `raSigma` | float, nullable | yes | Standard deviation of associated right ascensions [deg] |
| `decSigma` | float, nullable | yes | Standard deviation of associated declinations [deg] |
| `nDiaSources` | int | yes | Total number of associated DIASources, over the whole history |
| `nDiaCoverage` | int, nullable | yes | Number of L2 images whose footprint held the object position, over the whole history |
| `firstDiaSourceMjd` | double, nullable | yes | MJD of earliest associated diaSource (UTC scale) [MJD] |
| `lastDiaSourceMjd` | double, nullable | yes | MJD of latest associated diaSource (UTC scale) [MJD] |
| `validityStartMjd` | double | yes | Start of validity interval for this object summary (UTC scale) [MJD] |
| `photoZ` | float, nullable | no, always null | Photometric redshift of the object or its host (stub) |
| `photoZErr` | float, nullable | no, always null | Uncertainty of photoZ (stub) |
| `F062PsfFluxMean` | float, nullable | yes | Mean PSF flux in F062 [nJy] |
| `F062PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F062PsfFluxMean [nJy] |
| `F062PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F062 [nJy] |
| `F062PsfFluxNdata` | int, nullable | yes | Number of F062 measurements |
| `F062PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F062 [nJy] |
| `F062PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F062 [nJy] |
| `F062PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F062 epochs [nJy/day] |
| `F062PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F062 [nJy] |
| `F087PsfFluxMean` | float, nullable | yes | Mean PSF flux in F087 [nJy] |
| `F087PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F087PsfFluxMean [nJy] |
| `F087PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F087 [nJy] |
| `F087PsfFluxNdata` | int, nullable | yes | Number of F087 measurements |
| `F087PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F087 [nJy] |
| `F087PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F087 [nJy] |
| `F087PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F087 epochs [nJy/day] |
| `F087PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F087 [nJy] |
| `F106PsfFluxMean` | float, nullable | yes | Mean PSF flux in F106 [nJy] |
| `F106PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F106PsfFluxMean [nJy] |
| `F106PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F106 [nJy] |
| `F106PsfFluxNdata` | int, nullable | yes | Number of F106 measurements |
| `F106PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F106 [nJy] |
| `F106PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F106 [nJy] |
| `F106PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F106 epochs [nJy/day] |
| `F106PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F106 [nJy] |
| `F129PsfFluxMean` | float, nullable | yes | Mean PSF flux in F129 [nJy] |
| `F129PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F129PsfFluxMean [nJy] |
| `F129PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F129 [nJy] |
| `F129PsfFluxNdata` | int, nullable | yes | Number of F129 measurements |
| `F129PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F129 [nJy] |
| `F129PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F129 [nJy] |
| `F129PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F129 epochs [nJy/day] |
| `F129PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F129 [nJy] |
| `F146PsfFluxMean` | float, nullable | yes | Mean PSF flux in F146 [nJy] |
| `F146PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F146PsfFluxMean [nJy] |
| `F146PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F146 [nJy] |
| `F146PsfFluxNdata` | int, nullable | yes | Number of F146 measurements |
| `F146PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F146 [nJy] |
| `F146PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F146 [nJy] |
| `F146PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F146 epochs [nJy/day] |
| `F146PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F146 [nJy] |
| `F158PsfFluxMean` | float, nullable | yes | Mean PSF flux in F158 [nJy] |
| `F158PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F158PsfFluxMean [nJy] |
| `F158PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F158 [nJy] |
| `F158PsfFluxNdata` | int, nullable | yes | Number of F158 measurements |
| `F158PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F158 [nJy] |
| `F158PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F158 [nJy] |
| `F158PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F158 epochs [nJy/day] |
| `F158PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F158 [nJy] |
| `F184PsfFluxMean` | float, nullable | yes | Mean PSF flux in F184 [nJy] |
| `F184PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F184PsfFluxMean [nJy] |
| `F184PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F184 [nJy] |
| `F184PsfFluxNdata` | int, nullable | yes | Number of F184 measurements |
| `F184PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F184 [nJy] |
| `F184PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F184 [nJy] |
| `F184PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F184 epochs [nJy/day] |
| `F184PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F184 [nJy] |
| `F213PsfFluxMean` | float, nullable | yes | Mean PSF flux in F213 [nJy] |
| `F213PsfFluxMeanErr` | float, nullable | yes | Uncertainty in F213PsfFluxMean [nJy] |
| `F213PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in F213 [nJy] |
| `F213PsfFluxNdata` | int, nullable | yes | Number of F213 measurements |
| `F213PsfFluxMin` | float, nullable | yes | Minimum PSF flux in F213 [nJy] |
| `F213PsfFluxMax` | float, nullable | yes | Maximum PSF flux in F213 [nJy] |
| `F213PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two F213 epochs [nJy/day] |
| `F213PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in F213 [nJy] |

### The `ssMatch` record

Known solar system object predicted near the triggering source (stub).

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `designation` | string | yes | MPC designation of the solar system object |
| `ra` | double | yes | Predicted right ascension of the object at midpointMjd; ICRS [deg] |
| `dec` | double | yes | Predicted declination of the object at midpointMjd; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the object, East of North [deg] |
| `predVMag` | float, nullable | yes | Predicted V-band magnitude from MPC H/G photometric parameters; null when the object has no catalogued H [mag] |

### The `refMatch` record

Reference-image catalog source near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `sourceId` | string | yes | SExtractor NUMBER of the reference source, unique within this field's mosaic catalog |
| `ra` | double | yes | Right ascension of the reference source; ICRS [deg] |
| `dec` | double | yes | Declination of the reference source; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the reference source, East of North [deg] |
| `classStar` | float | yes | SExtractor CLASS_STAR star/galaxy score (1 = point-like); the star/galaxy array split uses providers.REFCAT_STAR_MIN_CLASS, recorded here so consumers can re-cut |
| `flags` | int | yes | SExtractor extraction FLAGS bitmask of the reference source (2 = blended, 4 = saturated, ...) |
| `magAuto` | float, nullable | yes | Kron-like automatic-aperture magnitude MAG_AUTO (AB, on the reference image's MAGZP); null when the measurement failed [mag] |
| `magErrAuto` | float, nullable | yes | Uncertainty in magAuto; null with magAuto [mag] |
| `elong` | float, nullable | yes | SExtractor ELONGATION (major/minor axis ratio) |
| `fwhm` | float, nullable | yes | FWHM assuming a Gaussian core (FWHM_IMAGE) [arcsec] |
| `halfLightRadius` | float, nullable | yes | Radius enclosing half of the source flux (FLUX_RADIUS at fraction 0.5); with magAuto, supports size-normalized host separations [arcsec] |
| `kronRadius` | float, nullable | yes | Kron aperture scale factor (KRON_RADIUS, dimensionless; multiplies the profile's A_IMAGE per SExtractor convention) |

### The `nedMatch` record

NED candidate host galaxy near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `prefName` | string | yes | NED preferred object name; the key for any NED lookup (NED has no stable numeric object id in this product) |
| `ra` | double | yes | Right ascension of the NED object; ICRS [deg] |
| `dec` | double | yes | Declination of the NED object; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the NED object, East of North [deg] |
| `type` | string, nullable | yes | NED preferred object type (G, GPair, QSO, ...); null when NED has not classified the entry. |
| `z` | float, nullable | yes | NED preferred redshift; null when NED has none. Frame is as published (assumed heliocentric, not CMB-corrected; NED does not document this); check zFlag before using |
| `zUnc` | float, nullable | yes | Uncertainty in z; null when NED gives none |
| `zFlag` | string, nullable | yes | NED redshift code: technique (S = spectroscopic, P = photometric, M = modelled) + 2-char method + optional '?' (uncertain), e.g. 'SLS'. Require zFlag[0] == 'S' for a secure host redshift; without this z is not interpretable |

### The `lvsMatch` record

NED-LVS local-volume galaxy near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `prefName` | string | yes | NED preferred object name (NED-LVS objname); the same name as nedMatch.prefName, so the two arrays join by it |
| `ra` | double | yes | Right ascension of the galaxy; ICRS [deg] |
| `dec` | double | yes | Declination of the galaxy; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the galaxy, East of North [deg] |
| `objType` | string, nullable | yes | NED preferred object type (G, GPair, ...) |
| `z` | float, nullable | yes | NED-LVS fiducial redshift, heliocentric; null when none |
| `zUnc` | float, nullable | yes | Uncertainty in z; null when unpublished |
| `zTech` | string, nullable | yes | How z was measured: SPEC, PHOT, UNKN, INFD (inferred) or MOD (modelled); the redshift-quality handle |
| `zQual` | boolean | yes | NED-LVS redshift quality flag: True = flagged UNRELIABLE (NED-LVS polarity, kept as published) |
| `distMpc` | float, nullable | yes | The distance NED-LVS adopts for this galaxy [Mpc] |
| `distMpcUnc` | float, nullable | yes | Uncertainty in distMpc [Mpc] |
| `distMethod` | string, nullable | yes | Which measurement distMpc came from: 'Redshift' (from z; 99% of galaxies) or 'zIndependent' (a NED-D measurement; Cepheids, TRGB, SNe Ia, ...; distMpc is then that value) |
| `diam` | float, nullable | yes | Angular major-axis diameter 2a; null when NED-LVS has no fiducial diameter (~19% of galaxies) [arcsec] |
| `diamBA` | float, nullable | yes | Minor-to-major axis ratio of the diameter ellipse |
| `diamPA` | float, nullable | yes | Position angle of the diameter ellipse, East of North [deg] |
| `diamQual` | boolean | yes | NED-LVS diameter quality flag: True = flagged HIGHLY UNCERTAIN (NED-LVS polarity, kept as published) |
| `ebv` | float, nullable | yes | Foreground Milky Way reddening E(B-V), Schlafly & Finkbeiner 2011 [mag] |
| `magKs` | float, nullable | yes | 2MASS Ks apparent magnitude, Vega system [mag] |
| `magKsUnc` | float, nullable | yes | Uncertainty in magKs [mag] |
| `magW1` | float, nullable | yes | WISE W1 apparent magnitude, Vega system [mag] |
| `magW1Unc` | float, nullable | yes | Uncertainty in magW1 [mag] |
| `magNUV` | float, nullable | yes | GALEX NUV apparent magnitude, AB system [mag] |
| `magNUVUnc` | float, nullable | yes | Uncertainty in magNUV [mag] |
| `sfr` | double, nullable | yes | Star-formation rate from the FUV+W4 hybrid scaling relation [Msun/yr] |
| `sfrUnc` | double, nullable | yes | Uncertainty in sfr [Msun/yr] |
| `mStar` | double, nullable | yes | Stellar mass from the W1 luminosity scaling relation [Msun] |
| `mStarUnc` | double, nullable | yes | Uncertainty in mStar [Msun] |

### The `gaiaMatch` record

Gaia DR3 source near the triggering source, at its epoch.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `sourceId` | long | yes | Gaia DR3 source_id (stable within DR3; changes between releases) |
| `ra` | double | yes | Right ascension of the source PROPAGATED by proper motion to the triggering source's epoch (mjdobs); ICRS [deg] |
| `dec` | double | yes | Declination of the source at the triggering source's epoch; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position, at its epoch [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the Gaia source, East of North [deg] |
| `pmRA` | float, nullable | yes | Proper motion in right ascension, pmra*cos(dec) [mas/yr] |
| `pmDec` | float, nullable | yes | Proper motion in declination [mas/yr] |
| `parallax` | float, nullable | yes | Parallax [mas] |
| `parallaxUnc` | float, nullable | yes | Uncertainty in parallax [mas] |
| `ruwe` | float, nullable | yes | Renormalised unit weight error of the astrometric fit; > 1.4 suggests a poor single-star fit (binary, blend) |
| `magG` | float, nullable | yes | Mean G magnitude, Vega [mag] |
| `magBP` | float, nullable | yes | Mean integrated BP magnitude, Vega [mag] |
| `magRP` | float, nullable | yes | Mean integrated RP magnitude, Vega [mag] |
| `bpRp` | float, nullable | yes | BP - RP colour [mag] |
| `fluxOverErrG` | float, nullable | yes | Mean G flux divided by its error; low values at a given magnitude indicate variability |
| `variable` | boolean | yes | True if Gaia's variability analysis classified the source as VARIABLE (phot_variable_flag); False also when not analysed |
| `nonSingleStar` | int | yes | Gaia non_single_star bit flags: 0 none, 1 astrometric binary, 2 spectroscopic binary, 4 eclipsing binary |
| `inQsoCandidates` | boolean | yes | True if the source is in Gaia's quasar-candidates table |
| `inGalaxyCandidates` | boolean | yes | True if the source is in Gaia's galaxy-candidates table |
| `probStar` | float, nullable | yes | DSC combined-model probability that the source is a star |
| `probGalaxy` | float, nullable | yes | DSC combined-model probability that the source is a galaxy |
| `probQuasar` | float, nullable | yes | DSC combined-model probability that the source is a quasar |
| `duplicatedSource` | boolean | yes | True if Gaia removed another source within ~2 arcsec during processing (possible blend or duplicate) |
| `ipdFracMultiPeak` | int | yes | Percentage of Gaia image windows with more than one peak; high values indicate a blend or resolved pair |

## The contract: best information at the time (2026-10-24)

An alert carries the best information at the time it is made, latency
over completeness ({ref}`ruling <decision-association-in-difference>`).
The `packet` stage that replaced this one reads the object catalog as it
stands when it runs: the trigger's object and its members whose source
sets are official, and the difference images of the forced-photometry
window that exist then, recording exactly what it read. A packet's
history is the detections known at its read and before its trigger. A
late epoch appears in alerts issued after it arrives, never in those
already sent; an epoch replaced later leaves the history of alerts made
after the replacement, not of those already sent. Observations do not
arrive in order, and nothing waits for them to.

Every accepted detection is alertable, wherever it falls on its image
({ref}`ruling <decision-association-by-source-field>`). A source is
associated in the field it falls in, against that field's objects and
its neighbours', and founds an object there when nothing matches, so
every source the run's `[associate]` table accepts is a member of an
object and triggers a packet. Under `dev`'s rule a source outside its
image's own field could only join an existing object, and on the
injected SCA 8 footprint 0.40 of the injected sources were alerted
against 0.96 detected; under the field rule 0.97 of the detected are
alerted, at the same purity per magnitude. The forced-photometry window
is the images covering the object, whichever field each is centred on.

## The retired stage

The `alerts` stage builds an Avro container for one finalized difference
image and records each alert in an outbox. It lands on the pipeline
repository's `rebuild` branch
(`rapidpipe/stages/alerts.py`, `rapidpipe/science/alerts/`,
`rapidpipe/db/alerts.py`, `rapidpipe/products/alertcontainer.py`,
`rapidpipe/settings/alerts.toml`, migration
`20260924-07-alert-outbox.sql`), ported from `dev`'s
`pipeline/produceAlertsForProcDate.py` and `alerts/` (schema
`rapid.v00_04`). Every ported stage minimises differences from `dev` and
leaves optional features designed in but off by default. The
[foundation](foundation) page fixes the vocabulary; this page states how
the stage meets it and amends two of its paragraphs below.

## In plain terms

The stage reads the image's sources from a named source set, their
objects from named association sets (one per field the image touches),
and the objects' statistics from the sets that describe them. As `dev`
does, it builds one Avro alert per unflagged, associated source and
writes them into one container with `dev`'s summary JSON.

Each outbox row names the alert's container, Avro block and record
position within both. `dev` writes files only, with no database row
naming an alert. The rebuild needs that row, so the stage registers the
container and outbox row set as its own products in the transaction
that writes the rows.

Kafka publication, alert naming and two of the three cutout images were
ported as designed-in, off-by-default mechanisms, as `dev` leaves them.
`dev` never calls its naming procedures or Kafka publisher from the
pipeline path. The `packet` stage that replaced this one fills all three
cutouts and publishes to Kafka (the Cutouts and Kafka sections below).

## Inputs

Unit: detector-image. `--inputs` is an input-set manifest, stage
`input-set`, not a producing stage's completion manifest:

| Part | Content | Used for |
|---|---|---|
| `outputs[]` `difference-image`, exactly one | the finalized instance; its key `differencer` must equal `[alerts] diff_flavor`; member role `difference`, size and SHA-256 verified | `cutoutDifference`; the `diffimages` row (`pid`), looked up through `diffimages.instance` |
| `outputs[]` `reference-catalog`, at most one | its primary member, a SExtractor catalog; this kind's registration block is not fixed yet, so none is required | `refStarMatches`/`refGalaxyMatches` when `[alerts] refcat` is set; absent means both stay null |
| `inputs.result_sets` | instance ids, classified by looking up each one's kind in `product_instances`: exactly one `source-set`, one or more `association-set`, any number of `statistics-set`, and any number of `pruned-set`, each complete | the source, association and statistics rows, each association set's lineage (below), and, where named, the pairs each pruned set excludes from history |

A statistics set must describe exactly one named association set, and
each association set may have at most one describing statistics set;
either violation exits 65. Here, "describes" means that a value in the
statistics set's `product_instances.logical_key` equals the association
set's instance id. This rule is not fixed elsewhere on rebuild; the
fixture uses `{"membership": <set>}`. Without a describing statistics
set, the stage uses `dev`'s fallback for objects whose statistics have
not run: null sigmas and a count of `merges` rows for `nDiaSources`.

A pruned set's logical-key base must equal a named association set's
instance id, and each association set may have at most one pruned set;
either violation exits 65. Every read of the base association set's
chain excludes the pairs listed in the pruned set: a `merges` row whose
`(aid, sid)` appears in `prunedmerges` supplies no association and is
excluded from the `nDiaSources` fallback and history. A trigger whose only
`merges` rows are excluded is dropped as unassociated.

Without a named pruned set, the stage reads every pair as before and
records `"none"` in the execution record's `notes.pruned_sets`.
Otherwise, that note lists the applied pruned sets. They appear in
`inputs.result_sets` and become dependencies of the alert container.

A worked example, with two fields:

```json
{
  "schema_version": "1",
  "run": "01J8Y6QZ3M00000000000000RN",
  "unit": {"kind": "detector-image", "id": "e20260821001234/SCA07"},
  "stage": "input-set",
  "attempt": "01J8Y6QZ3M00000000000000AT",
  "execution_record": "exec/01J8Y6QZ3M00000000000000AT.json",
  "inputs": {
    "manifest": "inputs/manifest.json",
    "products": {},
    "result_sets": [
      "01J8Y6QZ3M00000000000SRCS1",
      "01J8Y6QZ3M00000000000ASSC1", "01J8Y6QZ3M00000000000STAT1",
      "01J8Y6QZ3M00000000000ASSC2", "01J8Y6QZ3M00000000000STAT2"
    ]
  },
  "outputs": [
    {
      "kind": "difference-image", "format_version": "1",
      "instance": "01J8Y6QZ3M0000000000000D1F",
      "key": {"l2": "01J8Y6QZ3M00000000000000L2",
              "reference": "01J8Y6QZ3M0000000000000REF",
              "differencer": "zogy", "settings_hash": "sha256:0000...0000"},
      "primary": "diff/zogy_diffimage_masked.fits",
      "members": [{"role": "difference", "path": "diff/zogy_diffimage_masked.fits",
                   "bytes": 164160, "sha256": "sha256:..."}],
      "registration": {}
    },
    {
      "kind": "reference-catalog", "format_version": "1",
      "instance": "01J8Y6QZ3M00000000000RCAT1",
      "key": {"reference": "01J8Y6QZ3M0000000000000REF", "catalog_type": "sextractor"},
      "primary": "ref/refimage_sexcat.txt",
      "members": [{"role": "catalog", "path": "ref/refimage_sexcat.txt",
                   "bytes": 1234, "sha256": "sha256:..."}],
      "registration": {}
    }
  ]
}
```

The image touches fields 5321 and 5322, each with its own association
set and describing statistics set. The five `result_sets` entries carry
no roles. The stage identifies them by kind and, for statistics sets,
the association set each instance is registered under, never by its
position in the list.

## What it reads

Sources are read through the `sources` parent table. Its per-date,
per-detector children inherit from `sources`, so a `result_set` filter
on the parent covers every row. Objects and merges come from step 1's
per-field tables, `astroobjects_<field>` and `merges_<field>`, and
statistics from `astroobjectsmeta_<field>`. These standalone tables
have no shared parent; the stage builds each name with
`rapidpipe.db.objects.field_table_names`. A named association set's
logical-key `field` must be a non-negative integer or its decimal
string. An invalid field or a missing field table exits 65.

### Lineage

Crossmatch can extend an earlier association set, named by `base` in
the extending set's logical key. The extending set's
`merges`/`astroobjects` rows hold only new detections and newly created
objects; a known object's `astroobjects` row stays in the set that
created it. The stage resolves each named association set's full chain,
newest first, with `rapidpipe.db.objects.association_chain`; a broken
chain exits 65. Base sets are appended to `inputs.result_sets` and
become dependencies of this attempt, just like directly named sets.
Statistics sets need no chain: `statistics` computes each set over the
whole membership, including bases, and keys it directly to that
membership.

### Sources, associations and history

The stage reads `sources` whose `result_set` is the source set and
whose `pid` is the finalized instance's `diffimages` row. Sources with
`flags <> 0` are counted and listed as dropped in the summary, reason
`flagged`, and never assembled, following `dev`'s `iter_sources`.
Alertable sources have `flags = 0`; they are joined to `filters` for
`band` and `exposures` for `exptime`, then ordered by `sid`.

For each alertable source, the stage finds a `merges` row in any named
association set's chain and joins it to that set's `astroobjects`.
When several sets in a chain have the row, the newest wins. When a
source has several `merges` rows, the lowest `aid` wins.
`nDiaSources` comes from the describing statistics set's `nsources`
where one exists; otherwise it counts the object's `merges` rows
across the whole chain, `dev`'s fallback before an object's statistics
have run. A source with no `merges` row in any chain is dropped as
`unassociated`. A `merges` row with no matching `astroobjects` row
anywhere in its chain is dropped as `orphan`, `dev`'s
`AssociationError` case.

History, `prvDiaSources`, consists of the object's other `merges` rows
across its association set's chain, joined back to `sources` in any
result set. Those rows are the association set's frozen dependencies,
not this attempt's. As in `dev`, history is bounded by time, with no
count limit: it reaches back `[alerts] prv_window_days` before the
source's `mjdobs` and has no upper bound. A later detection of the same
object therefore also counts as previous history. Named pruned sets'
excluded pairs are removed before applying the time window, under the
pruned-set rule above.

"Any result set" is restricted here to the source sets named by the
association chains (each key's `source_sets`). Every history and
association read must satisfy the [foundation](foundation) page's reading
rule: the source set must be complete, retained, and either the alerts
run's own or `candidate`/`current` from a selected attempt. A chain
naming a scratch or unselected source set exits 65. Only the named sets
and their bases get dependency edges on the alert container; the chain
source sets do not (open item).

An input product without a `product_instances` row, such as a reference
catalog registered by `dev`, is still read and cross-matched. It gets
no dependency edge and is recorded in the execution record's
`notes.unregistered_inputs` rather than `inputs.products`, following
`difference`'s rule for a `dev`-registered reference.

## What it writes

The stage writes one Avro object container per unit using `dev`'s
schema `rapid.v00_04`, codec `deflate` at compression level 1, and
16,000-byte sync interval. Its summary JSON keeps the shape of `dev`'s
`BatchStats.as_dict()`, adding the flagged count and full dropped list
with reasons. A unit with no alertable sources still produces a
zero-record container and a complete, empty `alert-set`.

### Registration: `alert-container` and `alert-set`

In the transaction that writes the outbox rows, the stage registers an
`alert-container` file product (container and summary members) and an
`alert-set` result set (no members, the container's key, `complete`
true, and `row_count` equal to the outbox rows written). `alerts` both
produces and initially registers these outputs; every other stage
writes a manifest for a separate `register` run.

`register` can validate and replay the same manifest. It checks the
`alert-container` and `alert-set` entries, including every member's
role, path, size and SHA-256, against what `alerts` wrote and adds
nothing. This is the same no-op replay other kinds get, and requires
`register` to know both kinds. This amends the products page's "Alert
names are not a file product" paragraph, which said `register` records
the container. The stage initially records it; standalone `register`
replays it.

Registration precedes the outbox insert because outbox rows have
immediate foreign keys to `product_instances` and `result_sets`.
This reverses the originally specified order. Both still commit in one
transaction, with nothing visible half-written.

`register` learns both kinds. The `alert-container` validator requires
the `container` and `summary` member roles and the registration fields
below. `alert-set` is validated as a result set with registration
`{row_count, table: "alert_outbox"}`. Registering either writes only its
own instance row, as for a `source-catalog` entry today. The outbox rows
and container bytes are the science content; both are durable when
either manifest is registered.

The container's registration block contains `alert_count`,
`dropped_count`, `schema_version`, the finalized
`difference` instance, the registered reference-catalog instance when
one was read, and the sets it read, as both lists and, for convenience,
the first of each list: `association_sets` and `association_set`,
`statistics_sets` and `statistics_set`. A singular value is null only
when its list is empty. Dependencies are recorded for the difference
instance, a registered reference-catalog instance, every named
association and statistics set, every base set a lineage chain pulled
in, and every named pruned set; an unregistered reference catalog gets
no edge, per "What it reads" above.

On success, the stage sets `diffimages.nalertpackets = 1` on the
finalized instance's `diffimages` row. Matching both `instance` and
`run` limits the update to the row this run's `register` created. An
instance belonging to another run matches no row; the stage logs a
warning and records the count in the execution record's notes without
failing.

### Recovery

Rerunning an attempt whose commit landed recovers the existing result
without duplication. The stage regenerates the container and summary
from the same inputs, with the same records in the same order and
deflate at level 1. It derives the sync marker from the SHA-256 of the
attempt id instead of using `dev`'s random marker. Embedded schema
field keys are sorted because `fastavro` otherwise orders them by the
process's hash seed. Every alert shares one `timeProcessedMjd`, reused
from the outbox rows; `dev` uses a separate timestamp per alert.

The stage checks regenerated bytes, members and locators against the
registered and written result; any difference exits 70. The live
service `NED` is the one input that can change a rerun's bytes.

### The alert outbox

`alert_outbox` is a new table, one row per alert, written by the stage
alongside its two registrations:

| Column | Meaning |
|---|---|
| `id` | the row's own id |
| `run`, `attempt` | this alerts attempt |
| `instance` | the registered `alert-container` instance |
| `result_set` | the registered `alert-set` instance |
| `alert_name` | null (below) |
| `candidate` | the source's `sid`, the alert's `diaSourceId` |
| `object` | the associated object's `aid`, the alert's `diaObjectId` |
| `pid` | the finalized difference instance's `diffimages` row |
| `first_seen_mjd` | `diaObject.firstDiaSourceMjd`: the minimum `mjdobs` over the trigger and its previous detections |
| `ra`, `dec` | the trigger source's `ra`, `dec` |
| `record_ordinal` | the record's 0-based position in the whole container; `UNIQUE (instance, record_ordinal)` |
| `block_offset`, `block_length` | the byte offset and size (sync marker included) of the Avro block holding this record, read back with `fastavro.block_reader` once the container is closed |
| `record_index` | the record's 0-based position within that block |
| `time_processed_mjd` | the one `timeProcessedMjd` stamped on every alert in this container |
| `schema_version` | `00.04` |
| `written_at` | when the row was written |
| `published_at`, `topic`, `publication_ref` | null: set by a publisher this port does not build (below) |

Packing follows `dev`, so a block ordinarily holds several records.
Only the compressed block has a byte range; individual records do not.
`block_offset` and `block_length` identify the block, which decodes
independently against the container header. `record_index` selects the
alert from that decoded block; `record_ordinal` locates it in the whole
container, independent of block boundaries. With the default 129x129
cutouts, each alert fills its own block because `dev`'s sync interval is
16,000 bytes; only a record with no cutout is small enough to share a
block. The `packet` stage's alert is about 90 kB before the codec:
three compressed stamps of about 28 kB each (two FITS headers, the second
carrying the parent's WCS and SIP cards, then about 10 kB of RICE-coded
pixels), and 1 to 12 kB of rows. The deflated block is 35 kB on average.
The Kafka message is the same record without the container: 90 kB as a
consumer is handed it and 34 kB on the wire and the brokers, where the
producer's batches are gzipped (1,620 alerts read from the topic and
written again at 00.09, 2026-12-04;
{ref}`the wire format <decision-message-wire-format>`). At 00.08 each
stamp was 83,520 bytes of plain FITS, the block about 180 kB, and the
message was that block behind the container's 37,650-byte header, 218 kB
in all. The retired
stage's alert, with the difference cutout alone, was about 67 kB.
`UNIQUE (instance, candidate)` is the row's own idempotency key, the
same pair a rerun's recovery reads back.

This amends the general locator description in [foundation](foundation)'s
storage-layout paragraph: the locator is an Avro block plus the record's
position within it and within the container.

## Kafka

The foundation publishes packets to Kafka with its own verb, `rapidpipe
publish`, after the packet stage; the [foundation](foundation) page
states it under Publication to Kafka. What follows is the retired
stage's record.

`[publish] kafka` defaults to `false`. Setting it `true` exits 64,
"Kafka publication is not enabled in this build": the same refusal
`dev`'s own pipeline path takes, since `dev` never constructs a Kafka
producer for its pipeline stage either, only for the standalone
`alerts.cli --kafka` flag this port does not carry. No Kafka client
library is imported anywhere in the stage. The outbox's `published_at`,
`topic` and `publication_ref` columns are the publication hook: designed
in, and off, for whichever later stage or process reads unpublished
outbox rows and publishes them.

## Alert naming

`alert_name` stays null. `dev` declares an `alertnames` table and
`addAlertName`/`computeAlertName` procedures for a base-26 name scheme,
but no path in `dev`'s pipeline or CLI calls them; naming is unused
legacy machinery there too. The rebuild ports nothing of it and leaves
naming for the team to decide.

## Cutouts

The `packet` stage fills all three cutouts (rapid 0d503382, 2026-10-21):
`cutoutDifference` from the trigger's difference image, `cutoutScience`
from `bkg_subbed_science_image.fits` and `cutoutReference` from
`awaicgen_output_mosaic_image_resampled_gainmatched.fits`, the two read
as the difference image's neighbours in its staged window directory
(gzipped beside a gzipped image). Each is a 129x129 float32 FITS stamp
with the parent's WCS cards, the same geometry as below, and all three
are required: a trigger image that cannot be read fails the job. What
follows is the retired stage's record.

Only the difference cutout was populated: a 129x129 pixel stamp cut from
the finalized difference instance's `difference` member with astropy
(`dev` uses fitsio through a temporary file; the rebuild reads the FITS
data directly), centered on the source's fitted position plus one pixel
(`xfit+1`, `yfit+1`, `dev`'s 1-based FITS convention), off-chip pixels
filled with 0.0. The science and reference cutouts were null in that
port: `dev` cuts them from the background-subtracted science image and
the resampled, gain-matched reference, neither of which was an input-set
member the stage could name.

## Cross-matches

`ssMatch` runs only when `[alerts] kona_file` names a file; the default
is empty, and an empty setting skips the KONA prediction import
entirely, so nothing imports `rapid_kona` in the default path. `NED`
cross-matching does not run: the packet stage leaves `nedMatches` null,
where `dev`'s own `ned_match` defaults on. The astroquery reader and
matcher ported from `dev`'s earlier copy were deleted uncalled (rapid PR
467), and `dev`'s local HATS mirror of NED is not ported. The
reference-catalog cross-match (`refMatch`) runs when `[alerts] refcat` is set and the
input set's `reference-catalog` entry is present.

## Settings

`rapidpipe/settings/alerts.toml`:

| Setting | Default | `dev` |
|---|---|---|
| `[alerts] diff_flavor` | `zogy` | `dev` defaults to `sfft`; `zogy` was ruled. Must equal the input set's `difference-image` key. |
| `[alerts] stamp_half_width` | 64 | `STAMP_HALF_WIDTH`, giving 129x129 stamps |
| `[alerts] kona_file` | empty | `dev`'s `kona_file`; empty skips `ssMatch` and its import |
| `[alerts] ned` | false | `dev`'s `ned_match` defaults on; off was ruled, and it is never on in a test run |
| `[alerts] refcat` | true | `dev`'s `refcat_match` |
| `[alerts] prv_window_days` | 365.25 | `dev`'s `PRV_WINDOW_DAYS` |
| `[archive] codec` | `deflate` | `dev`'s `archive_codec` |
| `[archive] compression_level` | 1 | `dev`'s `open_alert_archive` level |
| `[publish] kafka` | false | Kafka publication; `true` exits 64 |
| `[publish] topic` | empty | unused while `kafka` is false |

## Exit codes

| Code | When |
|---|---|
| 0 | the container, summary, outbox rows and both registrations were written, including an empty container for zero alertable sources, a recovered rerun that regenerates identical bytes, and `--dry-run` |
| 64 | an unknown or invalid setting, `[publish] kafka = true`, an unreadable `kona_file`, or a bad `RAPIDPIPE_ALERTS_DATABASE` |
| 65 | the input manifest is not an `input-set` manifest or its unit is not `detector-image`; the difference-image entry is absent, duplicated, or its differencer is not `diff_flavor`; a member fails its size or SHA-256 check, or the difference image is unreadable; a named result set is unregistered, of an unknown kind, or incomplete; the input set does not name exactly one source set or no association set; a statistics set describes no named association set, or two describe one; a pruned set names a base association set not among the input's own association sets, or two pruned sets name the same base; a named association set's field is not a non-negative integer or has no field tables; a lineage chain is broken; the source set was loaded from a different difference instance; or the difference instance has no `diffimages` row |
| 70 | a recovered rerun whose regenerated bytes or locators differ from what was registered, for example because `NED` is live and on; a registered record that reads back differently from what was written; or any unclassified error |
| 75 | the database cannot be reached, or the connection is lost mid-transaction |

## Local execution

`make stage-alerts` runs the stage fixture against a fake database
(`rapidpipe/selftest/support/fakealertsdb.py`, `load`'s fake-database
pattern) seeded with two fields, each with its own association and
statistics sets, and a mix of sources: flagged, orphaned, unassociated,
associated with history, and one only reachable through a lineage base
set; the fixture decodes the container with fastavro and checks each
record, its block locator and its outbox row against the seed. The same
path against PostgreSQL is `tests/db/test_alerts.py`.
