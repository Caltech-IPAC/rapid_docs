# The alerts stage and the alert packet

**Status: retired** (the stage); the alert packet section is current, read from the registry on 2027-01-02

The module this page describes was retired from the `rebuild` branch with
the run model. The [foundation](foundation) page states what replaced it;
this page stays as the record of the port until the replacement's own page
supersedes it. Its first section, the alert packet, describes what the
`packet` stage that replaced it writes today.

## The alert packet, schema 00.13

Each alert is one Avro record of the schema `rapid.v00_13`, version
`00.13`. The schema files are
`rapid_alert_packet/schema/00/13/rapid.v00_13.<record>.avsc` in the
pipeline repository, ten records in all, and they are written from one
source, `rapidpipe/science/alerts/param_registry.py`. The tables below
are generated from that registry as of 2027-01-02 (the descriptions
shortened from Ben's review of 00.08), where `gen_schema --check` finds
the files and the registry identical. 00.09, which changed only the
three cutout fields from 00.08 in type
({ref}`compressed cutouts <decision-compressed-cutouts>`), was sent to
the topic from 2026-12-05 and stays as it was; every change from Ben's
review is in 00.10 ({ref}`ruling <decision-schema-00-10>`). 00.11
changes only the solar-system match: `isSSCandidate` and the order of
`ssMatches` follow each object's orbit uncertainty, and each `ssMatch`
carries `normSep` and `sigmaAlong`
({ref}`ruling <decision-ss-match-uncertainty>`); 00.10's files stay as
they are. 00.12 adds the trigger's forced photometry on its science and
reference images, PSF and aperture, with their flags, and makes `apFlux`
a forced, aperture-corrected flux on the difference image, null in
`prvDiaSources`
({ref}`ruling <decision-trigger-forced-photometry>`); 00.11's files stay
as they are. 00.13 adds two fields and the record `reliabilityScore`:
`injectionVersion` on the alert, which says whether synthetic sources
were added to the image, and `reliabilityScores` on `diaSource`, the list
of every real/bogus score made of the trigger
({ref}`ruling <decision-injection-and-scores>`); 00.12's files stay as
they are. A `rapid_alert_packet` that holds only 00.12 refuses a 00.13
message with an error that names the version, so a reader of the stream
upgrades the package before the first one is sent. Each
field's meaning is the schema's own `doc` string, with its unit in
square brackets; the detail a short doc string leaves out is in the list
below and in comments beside each declaration in the registry.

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
  with the object's dataset, field and founding job; it is in the
  `diaObject` record alone, as every detection's would be the same.
  No record carries the dataset in 00.10 or 00.11, until later restructures of
  the schema settle where it belongs; `expId` and `diffImageId` are
  unique within a dataset.
- `nDiaSources` counts the object's detections up to and including the
  trigger. The doc string's "over the whole history" is the older
  wording, kept with the schema files. `firstDiaSourceMjd` and
  `lastDiaSourceMjd` are the earliest and latest `midpointMjd` over the
  same detections, so the first is the object's real first detection
  even when it is older than `prvDiaSources` reaches
  ({ref}`ruling <decision-real-first-detection>`).
- Every time in a packet is the exposure's midpoint, `midpointMjd`'s
  definition: the L2 row's stored mid-time, else its start plus half its
  exposure time. That holds for the per-band slopes,
  `firstRefMjd` and `lastRefMjd` (each reference frame's), the epoch the
  Gaia positions are propagated to, and the time the solar-system
  predictions are made for. `timeProcessedMjd`, the one time that is
  not an exposure's, is the same in the alert and its `diaSource`.
- `prvDiaSources` holds the object's other detections within
  `[packet] prv_window_days` before the trigger; `prvDiaForcedSources`
  holds forced photometry at the object's founding position on every
  difference image of the last `[packet] forced_window_days` whose
  footprint holds it.
- A negative source (`isNegative` true) is measured on the negated
  difference image and stored with a positive flux; its `psfFlux` and
  `snr` are sent negative, as forced photometry's `psfFlux` is, and the
  errors stay positive
  ({ref}`ruling <decision-signed-diasource-flux>`). Its `apFlux` is
  negative too, with no negation: the packet measures it on the positive
  (sci - ref) difference image, not the negated one, and an aperture sum
  on the negated image is exactly its negative.
  `scienceFlux` in `diaForcedSource` is forced PSF photometry on the
  background-subtracted science image at the object's position, its
  Poisson term from the image's `GAINEFF` [e- per DN/s], never `GAIN`
  ({ref}`ruling <decision-effective-gain>`).
- The trigger is measured again at its own `x`, `y` (SExtractor's
  position, until the PSF fits are bounded) on the three images its
  cutouts come from: forced PSF photometry on the science and reference
  images (`scienceFlux`, `refFlux`), and forced aperture photometry on
  all three (`apFlux` on the difference, `scienceApFlux`, `refApFlux`).
  The apertures are `[packet] aperture_diameter_px` across (6 pixels,
  0.66 arcsec, as shipped), each multiplied by an aperture correction from
  its image's PSF, so aperture and PSF fluxes estimate the same total,
  the light within the PSF stamp. `sciencePsfFitFlags` and
  `refPsfFitFlags` are the fits' photutils flags, 65536 a non-finite fit;
  the aperture flags are 1 (the aperture crosses the image's edge), 2 (a
  masked pixel inside it; the flux is the sum over the rest) and 65536
  (a non-finite flux or error). The reference's fluxes are null when the
  run subtracts no background from the reference. Nothing stores these,
  so every one of them is null in `prvDiaSources`, `apFlux` included
  ({ref}`ruling <decision-trigger-forced-photometry>`).
- Each match list holds at most 3 entries (`[packet] <catalog>_max_matches`),
  nearest first (`ssMatches` by `normSep`, below), within a radius set
  per run; as shipped 12 arcsec for `ssMatches` (beyond the 129 pixel
  cutout's corners, at 10 arcsec, so an object whose orbit uncertainty
  can put it in the frame is listed), 5 arcsec for
  `refStarMatches` and `refGalaxyMatches` (split at `classStar` 0.5),
  10 arcsec for `nedMatches`, 30 arcsec for `lvsMatches` and 1 arcsec for
  `gaiaMatches`, whose catalog positions are propagated by proper
  motion to the trigger's midpoint. A list is null when its match did not
  run (switched off, or the catalog unavailable) and empty when nothing
  lies within the radius; a full list may mean a crowded neighborhood.
  `nedMatches` is not restricted to host galaxies as shipped
  (`[packet] ned_host_selection` false): at this depth an unrestricted NED
  match is about 98% non-galaxy, so cut on each match's `type`, and on
  `zFlag` starting with `S` for a secure redshift. `lvsMatches` joins to
  `nedMatches` by `prefName`. Gaia reaches G ~ 21, so most detections
  match nothing, and in the bulge the chance-coincidence rate at 1 arcsec
  is about 0.3 per detection: cut on `sep`. A Gaia or NED-LVS flag
  (`photVariableFlag`, `nonSingleStar`, `inQsoCandidates`, `inGalaxyCandidates`,
  `duplicatedSource`, `ipdFracMultiPeak`, `zQual`, `diamQual`) is null
  when the catalog copy does not hold it, never false or 0.
- A solar-system match is judged against an ellipse about the predicted
  position, aligned with the object's motion on the sky: half-width
  1 arcsec (the floor) across the motion, and along it
  `min(sqrt(1^2 + (3 sigmaAlong)^2), 4)` arcsec, where `sigmaAlong` is
  the orbit's 1-sigma position uncertainty along the motion: the
  object's heliocentric velocity across the line of sight, times the
  mean anomaly's 1-sigma uncertainty over the mean motion (JPL's
  `sigma_ma` and `n`), over its distance from Roman. `normSep` is the
  separation in units of that ellipse,
  `sqrt((along / A_along)^2 + (across / 1)^2)`. The ellipse always
  contains the 1 arcsec circle, so it widens the match only where the
  orbit needs it; an object JPL gives no uncertainty for, or a day's
  copy of the orbits written before `sigma_ma` was kept, has
  `sigmaAlong` null and the 1 arcsec circle. A run created before the
  ellipse keeps the 0.5 arcsec circle it ran with. `ssMatches` is ordered by
  `normSep`, most likely first, so an object with a poor orbit can come
  before a nearer, well-known one; `sep` is on every entry.
  `isSSCandidate` is true when the first `ssMatch` has `normSep` at most
  1, for a source of either sign: a negative source there is most likely
  the object's own hole in the reference image, a slow mover or a
  reference taken close in time, and no more a transient than a positive
  one; `isNegative` tells the two apart. The flag describes its own
  alert, so two triggers near one prediction may both be candidates. The
  floor, the multiplier, the cap and the radius are `[packet]` settings
  ({ref}`ruling <decision-ss-match-uncertainty>`).
- A field copied from a catalog keeps that catalog's column name,
  camelCased, its uncertainty suffix included, so it can be looked up in
  the catalog's own documentation: SExtractor's `MAGERR_AUTO` is
  `magErrAuto`, NED-LVS's `z_unc` is `zUnc`, Gaia's `parallax_error` is
  `parallaxErr`. A field RAPID measures itself uses Rubin's `Err` suffix
  (`psfFluxErr`)
  ({ref}`ruling <decision-schema-00-10>`).
- Each cutout is a FITS file as fpack writes it: an empty primary HDU
  and the image as a RICE tile-compressed extension (HDU 1), lossy, its
  pixels quantized to a quarter of the background noise;
  `rapid_alert_packet.read_cutout` reads one. Its pixels are not nJy:
  HDU 1's `BUNIT` gives their unit, copied from the parent image, or
  `DN/s` when the parent's header has none (all three parents are in
  DN/s: the science image is divided by its exposure time, the reference
  is gain-matched onto it, and the difference is their subtraction).
