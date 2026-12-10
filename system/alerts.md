# Alerts

**Status: DRAFT**

RAPID produces alerts for source detections on difference images. Each
alert reports a single detection on a single difference image, together
with the information known about its associated object at the time the
alert is produced.

```{warning}
The RAPID alert schema is under development. The records, field names,
types and semantics documented below may change, including in
backward-incompatible ways.
```

## What Raises an Alert

An alert is produced for every kept detection on a published difference
image, provided that its SourceExtractor flags are clean and it is
associated with an object (see
[Source Detection and Photometry](detection.md#detection)). Detections of both signs
qualify, i.e., a source that has brightened relative to the reference
image and a source that has faded. A detection that matches more than
one object is assigned to the object with the lowest identifier.

A maximum of 2,000 alerts are produced per difference image. If there
are more candidates than this, the candidates with the highest absolute
signal-to-noise ratio are kept.

Note that no alerts are sent for a difference image that fails its
quality checks (see [Image Differencing](difference.md#quality-checks)).

## Best Information at the Time

An alert contains the best information available at the time it is
produced, with promptness favored over completeness. The history in an
alert consists of the detections known at that time that were acquired
before the triggering detection. Observations do not necessarily arrive
in time order, and alert production does not wait for them. A science
image that arrives late is included in the alerts issued after its
arrival, but not in those already sent.

## What an Alert Carries

An alert consists of the following:

- **Triggering detection** (`diaSource`): the position, time,
  photometry, shape parameters, flags and real/bogus score of the
  detection, along with the Roman observation identifiers of its
  exposure.
- **Previous detections** (`prvDiaSources`): the other detections of
  the object in the 365.25 days before the triggering detection.
- **Object** (`diaObject`): the founding and mean positions of the
  object, the number of detections, the number of science images that
  covered it, and flux statistics in each filter.
- **Forced photometry** (`prvDiaForcedSources`): PSF-fit photometry at
  the object position on every science image from the previous 30 days
  that covers it (see [Forced Photometry](forced-photometry)).
- **Image cutouts**: three cutouts of 129 x 129 pixels (approximately
  14 arcsec), centered on the detection, from the difference image, the
  background-subtracted science image, and the resampled, gain-matched
  reference image. Pixels beyond the edge of the SCA are set to 0. Each
  cutout is a RICE-compressed FITS image, with lossy compression in
  which the pixel values are quantized to a quarter of the background
  noise.
- **Catalog cross-matches**: up to three matches from each of the
  catalogs in the following table, nearest first.

  | Match | Catalog | Search radius |
  |---|---|---|
  | `gaiaMatches` | Gaia DR3, with positions propagated to the epoch of the detection using proper motion | 1 arcsec |
  | `refStarMatches`, `refGalaxyMatches` | SourceExtractor catalog of the reference image, split by star/galaxy classification | 5 arcsec |
  | `nedMatches` | NED | 10 arcsec |
  | `lvsMatches` | NED Local Volume Sample (LVS), with distances, sizes, star-formation rates and stellar masses | 30 arcsec |
  | `ssMatches` | Known solar-system objects, from JPL Small-Body Database (SBDB) orbits predicted at the mid-exposure time | approximately 7 arcsec |

  Each match array is null when the match could not be run, empty when
  no catalog object lies within the search radius, or contains the
  nearest matches. A full array of three means that the neighborhood may extend
  beyond what is reported.

  Note that Gaia reaches a G magnitude of approximately 21, and so most
  detections have no Gaia match. The match serves as a known-star
  veto and a variable-star tag. In the Galactic bulge, the
  chance-coincidence rate at 1 arcsec is approximately 0.3 per
  detection, and so a cut on the separation is recommended there.

All fluxes are in units of nJy, and each is accompanied by the zero
point and pixel-area factor that were used. The triggering detection
also includes `firstRefMjd` and `lastRefMjd`, which are the earliest and
latest exposures in its reference image that cover its position, so that
the user can assess whether light from the object itself may be included
in the reference image.

## The Alert Packet

Each alert is a single Apache Avro record with schema version 00.09,
and consists of nine record types. The tables below list every field
with its type, whether it is currently populated, and its definition,
with units given in square brackets. "No, always null" indicates a field
that is declared in the schema but is not yet populated. A nullable
field marked "yes" is still null where its definition says so, e.g., for
a match that was not run.

Please note the following about the tables:

- `psfFitFlags` is the flag bitmask from the PSF fit. It is 0 when the
  fit did not return a flux, in which case `psfFlux` and `psfFluxErr`
  contain the flux in the aperture of 3 pixels in diameter.
- `xErr`, `yErr`, `raErr` and `decErr` are null for detections stored
  before these quantities were recorded.
- `prvDiaSources` and `prvDiaForcedSources` are null, not empty, when
  there is nothing to report.
- `firstDiaSourceMjd` and `lastDiaSourceMjd` are computed over the
  triggering detection and `prvDiaSources`, i.e., the 365.25-day
  window, and are exposure start times. `nDiaSources` and the flux
  statistics cover the whole history of the object.
- A negative detection enters the `<band>PsfFlux` statistics of its
  object with a negative sign.
- `nDiaSources` is the number of detections of the object up to and
  including the triggering detection.
- The `x` and `y` of a detection are the SourceExtractor windowed
  position, zero-based.

### The `alert` Record

Top-level alert record.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `schemaVersion` | string, nullable | yes | Version of the alert schema used to serialize this packet |
| `pipelineVersion` | string, nullable | no, always null | Version of the RAPID pipeline that produced this alert |
| `diaSourceId` | long | yes | Identifier of the triggering diaSource, unique across the stream |
| `diaSource` | diaSource | yes | Triggering source detection |
| `prvDiaSources` | array of diaSource, nullable | yes | Previous detections of the same object |
| `diaObject` | diaObject, nullable | yes | Summary object record |
| `prvDiaForcedSources` | array of diaForcedSource, nullable | yes | Forced photometry history at the object position |
| `ssMatches` | array of ssMatch, nullable | when the solar-system match runs | Nearest known solar system objects (max 3) within about 7 arcsec of the triggering source; null if association was not run, empty if none found |
| `refStarMatches` | array of refMatch, nullable | yes | Nearest star-classified reference-catalog sources (max 3, nearest first) within 5 arcsec of the triggering source; null if matching was not run (catalog unavailable), empty if none within the radius; a full array (3) means the neighborhood may extend beyond what is reported (crowding) |
| `refGalaxyMatches` | array of refMatch, nullable | yes | Nearest galaxy-classified reference-catalog sources (max 3, nearest first) within 5 arcsec of the triggering source; null/empty semantics as refStarMatches |
| `nedMatches` | array of nedMatch, nullable | yes | Nearest NED objects (max 3, nearest first) within 10 arcsec of the triggering source; null if matching was not run (disabled, or NED unavailable/unreachable), empty if none within the radius; a full array (3) means the neighborhood may extend beyond what is reported. Restricted to host candidates; an unrestricted NED match is ~98% non-galaxy at this depth |
| `lvsMatches` | array of lvsMatch, nullable | yes | Nearest NED-LVS galaxies (max 3, nearest first) within 30 arcsec of the triggering source; NED's vetted local-volume sample (D < 1000 Mpc) with distances, angular diameters, photometry, SFR and stellar mass; null if matching was not run (disabled, or the table unavailable), empty if none within the radius; a full array (3) means the neighborhood may extend beyond what is reported. Joins to nedMatches by prefName |
| `gaiaMatches` | array of gaiaMatch, nullable | yes | Nearest Gaia DR3 sources (max 3, nearest first) within 1 arcsec of the triggering source, with catalog positions propagated by proper motion to its epoch; a known-star veto and variable/non-single-star tag (Gaia reaches G ~ 21, so most detections match nothing); null if matching was not run (disabled, or the copy unavailable), empty if none within the radius. In the bulge the chance-coincidence rate at 1 arcsec is ~0.3 per detection: cut on sep |
| `cutoutDifference` | bytes, nullable | yes | RICE-compressed FITS cutout of difference image: an empty primary HDU and the image as a tile-compressed extension (HDU 1), as fpack writes; lossy, pixels quantized to a quarter of the background noise |
| `cutoutScience` | bytes, nullable | yes | RICE-compressed FITS cutout of science image: an empty primary HDU and the image as a tile-compressed extension (HDU 1), as fpack writes; lossy, pixels quantized to a quarter of the background noise |
| `cutoutReference` | bytes, nullable | yes | RICE-compressed FITS cutout of reference image: an empty primary HDU and the image as a tile-compressed extension (HDU 1), as fpack writes; lossy, pixels quantized to a quarter of the background noise |
| `observation_reason` | string, nullable | no, always null | Reason for observation (e.g. survey, ToO) |
| `target_name` | string, nullable | no, always null | Target name if targeted observation |

### The `diaSource` Record

Individual source detection on a difference image.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `diaSourceId` | long | yes | Unique identifier for this source detection; the same detection has the same identifier in every alert that carries it |
| `expId` | long | yes | RAPID-assigned exposure identifier (not a Roman SOC identifier; see observation_id) |
| `detector` | int | yes | Detector (SCA) number |
| `diaObjectId` | long | yes | Associated diaObject identifier |
| `midpointMjd` | double | yes | Mid-observation time of the exposure, as its L2 file gives it (UTC scale) [MJD] |
| `timeProcessedMjd` | double, nullable | yes | Time alert was processed (UTC scale) [MJD] |
| `exposureTime` | float, nullable | yes | Exposure time [s] |
| `ra` | double | yes | Right ascension; ICRS [deg] |
| `dec` | double | yes | Declination; ICRS [deg] |
| `x` | float | yes | x-pixel position on detector [pixels] |
| `y` | float | yes | y-pixel position on detector [pixels] |
| `xErr` | float, nullable | yes | 1-sigma uncertainty in x, from the SourceExtractor windowed position [pixels] |
| `yErr` | float, nullable | yes | 1-sigma uncertainty in y, from the SourceExtractor windowed position [pixels] |
| `raErr` | float, nullable | yes | 1-sigma uncertainty in ra, as dRA cos(Dec) [deg] |
| `decErr` | float, nullable | yes | 1-sigma uncertainty in dec [deg] |
| `band` | string, nullable | yes | Filter band name (F062, F087, F106, F129, F146, F158, F184, F213) |
| `psfFlux` | float, nullable | yes | Flux from PSF-fit on difference image [nJy] |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `snr` | float, nullable | yes | Signal-to-noise ratio (psfFlux / psfFluxErr) |
| `isNegative` | boolean | yes | true if source is from negative (ref minus sci) subtraction |
| `apFlux` | float, nullable | yes | SourceExtractor flux in the aperture of 3 pixels in diameter, on the difference image [nJy] |
| `apFluxErr` | float, nullable | yes | Uncertainty in apFlux [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on: the magnitude of 1 DN/s [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the source position, a factor in the fluxes; null when the image has no map |
| `scienceFlux` | float, nullable | no, always null | Forced PSF flux on science image [nJy] |
| `scienceFluxErr` | float, nullable | no, always null | Uncertainty in scienceFlux [nJy] |
| `refFlux` | float, nullable | no, always null | Forced PSF flux on reference image [nJy] |
| `refFluxErr` | float, nullable | no, always null | Uncertainty in reference Flux [nJy] |
| `diffimglimmag` | float, nullable | no, always null | Expected 5-sigma limiting magnitude of difference image [mag] |
| `psfQfit` | float, nullable | no, always null | PSF-fit quality parameter |
| `psfCfit` | float, nullable | yes | PSF-fit chi parameter (the fit's `cfit` value) |
| `psfRChi2` | float, nullable | yes | Reduced chi-square of PSF fit |
| `psfNdata` | int, nullable | yes | Number of pixels used in PSF fit |
| `sharpness` | float, nullable | yes | DAOFIND sharpness: the central pixel's excess over its neighbors, over the smoothed peak; high for a cosmic ray, low for an extended source |
| `roundness1` | float, nullable | yes | DAOFIND roundness from the source's symmetry about its center (SROUND); 0 is round |
| `roundness2` | float, nullable | yes | DAOFIND roundness: the difference of the Gaussian fit heights along x and y over their mean (GROUND); 0 is round |
| `elongation` | float, nullable | yes | Ratio of the source's windowed long to short width (AWIN_IMAGE / BWIN_IMAGE); 1 is round |
| `peak` | float, nullable | no, always null | Peak pixel value in source stamp [DN] |
| `extendedness` | float, nullable | no, always null | Probability of being extended |
| `reliability` | float, nullable | yes | Real/bogus score from the RuBR-AT classifier, 0 (bogus) to 1 (real); null when the detection was not scored |
| `reliabilityThreshold` | float, nullable | yes | Score at or above which the classifier calls a detection real |
| `reliabilityVersion` | string, nullable | yes | Identifier of the real/bogus model that produced the score |
| `ixx` | float, nullable | yes | SourceExtractor windowed second moment along x on the SCA axes [pixel^2] |
| `iyy` | float, nullable | yes | SourceExtractor windowed second moment along y on the SCA axes [pixel^2] |
| `ixy` | float, nullable | yes | SourceExtractor windowed cross moment on the SCA axes [pixel^2] |
| `ixxErr` | float, nullable | no, always null | Uncertainty in ixx [pixel^2] |
| `iyyErr` | float, nullable | no, always null | Uncertainty in iyy [pixel^2] |
| `ixyErr` | float, nullable | no, always null | Uncertainty in ixy [pixel^2] |
| `psfFitFlags` | long | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags; bit definitions follow the PhotUtils version used by the pipeline |
| `pixelFlags_saturated` | boolean, nullable | no, always null | Source has saturated pixels |
| `pixelFlags_bad` | boolean, nullable | no, always null | Source has bad pixels |
| `pixelFlags_edge` | boolean, nullable | no, always null | Source is near detector edge |
| `pixelFlags_cr` | boolean, nullable | no, always null | Source has cosmic ray pixels |
| `centroid_flag` | boolean, nullable | yes | Centroid measurement failed (position outside image, at a fit bound, or non-finite) |
| `apFlux_flag` | boolean, nullable | no, always null | Aperture flux measurement failed |
| `psfFlux_flag` | boolean, nullable | yes | PSF flux measurement failed (non-positive or non-finite flux, non-convergence, or missing covariance) |
| `scienceFlux_flag` | boolean, nullable | no, always null | Science flux measurement failed |
| `refFlux_flag` | boolean, nullable | no, always null | Reference flux measurement failed |
| `isSSCandidate` | boolean, nullable | yes | Suspected solar system object: a known SS object is predicted close to this source (see ssMatches); null if association was not run for this detection |
| `firstRefMjd` | double, nullable | yes | Start MJD of the earliest exposure, among those coadded into the reference image this detection was made against, whose footprint holds this position; null if none does (UTC scale) [MJD] |
| `lastRefMjd` | double, nullable | yes | Start MJD of the latest exposure, among those coadded into the reference image this detection was made against, whose footprint holds this position; null if none does (UTC scale) [MJD] |
| `refMayContainObject` | boolean, nullable | no, always null | true if the object was first detected at or before lastRefMjd, so its light may be in the template; a date comparison, not a measurement |
| `field` | int | yes | Roman field identifier |
| `hp6` | int | yes | HEALPix index at nside=64 (order 6) |
| `hp9` | int | yes | HEALPix index at nside=512 (order 9) |
| `pid` | long | yes | Identifier of the difference image the source was found on |
| `observation_id` | string, nullable | yes | Roman observation ID: concatenated observation hierarchy including the exposure counter; uniquely identifies the Roman exposure |
| `program` | int, nullable | yes | Roman program number (negative for simulations) |
| `plan` | int, nullable | yes | Roman execution plan number |
| `pass` | int, nullable | yes | Roman pass number |
| `segment` | int, nullable | yes | Roman segment number |
| `observation` | int, nullable | yes | Roman observation number within the segment |
| `visit` | int, nullable | yes | Roman visit number; a visit groups multiple exposures, so this is NOT a per-image identifier; use expId or observation_id for that |
| `exposure` | int, nullable | yes | Roman exposure counter within the visit |
| `survey` | string, nullable | yes | Survey title of the program (null when the program has no survey title recorded) |


### The `diaForcedSource` Record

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
| `scienceFlux` | float, nullable | yes | Forced PSF flux on science image [nJy] |
| `scienceFluxErr` | float, nullable | yes | Uncertainty in scienceFlux [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on: the magnitude of 1 DN/s [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the measured position, a factor in the fluxes; null when the image has no map |
| `midpointMjd` | double | yes | Effective mid-observation time: the exposure start plus half the exposure time (UTC scale) [MJD] |
| `timeProcessedMjd` | double | yes | Time measurement was processed (UTC scale) [MJD] |


### The `diaObject` Record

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
| `nDiaSources` | int | yes | Number of associated diaSources up to and including the trigger |
| `nDiaCoverage` | int, nullable | yes | Number of L2 images whose footprint held the object position, over the whole history |
| `firstDiaSourceMjd` | double, nullable | yes | MJD of earliest associated diaSource (UTC scale) [MJD] |
| `lastDiaSourceMjd` | double, nullable | yes | MJD of latest associated diaSource (UTC scale) [MJD] |
| `validityStartMjd` | double | yes | Start of validity interval for this object summary (UTC scale) [MJD] |
| `photoZ` | float, nullable | no, always null | Photometric redshift of the object or its host |
| `photoZErr` | float, nullable | no, always null | Uncertainty of photoZ |
| `<band>PsfFluxMean` | float, nullable | yes | Mean PSF flux in the band [nJy] |
| `<band>PsfFluxMeanErr` | float, nullable | yes | Uncertainty in <band>PsfFluxMean [nJy] |
| `<band>PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in the band [nJy] |
| `<band>PsfFluxNdata` | int, nullable | yes | Number of measurements in the band |
| `<band>PsfFluxMin` | float, nullable | yes | Minimum PSF flux in the band [nJy] |
| `<band>PsfFluxMax` | float, nullable | yes | Maximum PSF flux in the band [nJy] |
| `<band>PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two epochs of the band [nJy/day] |
| `<band>PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in the band [nJy] |

### The `ssMatch` Record

Known solar system object predicted near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `designation` | string | yes | MPC designation of the solar system object |
| `ra` | double | yes | Predicted right ascension of the object at midpointMjd; ICRS [deg] |
| `dec` | double | yes | Predicted declination of the object at midpointMjd; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the object, East of North [deg] |
| `predVMag` | float, nullable | yes | Predicted V-band magnitude from the H/G photometric parameters in the JPL Small-Body Database; null when the object has no catalogued H [mag] |

### The `refMatch` Record

Reference-image catalog source near the triggering source.

| Field | Type | Filled | Meaning |
|---|---|---|---|
| `sourceId` | string | yes | SourceExtractor NUMBER of the reference source, unique within this field's mosaic catalog |
| `ra` | double | yes | Right ascension of the reference source; ICRS [deg] |
| `dec` | double | yes | Declination of the reference source; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the reference source, East of North [deg] |
| `classStar` | float | yes | SourceExtractor CLASS_STAR star/galaxy score (1 = point-like); recorded so consumers can re-cut the star/galaxy split |
| `flags` | int | yes | SourceExtractor extraction FLAGS bitmask of the reference source (2 = blended, 4 = saturated, ...) |
| `magAuto` | float, nullable | yes | Kron-like automatic-aperture magnitude MAG_AUTO (AB, on the reference image's MAGZP); null when the measurement failed [mag] |
| `magErrAuto` | float, nullable | yes | Uncertainty in magAuto; null with magAuto [mag] |
| `elong` | float, nullable | yes | SourceExtractor ELONGATION (major/minor axis ratio) |
| `fwhm` | float, nullable | yes | FWHM assuming a Gaussian core (FWHM_IMAGE) [arcsec] |
| `halfLightRadius` | float, nullable | yes | Radius enclosing half of the source flux (FLUX_RADIUS at fraction 0.5); with magAuto, supports size-normalized host separations [arcsec] |
| `kronRadius` | float, nullable | yes | Kron aperture scale factor (KRON_RADIUS, dimensionless; multiplies the profile's A_IMAGE per SourceExtractor convention) |

### The `nedMatch` Record

NED object near the triggering source.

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

### The `lvsMatch` Record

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

### The `gaiaMatch` Record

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
