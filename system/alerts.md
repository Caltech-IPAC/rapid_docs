# Alerts

**Status: current**

RAPID produces alerts for sources detected on difference images. Each
alert reports a single detection (called a Source in the pipeline) on a single difference image, together
with the information known about its associated Object (the true astrophysical transient) at the time the
alert is produced.
Each alert will be sent out as a packet over an Apache Kafka stream, serialized as bytes in the Avro format. How to register for the stream and read it is described on the top-level [Alerts](../alerts/index) page.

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
  the object position, with a window of 30 days in v00.10 (see [Forced Photometry](forced-photometry)).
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
| `pipelineVersion` | string | yes | Commit of the RAPID pipeline that produced this alert. (First 8 digits. Will eventually become the release version.) |
| `timeProcessedMjd` | double | yes | Time the alert was assembled (UTC scale) [MJD] |
| `diaSourceId` | long | yes | Identifier of the triggering diaSource. (Unique across the stream.) |
| `diaSource` | diaSource | yes | Triggering source detection |
| `prvDiaSources` | array of diaSource | yes | Previous detections of the same object. |
| `diaObject` | diaObject | yes | Summary object record |
| `prvDiaForcedSources` | array of diaForcedSource, nullable | yes | Forced photometry history at the object position. (Covers the 30 days before the triggering detection.) |
| `ssMatches` | array of ssMatch, nullable | yes | Nearest known solar system objects (null=not run). (At most 3, nearest first, within the cutout's inscribed circle; empty when none lies within the radius.) |
| `refStarMatches` | array of refMatch, nullable | yes | Nearest reference-image sources classified as stars (null=not run). (At most 3, nearest first, within 5 arcsec, from the reference image's SExtractor catalog with `classStar` of 0.5 or more; empty when none lies within the radius. A full array may mean a crowded neighborhood.) |
| `refGalaxyMatches` | array of refMatch, nullable | yes | Nearest reference-image sources classified as galaxies (null=not run). (As `refStarMatches`, for `classStar` below 0.5.) |
| `nedMatches` | array of nedMatch, nullable | yes | Nearest NED objects (null=not run). (At most 3, nearest first, within 10 arcsec; empty when none lies within the radius. Not restricted to galaxies: at this depth about 98% of NED matches are not galaxies, so cut on each match's `type`.) |
| `lvsMatches` | array of lvsMatch, nullable | yes | Nearest NED Local Volume Sample galaxies (null=not run). (At most 3, nearest first, within 30 arcsec; empty when none lies within the radius. Joins to `nedMatches` by `prefName`.) |
| `gaiaMatches` | array of gaiaMatch, nullable | yes | Nearest Gaia DR3 sources, proper-motion corrected (null=not run). (At most 3, nearest first, within 1 arcsec; empty when none lies within the radius. Gaia reaches G ~ 21, so most detections match nothing.) |
| `cutoutDifference` | bytes, nullable | yes | FITS cutout of difference image (RICE-compressed) |
| `cutoutScience` | bytes, nullable | yes | FITS cutout of science image (RICE-compressed) |
| `cutoutReference` | bytes, nullable | yes | FITS cutout of reference image (RICE-compressed) |

### The `diaSource` Record

Individual source detection on a difference image.

| Field | Type | Filled | Description |
|---|---|---|---|
| `diaSourceId` | long | yes | Unique identifier for this source detection. (The same detection has the same identifier in every alert that carries it.) |
| `expId` | long | yes | RAPID pipeline exposure identifier. (Not a Roman SOC identifier; see `observationId`.) |
| `detector` | int | yes | Detector (SCA) number |
| `midpointMjd` | double | yes | Mid-observation time of the exposure (UTC scale) [MJD]. (The L2 file's mid-time, else its start plus half the exposure time if mid-time not populated.) |
| `timeProcessedMjd` | double, nullable | yes | Time alert was processed (UTC scale) [MJD] |
| `exposureTime` | float, nullable | yes | Exposure time [s] |
| `ra` | double | yes | Right ascension; ICRS [deg] |
| `dec` | double | yes | Declination; ICRS [deg] |
| `x` | float | yes | x-pixel position on detector [pixels] |
| `y` | float | yes | y-pixel position on detector [pixels] |
| `xErr` | float, nullable | yes | 1-sigma uncertainty in x [pixels]. (From the SExtractor windowed position on the difference image.) |
| `yErr` | float, nullable | yes | 1-sigma uncertainty in y [pixels]. (From the SExtractor windowed position on the difference image.) |
| `raErr` | float, nullable | yes | 1-sigma angular uncertainty in right ascension [deg]. (Includes the cos(dec) factor.) |
| `decErr` | float, nullable | yes | 1-sigma angular uncertainty in dec [deg] |
| `band` | string | yes | Filter band name. (One of F062, F087, F106, F129, F146, F158, F184, F213.) |
| `psfFlux` | float, nullable | yes | Flux from PSF-fit on difference image [nJy]. (Negative for a negative source; see `isNegative`.) |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy]. (Always positive.) |
| `snr` | float, nullable | yes | Signal-to-noise ratio (psfFlux / psfFluxErr). (Negative for a negative source.) |
| `isNegative` | boolean | yes | Source is from negative subtraction (ref-sci). (The source is fainter than in the reference image; its `psfFlux`, `apFlux` and `snr` are negative.) |
| `apFlux` | float, nullable | yes | Aperture flux on difference image [nJy]. (SExtractor's flux in an aperture 3 pixels in diameter, with no aperture correction.) |
| `apFluxErr` | float, nullable | yes | Uncertainty in apFlux [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on [mag]. (The AB magnitude of 1 DN/s.) |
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
| `sharpness` | float, nullable | yes | DAOFIND sharpness. (Measured by DAOStarFinder at the peak of the smoothed difference image: the central pixel's excess over its neighbors; high for a cosmic ray, low for an extended source.) |
| `roundness1` | float, nullable | yes | DAOFIND symmetry roundness (0=round). (SROUND: the source's symmetry about its center.) |
| `roundness2` | float, nullable | yes | DAOFIND Gaussian-fit roundness (0=round). (GROUND: the difference of the Gaussian fit heights along x and y over their mean.) |
| `elongation` | float, nullable | yes | Ratio of the source's windowed A-axis to B-axis (1=round). (SExtractor's AWIN_IMAGE / BWIN_IMAGE.) |
| `peak` | float, nullable | STUB | Peak pixel value in source stamp [DN] |
| `extendedness` | float, nullable | STUB | Probability of being extended (stub) |
| `reliability` | float, nullable | yes | Real/bogus score (0=bogus, 1=real, null=unscored). (From the RuBR-AT classifier.) |
| `reliabilityThreshold` | float, nullable | yes | Score at or above which a classification is real |
| `reliabilityVersion` | string, nullable | yes | Identifier of the real/bogus model that produced the score |
| `ixx` | float, nullable | yes | Windowed second moment along the detector's x axis [pixel^2]. (SExtractor's X2WIN_IMAGE on the difference image.) |
| `iyy` | float, nullable | yes | Windowed second moment along the detector's y axis [pixel^2]. (SExtractor's Y2WIN_IMAGE on the difference image.) |
| `ixy` | float, nullable | yes | Windowed cross moment in the detector's x and y [pixel^2]. (SExtractor's XYWIN_IMAGE on the difference image.) |
| `ixxErr` | float, nullable | STUB | Uncertainty in ixx (stub) [pixel^2]. (SExtractor does not measure one.) |
| `iyyErr` | float, nullable | STUB | Uncertainty in iyy (stub) [pixel^2]. (SExtractor does not measure one.) |
| `ixyErr` | float, nullable | STUB | Uncertainty in ixy (stub) [pixel^2]. (SExtractor does not measure one.) |
| `psfFitFlags` | long, nullable | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags (null=no PSF fit). (Bit definitions follow the PhotUtils version the pipeline uses.) |
| `isSSCandidate` | boolean, nullable | yes | Known solar system object predicted within 0.5 arcsec (null=not run). (See `ssMatches`.) |
| `firstRefMjd` | double, nullable | yes | Midpoint MJD of the earliest reference-image exposure covering this position (UTC scale) [MJD]. (Among the exposures coadded into the reference image this detection was made against; null if none covers this position.) |
| `lastRefMjd` | double, nullable | yes | Midpoint MJD of the latest reference-image exposure covering this position (UTC scale) [MJD]. (As `firstRefMjd`.) |
| `refMayContainObject` | boolean, nullable | STUB | Object's light may be in the reference image based on detection dates (stub). (A date comparison, not a measurement: true if the object was first detected at or before `lastRefMjd`.) |
| `field` | int | yes | Roman field identifier |
| `hp6` | int | yes | HEALPix index at nside=64 (order 6) |
| `hp9` | int | yes | HEALPix index at nside=512 (order 9) |
| `diffImageId` | long | yes | Processing ID for difference image |
| `observationId` | string, nullable | yes | Roman observation ID; unique per Roman exposure. (The Roman observation hierarchy concatenated, program through exposure.) |
| `program` | int, nullable | yes | Roman program number (negative for simulations) |
| `plan` | int, nullable | yes | Roman execution plan number |
| `pass` | int, nullable | yes | Roman pass number |
| `segment` | int, nullable | yes | Roman segment number |
| `observation` | int, nullable | yes | Roman observation number within the segment |
| `visit` | int, nullable | yes | Roman visit number. (A visit groups several exposures, so it does not identify one image; use `expId` or `observationId`.) |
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
| `psfFlux` | float, nullable | yes | Forced PSF flux on difference image [nJy]. (Negative where the position is fainter than in the reference image.) |
| `psfFluxErr` | float, nullable | yes | Uncertainty in psfFlux [nJy] |
| `scienceFlux` | float, nullable | yes | Forced PSF flux on science image [nJy]. (The total flux at the position, not a difference.) |
| `scienceFluxErr` | float, nullable | yes | Uncertainty in scienceFlux [nJy] |
| `zeroPoint` | float, nullable | yes | AB zero point of the image the fluxes were measured on [mag]. (The AB magnitude of 1 DN/s.) |
| `pixelAreaFactor` | float, nullable | yes | Pixel area map value at the measured position (null=no map) |
| `psfFitFlags` | long | yes | Bitmask of PhotUtils PSFPhotometry fit-condition flags, the difference and science fits combined (65536=non-finite fit). (The two fits' bitmasks ORed together.) |
| `midpointMjd` | double | yes | Mid-observation time of the measured exposure (UTC scale) [MJD]. (As `diaSource.midpointMjd`.) |
| `timeProcessedMjd` | double | yes | Time measurement was processed (UTC scale) [MJD] |


### The `diaObject` Record

Astronomical object derived from DIASources.

| Field | Type | Filled | Description |
|---|---|---|---|
| `diaObjectId` | long | yes | Unique identifier for this object. (Derived from `ra0` and `dec0`.) |
| `ra0` | double | yes | Right ascension of the object's first associated detection; ICRS [deg] |
| `dec0` | double | yes | Declination of the object's first associated detection; ICRS [deg] |
| `ra` | double | yes | Mean right ascension of object centroid; ICRS [deg]. (Computed from every detection `nDiaSources` counts, the trigger included.) |
| `dec` | double | yes | Mean declination of object centroid; ICRS [deg]. (As `ra`.) |
| `raSigma` | float | yes | Standard deviation of associated right ascensions, times cos(dec) [deg]. (0 for an object with one detection.) |
| `decSigma` | float | yes | Standard deviation of associated declinations [deg]. (0 for an object with one detection.) |
| `nDiaSources` | int | yes | Number of associated DIASources, up to and including the trigger |
| `nCoverage` | int, nullable | yes | Number of L2 images whose footprint holds the object position, up to and including the trigger's |
| `firstDiaSourceMjd` | double | yes | MJD of earliest associated diaSource (UTC scale) [MJD]. (Over every detection `nDiaSources` counts, not only those in `prvDiaSources`.) |
| `lastDiaSourceMjd` | double, nullable | yes | MJD of latest associated diaSource (UTC scale) [MJD]. (As `firstDiaSourceMjd`.) |
| `photoZ` | float, nullable | STUB | Photometric redshift of the object or its host (stub) |
| `photoZErr` | float, nullable | STUB | Uncertainty of photoZ (stub) |
| `<band>PsfFluxMean` | float, nullable | yes | Mean PSF flux in `<band>` [nJy]. (`<band>` stands for each of the eight filters, so each statistic appears once per filter, e.g. `F146PsfFluxMean`. The statistics use each detection's `psfFlux` up to and including the trigger, and are null for a filter with no detection.) |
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
| `predVMag` | float, nullable | yes | Predicted V-band magnitude from MPC H/G (null=no catalogued H) [mag]. (Computed from the object's catalogued H and G, not measured on the image. H and G come from JPL's Small-Body Database, as the orbits do; the designations are the MPC's.) |

### The `refMatch` Record

Reference-image catalog source near the triggering source.

| Field | Type | Filled | Description |
|---|---|---|---|
| `sourceId` | string | yes | SExtractor NUMBER of the reference source, unique within this field's mosaic catalog |
| `ra` | double | yes | Right ascension of the reference source; ICRS [deg] |
| `dec` | double | yes | Declination of the reference source; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the reference source, East of North [deg] |
| `classStar` | float | yes | SExtractor CLASS_STAR star/galaxy score (1=point-like, 0=extended). (The arrays are split at 0.5; the score is included so consumers can choose their own split.) |
| `flags` | int | yes | SExtractor extraction FLAGS bitmask of the reference source. (E.g. 2=blended, 4=saturated.) |
| `magAuto` | float, nullable | yes | SExtractor MAG_AUTO, Kron-like aperture magnitude [mag]. (AB, on the reference image's zero point; null when the measurement failed.) |
| `magErrAuto` | float, nullable | yes | Uncertainty in magAuto [mag]. (Nulls with `magAuto`.) |
| `elongation` | float, nullable | yes | SExtractor ELONGATION (major/minor axis ratio) |
| `fwhm` | float, nullable | yes | FWHM assuming a Gaussian core (FWHM_IMAGE) [arcsec] |
| `halfLightRadius` | float, nullable | yes | Radius enclosing half of the source flux [arcsec]. (SExtractor's FLUX_RADIUS at fraction 0.5; with `magAuto`, useful for size-normalized host separations.) |
| `kronRadius` | float, nullable | yes | SExtractor KRON_RADIUS, Kron aperture scale factor. (Dimensionless: it multiplies the source's A_IMAGE.) |

### The `nedMatch` Record

NED object near the triggering source.

| Field | Type | Filled | Description |
|---|---|---|---|
| `prefName` | string | yes | NED preferred object name. (The key for any NED lookup; NED has no stable numeric object identifier.) |
| `ra` | double | yes | Right ascension of the NED object; ICRS [deg] |
| `dec` | double | yes | Declination of the NED object; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the NED object, East of North [deg] |
| `type` | string, nullable | yes | NED preferred object type, e.g. G, GPair, QSO (null=unclassified) |
| `z` | float, nullable | yes | NED-preferred redshift (see zFlag). (Heliocentric; not corrected to the CMB frame.) |
| `zUnc` | float, nullable | yes | Uncertainty in z (null=unpublished) |
| `zFlag` | string, nullable | yes | NED redshift code; leading 'S' (spectroscopic), 'P' (photometric), or 'M' (modeled). (Then a 2-character method and an optional '?' for uncertain, e.g. 'SLS'. Require a leading 'S' for a spectroscopic redshift.) |

### The `lvsMatch` Record

NED-LVS local-volume galaxy near the triggering source.

| Field | Type | Filled | Description |
|---|---|---|---|
| `prefName` | string | yes | NED preferred object name (NED-LVS objname). (The same name as `nedMatch.prefName`, so the two arrays join by it.) |
| `ra` | double | yes | Right ascension of the NED object; ICRS [deg] |
| `dec` | double | yes | Declination of the NED object; ICRS [deg] |
| `sep` | float | yes | Angular separation from the triggering source position [arcsec] |
| `pa` | float | yes | Position angle from the triggering source to the NED object, East of North [deg] |
| `type` | string, nullable | yes | NED preferred object type (NED-LVS objtype), e.g. G, GPair, QSO (null=unclassified) |
| `z` | float, nullable | yes | NED-LVS fiducial redshift, heliocentric |
| `zUnc` | float, nullable | yes | Uncertainty in z (null=unpublished) |
| `zTech` | string, nullable | yes | How z was measured (SPEC=spectroscopic, PHOT=photometric, INFD=inferred, MOD=modeled, UNKN=unknown) |
| `zQual` | boolean, nullable | yes | NED-LVS flags the redshift as unreliable. (NED-LVS's polarity, kept as published: true flags a problem.) |
| `distMpc` | float, nullable | yes | The distance NED-LVS adopts for this galaxy [Mpc] |
| `distMpcUnc` | float, nullable | yes | Uncertainty in distMpc [Mpc] |
| `distMethod` | string, nullable | yes | Source of distMpc: 'Redshift' or 'zIndependent'. ('Redshift' for about 99% of galaxies; 'zIndependent' is a redshift-independent measurement from NED-D, such as Cepheids, TRGB or SNe Ia.) |
| `diam` | float, nullable | yes | Angular major-axis diameter 2a (null=no fiducial diameter) [arcsec]. (About 19% of NED-LVS galaxies have none.) |
| `diamBA` | float, nullable | yes | Minor-to-major axis ratio of the diameter ellipse |
| `diamPA` | float, nullable | yes | Position angle of the diameter ellipse, East of North [deg] |
| `diamQual` | boolean, nullable | yes | NED-LVS flags the diameter as highly uncertain. (As `zQual`: true flags a problem.) |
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
| `ra` | double | yes | Right ascension of the source at the triggering source's epoch; ICRS [deg]. (Propagated by proper motion from Gaia's epoch to the trigger's `midpointMjd`.) |
| `dec` | double | yes | Declination of the source at the triggering source's epoch; ICRS [deg]. (As `ra`.) |
| `sep` | float | yes | Angular separation from the triggering source position, at its epoch [arcsec]. (In the Galactic bulge, chance coincidences within 1 arcsec are common, so cut on `sep`.) |
| `pa` | float | yes | Position angle from the triggering source to the Gaia source, East of North [deg] |
| `pmRa` | float, nullable | yes | Proper motion in right ascension, pmra*cos(dec) [mas/yr] |
| `pmDec` | float, nullable | yes | Proper motion in declination [mas/yr] |
| `parallax` | float, nullable | yes | Parallax [mas] |
| `parallaxErr` | float, nullable | yes | Uncertainty in parallax [mas] |
| `ruwe` | float, nullable | yes | Renormalized unit weight error of the astrometric fit. (Above about 1.4 suggests a poor single-star fit, such as a binary or blend.) |
| `magG` | float, nullable | yes | Mean G magnitude, Vega [mag] |
| `magBP` | float, nullable | yes | Mean integrated BP magnitude, Vega [mag] |
| `magRP` | float, nullable | yes | Mean integrated RP magnitude, Vega [mag] |
| `bpRp` | float, nullable | yes | BP - RP colour [mag] |
| `fluxOverErrG` | float, nullable | yes | Mean G flux divided by its error. (A low value for the source's magnitude suggests variability.) |
| `photVariableFlag` | boolean, nullable | yes | Gaia phot_variable_flag is VARIABLE (false=any other value: not analyzed, or not variable) |
| `nonSingleStar` | int, nullable | yes | Gaia non_single_star binary flags (1=astrometric, 2=spectroscopic, 4=eclipsing). (0 when none; bits combine.) |
| `inQsoCandidates` | boolean, nullable | yes | Source is in Gaia's quasar-candidates table |
| `inGalaxyCandidates` | boolean, nullable | yes | Source is in Gaia's galaxy-candidates table |
| `probStar` | float, nullable | yes | DSC combined-model probability that the source is a star |
| `probGalaxy` | float, nullable | yes | DSC combined-model probability that the source is a galaxy |
| `probQuasar` | float, nullable | yes | DSC combined-model probability that the source is a quasar |
| `duplicatedSource` | boolean, nullable | yes | Gaia removed another source within ~2 arcsec during processing. (A possible blend or duplicate.) |
| `ipdFracMultiPeak` | int, nullable | yes | Percentage of Gaia image windows with more than one peak. (A high value suggests a blend or resolved pair.) |