- A source triggers a packet when its SExtractor `FLAGS` are 0, of
  either sign, and at most `[packet] max_alerts` (2,000) packets are made
  per source set, the highest absolute S/N first. `psfFitFlags` is the
  separate Photutils PSF fit's flag mask on that source, so it can be
  set on a packet; its bits are photutils 3.1's, including 4096 (the
  fitted position outside the fit box, new in 3.1.0). `psfFlux` is only
  ever the PSF fit's: a source with no finite fit flux or S/N sends
  `psfFlux`, `psfFluxErr`, `snr` and `psfFitFlags` null, its forced
  aperture flux still in `apFlux`, and the `[packet] max_alerts` cut
  ranks it by SExtractor's 3 pixel aperture S/N (`xsources.fluxap1`),
  stored before the packet measures anything. RAPID's bright-footprint bit, `1 << 14`,
  is never set on these sources.
- `reliabilityScores` lists, on the trigger, every score that exists of
  it. The official score comes first when there is one: its `scorer` is
  `RuBR-AT`, and its version, score and threshold are those of
  `reliabilityVersion`, `reliability` and `reliabilityThreshold`, which
  are unchanged. The scorers the run names in `[difference] scorers`
  follow, by name and then version, with the scores stored in the table
  `xsource_scores`; a scorer without a threshold has it null. None is
  named as shipped, so the list then has the official score alone. It is
  null on a trigger with no score at all, and on every `prvDiaSources`
  entry, whose `reliability` is filled as before.
