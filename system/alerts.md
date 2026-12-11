# Alerts

RAPID produces alerts for sources detected on difference images. Each
alert reports a single detection (called a Source in the pipeline) on a single difference image, together
with the information known about its associated Object (the true astrophysical transient) at the time the
alert is produced.
Each alert will be sent out as a packet over an Apache Kafka stream, serialized as bytes in the Avro format.

```{warning}
The RAPID alert schema is under development. The records, field names,
types and semantics documented below may change, including in
backward-incompatible ways.
```

## What Raises an Alert

An alert is produced for every detection that passes the [photometry filters](detection.md#detection), has no SExtractor flags, and does not have any [fatal InfoBits](../reference/quality.md).
A detection that matches more than one object is assigned to the object
which was detected first.

## What an Alert Carries

- **Triggering detection** (`diaSource`): the position, time,
  photometry, shape parameters, flags and real/bogus score of the
  detection, along with the Roman observation identifiers of its
  exposure.
- **Previous detections** (`prvDiaSources`): the other detections of
  the object before the triggering detection.
- **Object** (`diaObject`): the original and mean positions of the
  object, the number of detections, the number of science images that
  covered it, and flux statistics in each filter.
- **Forced photometry** (`prvDiaForcedSources`): PSF-fit photometry at
  the object position on every science image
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
  | `refStarMatches`, `refGalaxyMatches` | SExtractor catalog of the RAPID reference image, split by star/galaxy classification (currently based on Class Star) | 5 arcsec |
  | `nedMatches` | NASA/IPAC Extragalactic Database (NED) | 10 arcsec |
  | `lvsMatches` | NED Local Volume Sample (LVS), with distances, sizes, star-formation rates and stellar masses | 30 arcsec |
  | `ssMatches` | Known solar-system objects, from JPL Small-Body Database (SBDB) orbits predicted at the mid-exposure time | approximately 7 arcsec |


```{Note}
In the Galactic bulge, the chance-coincidence rate at 1 arcsec is approximately 0.3 per detection, and so a cut on the separation is recommended there.
  ```

## The Alert Packet

Each alert is a single Apache Avro record (current schema version: 00.10),
and consists of nine record types. The tables below list every field
with its type, whether it is currently populated, and its definition,
with units given in square brackets. "STUB" indicates a field
that is declared in the schema but is not yet populated, and is always null. A nullable
field marked "yes" is still null where its definition says so, e.g., for
a match that was not run.

Example for reading an alert:
```python
from rapid_alert_packet import deserialize_alert, read_cutout

# Deserialize one alert
# message: one Kafka message from your consumer
alert = deserialize_alert(message.value())

# Read source parameters
src = alert["diaSource"]
print(alert["diaSourceId"], src["midpointMjd"], src["band"], src["psfFlux"], src["reliability"])

# Get cutouts as a numpy array + FITS header with WCS
data, header = read_cutout(alert["cutoutDifference"])
```

Notes:
- `nDiaSources` is the number of detections of the object over the full detection history, while `nCoverage` is the number of times the Object position has fallen on a RAPID image. Both statistics are computed up to and including the triggering detection.
- The `x` and `y` of a detection are the SExtractor windowed
  position, and are zero-based.
- All fluxes are in units of nJy, and each is accompanied by the zero
point and pixel-area factor that were used.
- An alert contains the best information available at the time it is
produced, with promptness favored over completeness. The history in an alert consists of the detections known at that time that were acquired before the triggering detection. Observations do not necessarily arrive in time order, and alert production does not wait for them.

### The `alert` Record

Top-level alert schema.

| Field | Type | Filled | Description |
|---|---|---|---|
| `schemaVersion` | string | yes | Version of the alert schema used to serialize this packet |
| `pipelineVersion` | string | yes | Commit of the RAPID pipeline that produced this alert |
| `timeProcessedMjd` | double | yes | Time the alert was assembled (UTC scale) [MJD] |
| `diaSourceId` | long | yes | Identifier of the triggering diaSource |
| `diaSource` | diaSource | yes | Triggering source detection |
| `prvDiaSources` | array of diaSource | yes | Previous detections of the same object |
| `diaObject` | diaObject | yes | Summary object record |
| `prvDiaForcedSources` | array of diaForcedSource, nullable | yes | Forced photometry history at the object position |
| `ssMatches` | array of ssMatch, nullable | yes | Nearest known solar system objects (null=not run) |
| `refStarMatches` | array of refMatch, nullable | yes | Nearest reference-image sources classified as stars (null=not run) |
| `refGalaxyMatches` | array of refMatch, nullable | yes | Nearest reference-image sources classified as galaxies (null=not run) |
| `nedMatches` | array of nedMatch, nullable | yes | Nearest NED objects (null=not run) |
| `lvsMatches` | array of lvsMatch, nullable | yes | Nearest NED Local Volume Sample galaxies (null=not run) |
| `gaiaMatches` | array of gaiaMatch, nullable | yes | Nearest Gaia DR3 sources, proper-motion corrected (null=not run) |
| `cutoutDifference` | bytes, nullable | yes | FITS cutout of difference image (RICE-compressed) |
| `cutoutScience` | bytes, nullable | yes | FITS cutout of science image (RICE-compressed) |
| `cutoutReference` | bytes, nullable | yes | FITS cutout of reference image (RICE-compressed) |

### The `diaSource` Record

Individual source detection on a difference image.

| Field | Type | Filled | Description |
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
| `psfFlux` | float, nullable | yes | Flux from PSF-fit on difference image [nJy] |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `snr` | float, nullable | yes | Signal-to-noise ratio (psfFlux / psfFluxErr) |
| `isNegative` | boolean | yes | Source is from negative subtraction (ref-sci) |
| `apFlux` | float, nullable | yes | Aperture flux on difference image [nJy] |
| `apFluxErr` | float, nullable | yes | Uncertainty in apFlux [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on [mag] |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the source position (null=no map) |
| `scienceFlux` | float, nullable | STUB | Forced PSF flux on science image (stub) [nJy] |
| `scienceFluxErr` | float, nullable | STUB | Uncertainty in scienceFlux (stub) [nJy] |
| `refFlux` | float, nullable | STUB | Forced PSF flux on reference image (stub) [nJy] |
| `refFluxErr` | float, nullable | STUB | Uncertainty in refFlux (stub) [nJy] |
| `diffimglimmag` | float, nullable | STUB | Estimated 5-sigma limiting magnitude of difference image (stub) [mag] |
| `psfQfit` | float, nullable | STUB | PSF-fit quality parameter |
| `psfCfit` | float, nullable | yes | PSF-fit chi parameter |
| `psfRChi2` | float, nullable | yes | Reduced chi-square of PSF fit |
| `psfNdata` | int, nullable | yes | Number of pixels used in PSF fit |
| `sharpness` | float, nullable | yes | DAOFIND sharpness |
| `roundness1` | float, nullable | yes | DAOFIND symmetry roundness (0=round) |
| `roundness2` | float, nullable | yes | DAOFIND Gaussian-fit roundness (0=round) |
| `elongation` | float, nullable | yes | Ratio of the source's windowed A-axis to B-axis (1=round) |
| `peak` | float, nullable | STUB | Peak pixel value in source stamp [DN] |
| `extendedness` | float, nullable | STUB | Probability of being extended (stub) |
| `reliability` | float, nullable | yes | Real/bogus score (0=bogus, 1=real, null=unscored) |
| `reliabilityThreshold` | float, nullable | yes | Score at or above which a classification is real |
| `reliabilityVersion` | string, nullable | yes | Identifier of the real/bogus model that produced the score |
| `ixx` | float, nullable | yes | Windowed second moment along the detector's x axis [pixel^2] |
| `iyy` | float, nullable | yes | Windowed second moment along the detector's y axis [pixel^2] |
| `ixy` | float, nullable | yes | Windowed cross moment in the detector's x and y [pixel^2] |
| `ixxErr` | float, nullable | STUB | Uncertainty in ixx (stub) [pixel^2] |
| `iyyErr` | float, nullable | STUB | Uncertainty in iyy (stub) [pixel^2] |
| `ixyErr` | float, nullable | STUB | Uncertainty in ixy (stub) [pixel^2] |
| `psfFitFlags` | long, nullable | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags (null=no PSF fit) |
| `isSSCandidate` | boolean, nullable | yes | Known solar system object predicted within 0.5 arcsec (null=not run) |
| `firstRefMjd` | double, nullable | yes | Midpoint MJD of the earliest reference-image exposure covering this position (UTC scale) [MJD] |
| `lastRefMjd` | double, nullable | yes | Midpoint MJD of the latest reference-image exposure covering this position (UTC scale) [MJD] |
| `refMayContainObject` | boolean, nullable | STUB | Object's light may be in the reference image based on detection dates (stub) |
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


### The `diaForcedSource` Record

Forced photometry measurement at a diaObject position.

| Field | Type | Filled | Description |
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
| `psfFitFlags` | long | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags, the difference and science fits combined (65536=non-finite fit) |
| `midpointMjd` | double | yes | Mid-observation time of the measured exposure (UTC scale) [MJD] |
| `timeProcessedMjd` | double | yes | Time measurement was processed (UTC scale) [MJD] |


### The `diaObject` Record

Astronomical object derived from DIASources.

| Field | Type | Filled | Description |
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
| `photoZ` | float, nullable | STUB | Photometric redshift of the object or its host (stub) |
| `photoZErr` | float, nullable | STUB | Uncertainty of photoZ (stub) |
| `<band>PsfFluxMean` | float, nullable | yes | Mean PSF flux in `<band>` [nJy] |
| `<band>PsfFluxMeanErr` | float, nullable | yes | Uncertainty in `<band>PsfFluxMean` [nJy] |
| `<band>PsfFluxSigma` | float, nullable | yes | Std dev of PSF flux in `<band>` [nJy] |
| `<band>PsfFluxNdata` | int, nullable | yes | Number of `<band>` measurements |
| `<band>PsfFluxMin` | float, nullable | yes | Minimum PSF flux in `<band>` [nJy] |
| `<band>PsfFluxMax` | float, nullable | yes | Maximum PSF flux in `<band>` [nJy] |
| `<band>PsfFluxMaxSlope` | float, nullable | yes | Maximum slope of PSF flux between any two `<band>` epochs [nJy/day] |
| `<band>PsfFluxErrMean` | float, nullable | yes | Mean of PSF flux errors in `<band>` [nJy] |

### The `ssMatch` Record

Known solar system object predicted near the triggering source.

| Field | Type | Filled | Description |
|---|---|---|---|
| `designation` | string | yes | MPC designation of the solar system object |
| `ra` | double | yes | Predicted right ascension of the object at midpointMjd; ICRS [deg] |
| `dec` | double | yes | Predicted declination of the object at midpointMjd; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the object, East of North [deg] |
| `predVMag` | float, nullable | yes | Predicted V-band magnitude from MPC H/G (null=no catalogued H) [mag] |

### The `refMatch` Record

Reference-image catalog source near the triggering source.

| Field | Type | Filled | Description |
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

### The `nedMatch` Record

NED object near the triggering source.

| Field | Type | Filled | Description |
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

### The `lvsMatch` Record

NED-LVS local-volume galaxy near the triggering source.

| Field | Type | Filled | Description |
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

### The `gaiaMatch` Record

Gaia DR3 source near the triggering source, at its epoch.

| Field | Type | Filled | Description |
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