- `injectionVersion` is the run's `datasets.injected`. RAPID processes
  some images a second time with synthetic sources added, to measure
  what it finds; the field is the version of the catalogue they came
  from, and null for an image as delivered. It marks the image, so it
  does not say which source is synthetic. Packets made from an injected
  dataset are sent to no topic.
- `psfCfit` is the fit's `cfit` value; the code gives it no meaning
  beyond the doc string's "PSF-fit chi parameter".
- A `diaForcedSource`'s `psfFitFlags` is the forced fits' photutils mask,
  the difference and science fits combined, with 65536 set when a fit
  returned a non-finite flux or uncertainty. `pipelineVersion` is the
  first 8 hex of the commit the image was built from
  (`RAPID_SOURCE_REVISION`), else of the run's recorded revision, so it
  is never null. `band` is the Roman filter name (`F146`; the `filters`
  table and the packet index keep RAPID's `W146`). A `diaSource`'s
  `programCategory` is the `surveys` table's `category` for its
  exposure's program, as `survey` is its `program_title`: the L2 file's
  `meta program category` (CCS, GAS, GI, CAL, COM, ENG, ...), and SIM
  for the simulations' negative programs
  ({ref}`ruling <decision-alert-provenance-fields>`).

### The `alert` record

Top-level alert record.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `schemaVersion` | string | yes | Version of the alert schema used to serialize this packet |
| `pipelineVersion` | string | yes | Commit of the RAPID pipeline that produced this alert |
| `timeProcessedMjd` | double | yes | Time the alert was assembled (UTC scale) [MJD] |
| `injectionVersion` | string, nullable | yes | Version of the catalogue of synthetic sources added to the science image before processing (null=none added, the image is as delivered) |
| `diaSourceId` | long | yes | Identifier of the triggering diaSource |
| `diaSource` | diaSource | yes | Triggering source detection |
| `prvDiaSources` | array of diaSource | yes | Previous detections of the same object |
| `diaObject` | diaObject | yes | Summary object record |
| `prvDiaForcedSources` | array of diaForcedSource, nullable | yes | Forced photometry history at the object position |
| `ssMatches` | array of ssMatch, nullable | when the solar-system match runs | Known solar system objects near the source, smallest normSep first (null=not run) |
| `refStarMatches` | array of refMatch, nullable | yes | Nearest reference-image sources classified as stars (null=not run) |
| `refGalaxyMatches` | array of refMatch, nullable | yes | Nearest reference-image sources classified as galaxies (null=not run) |
| `nedMatches` | array of nedMatch, nullable | yes | Nearest NED objects (null=not run) |
| `lvsMatches` | array of lvsMatch, nullable | yes | Nearest NED Local Volume Sample galaxies (null=not run) |
| `gaiaMatches` | array of gaiaMatch, nullable | yes | Nearest Gaia DR3 sources, proper-motion corrected (null=not run) |
| `cutoutDifference` | bytes, nullable | yes | FITS cutout of difference image: HDU 1, RICE tile-compressed, lossy; pixel unit is its BUNIT |
| `cutoutScience` | bytes, nullable | yes | FITS cutout of science image: HDU 1, RICE tile-compressed, lossy; pixel unit is its BUNIT |
| `cutoutReference` | bytes, nullable | yes | FITS cutout of reference image: HDU 1, RICE tile-compressed, lossy; pixel unit is its BUNIT |

Declared but not in the schema: `observationReason`, `targetName`.

### The `reliabilityScore` record

One real/bogus score of a source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `scorer` | string | yes | Name of the real/bogus scorer |
| `version` | string | yes | Version of the scorer's model |
| `score` | float | yes | The scorer's score of the source (0=bogus, 1=real) |
| `threshold` | float, nullable | yes | Score at or above which a classification is real (null=the scorer has none) |

### The `diaSource` record

Individual source detection on a difference image.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaSourceId` | long | yes | Unique identifier for this source detection |
| `expId` | long | yes | RAPID pipeline exposure identifier |
| `detector` | int | yes | Detector (SCA) number |
| `midpointMjd` | double | yes | Mid-observation time of the exposure (UTC scale) [MJD] |
| `timeProcessedMjd` | double, nullable | yes | Time alert was processed (UTC scale) [MJD] |
| `exposureTime` | float, nullable | yes | Exposure time [s] |
| `ra` | double | yes | Right ascension; ICRS [deg] |
| `dec` | double | yes | Declination; ICRS [deg] |
| `x` | float | yes | x-pixel position on detector [pixels] |
| `y` | float | yes | y-pixel position on detector [pixels] |
| `xErr` | float, nullable | yes | 1-sigma uncertainty in x [pixels] |
| `yErr` | float, nullable | yes | 1-sigma uncertainty in y [pixels] |
| `raErr` | float, nullable | yes | 1-sigma angular uncertainty in right ascension [deg] |
| `decErr` | float, nullable | yes | 1-sigma angular uncertainty in dec [deg] |
| `band` | string | yes | Filter band name |
| `psfFlux` | float, nullable | yes | Flux from PSF-fit on difference image, signed sci-ref (negative when isNegative) [nJy] |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `snr` | float, nullable | yes | Signal-to-noise ratio (psfFlux / psfFluxErr), signed as psfFlux |
| `isNegative` | boolean | yes | Source is from negative subtraction (ref-sci) |
| `apFlux` | float, nullable | yes | Forced aperture flux on difference image, aperture-corrected [nJy] |
| `apFluxErr` | float, nullable | yes | Uncertainty in apFlux [nJy] |
| `apFlags` | long, nullable | yes | Bitmask of aperture flags (null=not measured, 0=none): 1=aperture off image edge, 2=masked pixel in aperture, 65536=non-finite flux |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the source position (null=no map) |
| `scienceFlux` | float, nullable | yes | Forced PSF flux on science image [nJy] |
| `scienceFluxErr` | float, nullable | yes | Uncertainty in scienceFlux [nJy] |
| `sciencePsfFitFlags` | long, nullable | yes | Bitmask of PSF-fit flags for scienceFlux (bits as psfFitFlags; 65536=non-finite fit) |
| `refFlux` | float, nullable | yes | Forced PSF flux on reference image [nJy] |
| `refFluxErr` | float, nullable | yes | Uncertainty in refFlux [nJy] |
| `refPsfFitFlags` | long, nullable | yes | Bitmask of PSF-fit flags for refFlux (bits as psfFitFlags; 65536=non-finite fit) |
| `scienceApFlux` | float, nullable | yes | Forced aperture flux on science image, aperture-corrected [nJy] |
| `scienceApFluxErr` | float, nullable | yes | Uncertainty in scienceApFlux [nJy] |
| `scienceApFlags` | long, nullable | yes | Bitmask of aperture flags for scienceApFlux (bits as apFlags) |
| `refApFlux` | float, nullable | yes | Forced aperture flux on reference image, aperture-corrected [nJy] |
| `refApFluxErr` | float, nullable | yes | Uncertainty in refApFlux [nJy] |
| `refApFlags` | long, nullable | yes | Bitmask of aperture flags for refApFlux (bits as apFlags) |
| `diffimglimmag` | float, nullable | no, always null | Estimated 5-sigma limiting magnitude of difference image (stub) [mag] |
| `psfQfit` | float, nullable | no, always null | PSF-fit quality parameter (stub) |
| `psfCfit` | float, nullable | yes | PSF-fit chi parameter |
| `psfRChi2` | float, nullable | yes | Reduced chi-square of PSF fit |
| `psfNdata` | int, nullable | yes | Number of pixels used in PSF fit |
| `sharpness` | float, nullable | yes | DAOFIND sharpness |
| `roundness1` | float, nullable | yes | DAOFIND symmetry roundness (0=round) |
| `roundness2` | float, nullable | yes | DAOFIND Gaussian-fit roundness (0=round) |
| `elongation` | float, nullable | yes | Ratio of the source's windowed A-axis to B-axis (1=round) |
| `peak` | float, nullable | no, always null | Peak pixel value in source stamp (stub) [DN] |
| `extendedness` | float, nullable | no, always null | Probability of being extended (stub) |
| `reliability` | float, nullable | yes | Real/bogus score (0=bogus, 1=real, null=unscored) |
| `reliabilityThreshold` | float, nullable | yes | Score at or above which a classification is real |
| `reliabilityVersion` | string, nullable | yes | Identifier of the real/bogus model that produced the score |
| `reliabilityScores` | array of reliabilityScore, nullable | on the trigger only | Every real/bogus score of the source, the one in reliability first (null=unscored, or a previous detection) |
| `ixx` | float, nullable | yes | Windowed second moment along the detector's x axis [pixel^2] |
| `iyy` | float, nullable | yes | Windowed second moment along the detector's y axis [pixel^2] |
| `ixy` | float, nullable | yes | Windowed cross moment in the detector's x and y [pixel^2] |
| `ixxErr` | float, nullable | no, always null | Uncertainty in ixx (stub) [pixel^2] |
| `iyyErr` | float, nullable | no, always null | Uncertainty in iyy (stub) [pixel^2] |
| `ixyErr` | float, nullable | no, always null | Uncertainty in ixy (stub) [pixel^2] |
| `psfFitFlags` | long, nullable | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags (null=no PSF fit, 0=none): 1 partial fit region, 2 position outside image, 4 non-positive flux on the image fitted, 8 possible non-convergence, 16 no covariance, 32 position near a bound, 64 no overlap with data, 128 fully masked, 256 too few pixels, 512 non-finite position, 1024 non-finite flux, 2048 non-finite local background, 4096 position outside the fit box, 16384 inside a bright reference source's footprint (RAPID's bit). psfFlux is unreliable with any of 4, 8, 16, 1024 |
| `isSSCandidate` | boolean, nullable | yes | Known solar system object predicted within its match ellipse (null=not run) |
| `firstRefMjd` | double, nullable | yes | Midpoint MJD of the earliest reference-image exposure covering this position (UTC scale) [MJD] |
| `lastRefMjd` | double, nullable | yes | Midpoint MJD of the latest reference-image exposure covering this position (UTC scale) [MJD] |
| `refMayContainObject` | boolean, nullable | no, always null | Object's light may be in the reference image based on detection dates (stub) |
| `field` | int | yes | Roman field identifier |
| `hp6` | int | yes | HEALPix index at nside=64 (order 6) |
| `hp9` | int | yes | HEALPix index at nside=512 (order 9) |
| `diffImageId` | long | yes | Processing ID for difference image |
| `observationId` | string, nullable | yes | Roman observation ID; unique per Roman exposure |
| `program` | int, nullable | yes | Roman program number (negative for simulations) |
| `plan` | int, nullable | yes | Roman execution plan number |
| `pass` | int, nullable | yes | Roman pass number |
| `segment` | int, nullable | yes | Roman segment number |
| `observation` | int, nullable | yes | Roman observation number within the segment |
| `visit` | int, nullable | yes | Roman visit number |
| `exposure` | int, nullable | yes | Roman exposure counter within the visit |
| `survey` | string, nullable | yes | Survey title of the program (null=program not associated) |
| `programCategory` | string, nullable | yes | Category of the program, e.g. CCS=core community survey, COM=commissioning (null=program not associated) |

Declared but not in the schema: `dataset`, `ssObjectId`, `timeWithdrawnMjd`, `trailFlux`, `trailFluxErr`, `trailLength`, `trailAngle`, `dipoleMeanFlux`, `dipoleFluxErr`, `dipoleLength`, `dipoleAngle`, `pixelFlagsSaturated`, `pixelFlagsBad`, `pixelFlagsEdge`, `pixelFlagsCr`, `apFluxFlag`, `scienceFluxFlag`, `refFluxFlag`.

### The `diaForcedSource` record

Forced photometry measurement at a diaObject position.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaForcedSourceId` | long | yes | Unique identifier for this forced source measurement |
| `expId` | long | yes | RAPID pipeline exposure identifier |
| `detector` | int | yes | Detector (SCA) number |
| `ra` | double | yes | Right ascension of forced measurement position; ICRS [deg] |
| `dec` | double | yes | Declination of forced measurement position; ICRS [deg] |
| `band` | string | yes | Filter band name |
| `psfFlux` | float, nullable | yes | Forced PSF flux on difference image [nJy] |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `scienceFlux` | float, nullable | yes | Forced PSF flux on science image [nJy] |
| `scienceFluxErr` | float, nullable | yes | Uncertainty in scienceFlux [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the measured position (null=no map) |
| `psfFitFlags` | long | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags, the difference and science fits combined (bits as diaSource.psfFitFlags; 65536=non-finite fit) |
| `midpointMjd` | double | yes | Mid-observation time of the measured exposure (UTC scale) [MJD] |
| `timeProcessedMjd` | double | yes | Time measurement was processed (UTC scale) [MJD] |

Declared but not in the schema: `dataset`, `timeWithdrawnMjd`.

### The `diaObject` record

Astronomical object derived from DIASources.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaObjectId` | long | yes | Unique identifier for this object |
| `ra0` | double | yes | Right ascension of the object's first associated detection; ICRS [deg] |
| `dec0` | double | yes | Declination of the object's first associated detection; ICRS [deg] |
| `ra` | double | yes | Mean right ascension of object centroid; ICRS [deg] |
| `dec` | double | yes | Mean declination of object centroid; ICRS [deg] |
| `raSigma` | float | yes | Standard deviation of associated right ascensions, times cos(dec) [deg] |
| `decSigma` | float | yes | Standard deviation of associated declinations [deg] |
| `nDiaSources` | int | yes | Number of associated DIASources, up to and including the trigger |
| `nCoverage` | int, nullable | yes | Number of L2 images whose footprint holds the object position, up to and including the trigger's |
| `firstDiaSourceMjd` | double | yes | MJD of earliest associated diaSource (UTC scale) [MJD] |
| `lastDiaSourceMjd` | double, nullable | yes | MJD of latest associated diaSource (UTC scale) [MJD] |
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

Declared but not in the schema: `validityStartMjd`.

### The `ssMatch` record

Known solar system object predicted near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `designation` | string | yes | MPC designation of the solar system object |
| `ra` | double | yes | Predicted right ascension of the object at midpointMjd; ICRS [deg] |
| `dec` | double | yes | Predicted declination of the object at midpointMjd; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the object, East of North [deg] |
| `predVMag` | float, nullable | yes | Predicted V-band magnitude from MPC H/G (null=no catalogued H) [mag] |
| `normSep` | float | yes | Separation in units of the orbit-uncertainty match ellipse (<=1 inside) |
| `sigmaAlong` | float, nullable | yes | 1-sigma orbit position uncertainty along the object's motion (null=no catalogued uncertainty) [arcsec] |

### The `refMatch` record

Reference-image catalog source near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `sourceId` | string | yes | SExtractor NUMBER of the reference source, unique within this field's mosaic catalog |
| `ra` | double | yes | Right ascension of the reference source; ICRS [deg] |
| `dec` | double | yes | Declination of the reference source; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the reference source, East of North [deg] |
| `classStar` | float | yes | SExtractor CLASS_STAR star/galaxy score (1=point-like, 0=extended) |
| `flags` | int | yes | SExtractor extraction FLAGS bitmask of the reference source |
| `magAuto` | float, nullable | yes | SExtractor MAG_AUTO, Kron-like aperture magnitude [mag] |
| `magErrAuto` | float, nullable | yes | Uncertainty in magAuto [mag] |
| `elongation` | float, nullable | yes | SExtractor ELONGATION (major/minor axis ratio) |
| `fwhm` | float, nullable | yes | FWHM assuming a Gaussian core (FWHM_IMAGE) [arcsec] |
| `halfLightRadius` | float, nullable | yes | Radius enclosing half of the source flux [arcsec] |
| `kronRadius` | float, nullable | yes | SExtractor KRON_RADIUS, Kron aperture scale factor |

### The `nedMatch` record

NED object near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `prefName` | string | yes | NED preferred object name |
| `ra` | double | yes | Right ascension of the NED object; ICRS [deg] |
| `dec` | double | yes | Declination of the NED object; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the NED object, East of North [deg] |
| `type` | string, nullable | yes | NED preferred object type, e.g. G, GPair, QSO (null=unclassified) |
| `z` | float, nullable | yes | NED-preferred redshift (see zFlag) |
| `zUnc` | float, nullable | yes | Uncertainty in z (null=unpublished) |
| `zFlag` | string, nullable | yes | NED redshift code; leading 'S' (spectroscopic), 'P' (photometric), or 'M' (modeled) |

### The `lvsMatch` record

NED-LVS local-volume galaxy near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `prefName` | string | yes | NED preferred object name (NED-LVS objname) |
| `ra` | double | yes | Right ascension of the NED object; ICRS [deg] |
| `dec` | double | yes | Declination of the NED object; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the NED object, East of North [deg] |
| `type` | string, nullable | yes | NED preferred object type (NED-LVS objtype), e.g. G, GPair, QSO (null=unclassified) |
| `z` | float, nullable | yes | NED-LVS fiducial redshift, heliocentric |
| `zUnc` | float, nullable | yes | Uncertainty in z (null=unpublished) |
| `zTech` | string, nullable | yes | How z was measured (SPEC=spectroscopic, PHOT=photometric, INFD=inferred, MOD=modeled, UNKN=unknown) |
| `zQual` | boolean, nullable | yes | NED-LVS flags the redshift as unreliable |
| `distMpc` | float, nullable | yes | The distance NED-LVS adopts for this galaxy [Mpc] |
| `distMpcUnc` | float, nullable | yes | Uncertainty in distMpc [Mpc] |
| `distMethod` | string, nullable | yes | Source of distMpc: 'Redshift' or 'zIndependent' |
| `diam` | float, nullable | yes | Angular major-axis diameter 2a (null=no fiducial diameter) [arcsec] |
| `diamBA` | float, nullable | yes | Minor-to-major axis ratio of the diameter ellipse |
| `diamPA` | float, nullable | yes | Position angle of the diameter ellipse, East of North [deg] |
| `diamQual` | boolean, nullable | yes | NED-LVS flags the diameter as highly uncertain |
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
| `ra` | double | yes | Right ascension of the source at the triggering source's epoch; ICRS [deg] |
| `dec` | double | yes | Declination of the source at the triggering source's epoch; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position, at its epoch [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the Gaia source, East of North [deg] |
| `pmRa` | float, nullable | yes | Proper motion in right ascension, pmra*cos(dec) [mas/yr] |
| `pmDec` | float, nullable | yes | Proper motion in declination [mas/yr] |
| `parallax` | float, nullable | yes | Parallax [mas] |
| `parallaxErr` | float, nullable | yes | Uncertainty in parallax [mas] |
| `ruwe` | float, nullable | yes | Renormalized unit weight error of the astrometric fit |
| `magG` | float, nullable | yes | Mean G magnitude, Vega [mag] |
| `magBP` | float, nullable | yes | Mean integrated BP magnitude, Vega [mag] |
| `magRP` | float, nullable | yes | Mean integrated RP magnitude, Vega [mag] |
| `bpRp` | float, nullable | yes | BP - RP colour [mag] |
| `fluxOverErrG` | float, nullable | yes | Mean G flux divided by its error |
| `photVariableFlag` | boolean, nullable | yes | Gaia phot_variable_flag is VARIABLE (false=any other value: not analyzed, or not variable) |
| `nonSingleStar` | int, nullable | yes | Gaia non_single_star binary flags (1=astrometric, 2=spectroscopic, 4=eclipsing) |
| `inQsoCandidates` | boolean, nullable | yes | Source is in Gaia's quasar-candidates table |
| `inGalaxyCandidates` | boolean, nullable | yes | Source is in Gaia's galaxy-candidates table |
| `probStar` | float, nullable | yes | DSC combined-model probability that the source is a star |
| `probGalaxy` | float, nullable | yes | DSC combined-model probability that the source is a galaxy |
| `probQuasar` | float, nullable | yes | DSC combined-model probability that the source is a quasar |
| `duplicatedSource` | boolean, nullable | yes | Gaia removed another source within ~2 arcsec during processing |
| `ipdFracMultiPeak` | int, nullable | yes | Percentage of Gaia image windows with more than one peak |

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

The `packet` stage fills six match lists. `gaiaMatches`, `nedMatches`,
`lvsMatches` and `ssMatches` each run under their own switch, `[packet]
gaia_match`, `ned_match`, `lvs_match` and `ss_match`, all on as shipped,
from the catalog copies the dataset names: Gaia from its mirror, NED and
NED-LVS from the team's copies, and the solar-system predictions from
the `ss` day at or before the trigger. A switched-on catalog must be
official for the dataset before a packet job is planned. Once the job
runs, a match that cannot run leaves its field null for the set, and the
set still issues ({ref}`ruling <decision-catalog-matches>`); the run's
account names each catalog this happened to. `refStarMatches` and
`refGalaxyMatches` come from the reference's mosaic catalog, which is
required: a catalog that cannot be read fails the job. The radii and
counts are in the alert packet section above, and the
[foundation](foundation) page states the stage. What follows is the
retired stage's record.

`ssMatch` ran only when `[alerts] kona_file` named a file; the default
was empty, and an empty setting skipped the KONA prediction import
entirely, so nothing imported `rapid_kona` in the default path. NED
cross-matching did not run, and `nedMatches` was null, where `dev`'s own
`ned_match` defaults on: the astroquery reader and matcher ported from
`dev`'s earlier copy were deleted uncalled (rapid PR 467), and `dev`'s
local HATS mirror of NED had not been ported. The reference-catalog
cross-match (`refMatch`) ran when `[alerts] refcat` was set and the
input set's `reference-catalog` entry was present.

## Settings

The `packet` stage's settings are the `[packet]` table of the pipeline
repository's `rapidpipe/settings/base.toml`. What follows is the retired
stage's record, its `rapidpipe/settings/alerts.toml`, a file that no
longer exists:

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
