# Datasets

**Status: DRAFT**

A dataset is the set of inputs whose objects are shared: flight is one
dataset, each simulation is one, each injected variant is one, and a
trial or a test takes a dataset name of its own (Ben, 2026-11-14 07:17
UTC). A dataset is registered once, as a row of the `datasets` table
(`rapidpipe dataset create`), before its first run, and `run create`
refuses a name the table does not hold ({ref}`ruling <decision-datasets-table>`).
Dataset is in every scientific key ([foundation](foundation)), so
a difference job matches the objects of every run of its dataset and
no other's. A night of flight processing is the live run of `flight`
admitting new files; a new run starts when the settings or the image
change, and per-program work is a selection within the dataset
(`--programs`, [loop](loop)). This page states the simulations
the rebuild has read and the flight data it holds, what each one's data are, the quirks met in
them, and what each quirk became: a key in the dataset's settings
overlay, a reader, or a line recorded and moved past. A quirk is fixed
on the overlay and not debugged to its root in every dataset. The
overlays live in the pipeline repository under
`rapidpipe/settings/datasets/`, one TOML file per data source with a
comment per key naming the measurement that earned it, and several
dataset names may use one (every flight trial uses flight's); the
[foundation](foundation) page states how a run resolves them.

A recipe is an overlay for a run that recurs. It lives under
`rapidpipe/settings/recipes/`, one TOML file per recipe, and holds every
key in which its runs differ from the shipped base, so no hand `--set`
list rides beside it. Its header names what a launch still supplies,
because each belongs to one run or names a place: the source root, the
reference bound, the survey, the selection and the imports. Two exist:
`smoke`, the four-file check of a pipeline image, and `flight`, the
settings production's first label and flight's scratch runs are made
with. The recipe `flight` is not the dataset overlay `flight.toml`
tabled below: the two share most of their keys, and the recipe's header
names the nine on which they resolve to different values.
`rapidpipe run diff` ([tool](tool)) compares a stored run with a recipe;
a recipe matches a run when it prints nothing.

| Dataset | Overlay | Survey | Read since |
|---|---|---|---|
| SOC simulation r00342, the High Latitude Wide Area Survey | `hlwas-r00342.toml` | HLWAS | 2026-10-22 |
| SOC simulation r00340, the Galactic Bulge Time Domain Survey | `gbtds-r00340.toml` | GBTDS | 2026-10-24 |
| OpenUniverse 2024, the time-domain set (TDS) | `openuniverse-tds.toml` | HLTDS | 2026-10-24 |
| RimTimSim, the 2026-06-22 delivery (one bulge field, SCA 2, F087 and F213) | `rimtimsim-260622.toml` | RimTimSims | 2026-10-24 |
| Flight, every program; first program 1049 ('RAPID CAR-198 Implementation'), F158 WFI02 | `flight.toml` | CAR198 | 2026-10-25 |
| SOC simulation r00340 with `dev`'s fake sources, as `dev`'s socsims lite FITS (Russ Laher's 10/20 and 10/21/2026 tests) | `gbtds-r00340-fakesrc.toml` | GBTDS | 2026-10-27 |
| RAPID's own simulations, made by the team's rapid-sims tool (first set: one high-latitude field, WFI01 and WFI07, F158) | `rapid-sims.toml` | rapid-sims | 2027-01-01 |

## HLWAS, r00342

STScI's SOC simulation of the wide-area survey: 54 pointings on a grid
one SCA wide, seven filters, six passes, L2 ASDF files with a
Gaia-fitted WCS and no time-variable sources, so every difference is a
null test. The ramp, the breadth run over seven filters, the fixes and
the second iteration's proofs ran on it.

**In the inputs bucket** (every input of the live runs, 2026-10-25): L2 `g0008-selfcontained/stpubdata/roman/nexus/soc_simulations/r00342/l2/` (82 files, 16.79 GB); the injected footprint's L2 `r00342-inj1/l2/` (426 files, 87.03 GB) and truth `r00342-inj1/catalog/` (2 files, 1.50 MB), held there already; Gaia `g0008-selfcontained/host/…/gaia-dr3-hlwas-r00342-box.parquet` (16.3 MB). The prefix's `_manifest.json` lists every object, its source and its sha256.

**The Gaia catalog.** Every dataset's `catalogs` row names the team's
Gaia DR3 mirror, one copy per release in the catalogs bucket under
`gaia/DR3/` ({ref}`the Gaia mirror <decision-gaia-mirror>`): LINCC's HATS
partitions of `gaiadr3.gaia_source`, each leaf cut to the matcher's
columns and keyed by `_healpix_29`, with its ingest record `gaia.json`
(release, reference epoch 2016.0, row total checked against the
collection's). The team's copy was built on 2026-10-30 on rapid-admin (2,016 leaves,
1,811,709,771 rows, the collection's own count, 226 GB, 55 minutes) and
the release sealed; run 159 was its first night (the HLWAS F146 sample,
86 packets, check CLEAN; the packet job read one row group of leaf
2/138, the intakes' offsets within 0.03 px on 33 to 34 stars). `python -m rapidpipe.science.catalogs.store ingest-gaia` builds it from
`https://data.lsdb.io/hats/gaia_dr3/gaia/`, resumable, a few leaves at a
time for a local copy (`--leaves`); `gaia-from-table` writes the same
layout from a table of rows on Gaia's schema (a synthetic catalog, or a
box extract for a walkthrough). The packet and
intake jobs read the chip's cone from it. Until 2026-10-29 the product
was one file per dataset, every column over the footprint's box with a
0.2-degree margin from the ESA Gaia archive (34,171 rows for this
footprint on 2026-10-22 and 2026-10-26); the archive's release 3.15
then returned partial boxes with no error, which is why the mirror
replaced it. The live runs of 2026-10-25 stay bound to the boxes they
read.

| Quirk | Disposition |
|---|---|
| The L2 data-quality flags mark defects the difference stage otherwise detects | the overlay: `dq_mask_bits = 34671617`, commissioning's rule without SATURATED |
| The files carry the SOC's simulation program, 342, which is not a Roman program | the overlay: `program_id = -4`, `surveys`' `SOCSIMS HLWAS` ([intake](intake), Settings) |
| The L2 WCS sits (+0.12, −0.99) px from the simulation's own input-catalog stars, on every file | the overlay: `crpix_shift = [0.12, -0.99]`; the intake's Gaia-offset metric reads +0.127 / −0.986 px without it and +0.007 / +0.003 with it |
| Each filter's passes differ in timing | the reference bound is the midpoint of the filter's third and fourth passes, set per run |
| The last two passes' exposures are 107.5 s against 294.1 s | recorded ([foundation](foundation), Not decided here) |
| Under SFFT's shipped block the stage's zero-filled DQ-masked science cores (0.03% of the frame, 31% of Σ reference²) dominate the kernel fit: core +0.251 | the overlay: `dev`'s OpenUniverse `[difference.sfft]` block, read only under `diff_flavor = "sfft"`: core −0.000 on one pair ({ref}`decisions <decision-hlwas-sfft-block>`); the published differencer stays ZOGY ({ref}`decisions <decision-hlwas-sfft-rearm>`, [difference](difference), Measured) |

## GBTDS, r00340

STScI's SOC simulation of the bulge survey, in the wide-area
simulation's key grammar, with a preview and a thumbnail PNG and a
`_wcs.asdf` sidecar beside every L2 file.

**In the inputs bucket** (every input of the live runs, 2026-10-25): L2 the two sample roots under `g0008-selfcontained/<scratch bucket>/rapidpipe/foundation/samples/`, `r00340-gb1/l2/` and `r00340-gb3/l2/` (9 files each, 3.65 GB); no truth; Gaia `g0008-selfcontained/host/…/gaia-dr3-gbtds-r00340-gb1-box.parquet` (102.4 MB) and, its host file gone, the copy run 112 read, `gaia-dr3-gbtds-r00340-gb3-box.parquet` under `g0008-selfcontained/<scratch bucket>/` (12.8 MB). The prefix's `_manifest.json` lists every object, its source and its sha256.

| | r00340 |
|---|---|
| Span | 2027-10-01 to 2027-10-08, 7.8 days |
| Pointings | 6, at position angle 90.46 throughout |
| Passes | 5: the colour filters once, then F146 with F087 and F213 interleaved |
| Exposure | 66.41 s, 5 resultants, every file |
| Files per filter | F146 80,082; F213 3,348; F087 3,330; F062 432; F129, F158 and F184 216 each; F106 198 |
| Epochs per pointing and SCA | F146 738 to 744, every 13.7 min; F087 and F213 31; F062 4; the others 2 |
| Processing | romancal 0.22.0, CRDS context `roman_0046.pmap`, the same ePSF reference as HLWAS |

| Quirk | Disposition |
|---|---|
| The L2 gWCS is tweakreg's spurious crowded-field match, 9 to 50 px off and different on every epoch | the intake re-derives the WCS (`rederive_wcs = true`): on one file the input catalog's stars sit at +0.030 / −0.032 px through it, 9,993 matched, against chance through the L2 gWCS |
| Under today's CRDS context the WCS step takes a distortion reference that puts the frame about 1,770 px off | the re-derivation uses the distortion reference the file names, read by name from the reference store |
| STScI's recipe reads the L1 header, but the L2 files carry the L1 values unchanged (12 of 12 sampled) | recorded; the L1 file is not read |
| The sidecar's `wcs_l1` is the L2 gWCS moved by the 4 px reference border | recorded |
| A pointing is the visit modulo 6, so a pointing selection does not bound the epochs | recorded; a sample is a source root of chosen files |
| The data-quality flags are HLWAS's | the overlay: HLWAS's mask, `34671617`, without SATURATED (0.51% of pixels, the bulge's bright cores) |
| The bulge is confusion-limited, so the reference PSF cannot be measured from its stars (none passes) | the overlay: `[difference] reference_psf = "science"`, the science PSF for both images |
| With the science PSF on the reference, 346 to 418 core-and-ring residuals per epoch above S/N 20 | recorded with its gallery; this dataset's next measurement |
| The difference job takes 820 to 1,036 s, 3.5 to 4.5 times HLWAS's, on 9,000 to 13,500 candidates per epoch | recorded |
| The 9100 px reference peaks at 4,514 MiB of its 6,144 MiB ask (27% margin) | recorded |
| SCA 2's intake Gaia offset `gaia_dy_px` sits at +0.23 to +0.38 px on every epoch (SCA 8 −0.08 to +0.05) | recorded; not proper motion: carried to the frame's epoch it reads +0.297 against +0.232 on one file; SCA 2's distortion or the Gaia sample unread |
| The input-catalog tiles over the bulge are stars only, 700 MB and 7.7 million rows each | recorded |
| The Gaia archive returns at most 50,000 rows a job, silently | recorded; the cone is fetched in sub-boxes with the count checked (256,209 rows) |

Two samples ran through the whole chain, nine F146 epochs each, the
reference from the first six and three epochs differenced, every check
clean: pointing 268.54 −28.54 SCA 8 (`r00340-gb1`), 515 packets, and
pointing 266.71 −28.93 SCA 2 (`r00340-gb3`), 1,278 packets, every kept
source above S/N 20; run 139 on the same sample read 1,196 at equal
kept sources, cause unread. Three differences fall below the gate's
`min_epochs`, so the gate sends a sample's sets unjudged. Under
`reference_psf = "science"` the core, ring and registration stars are the
reference mosaic catalog's (rapid PR 465). On `r00340-gb3`'s sample (run
139) the core is −0.036 to −0.048, the ring −0.038 to −0.039 and the
registration offset at most 0.019 px, over 29 stars per epoch. The gate,
replayed at `min_epochs`, holds every epoch on the core (bound ±0.025):
the science half of ZOGY is mismatched there.

## GBTDS socsims fake-source lite, r00340

The SOC GBTDS simulation as `dev` processed it for Russ Laher's 10/20 and
10/21/2026 socsims tests: r00340's L2 with `dev`'s 2026-08-07 fake
variable sources injected, the gWCS re-derived and fitted to fifth-order
TAN-SIP, converted to `<SOC stem>_cal_lite.fits.gz`. The inputs bucket's
`g0005-fits-20260821/` holds a 2026-09-09 copy, 9,911 W146 files in
passes 2, 4 and 5, every input of both tests among them. Overlay
`gbtds-r00340-fakesrc.toml`; the source root and the bound come by
`--set`.

**The truth.** `dev`'s injection drew one JSON catalog per tessellation
field (100 sources, 50 sinusoidal and 50 gaussian bursts, their light-curve
parameters; IMSS `rapid-pipeline-files/injection_catalogs_20260811/`,
written 2026-08-11 as the 08-11 to 08-18 injection generated them) and
kept no record per exposure. The inputs bucket holds the 391 catalogs
under `g0005-fits-20260821/catalog/injection_catalogs_20260811/` (a
2026-11-09 copy, its `_manifest.json` beside them) and, beside them, the
truth table `scripts/socsims_truth.py` evaluates from them for every file
of the copy, `catalog/gbtds-r00340-fakesrc.parquet`, in
`inject_dataset.py`'s shape (one row per source per epoch within `dev`'s
50 px band, `mag_ab` the magnitude evaluated at the file's `MJD-OBS`,
`dnps` through its `ZPTMAG`); `completeness.py` reads it from the run's
source root, as it reads an injected dataset's. The rendered flux is
romanisim's own conversion, not read back, so `dnps` is the convention,
not the rendered count.

| Quirk | Disposition |
|---|---|
| A FITS file: the image in DN in `SCI_ORIG`, no ERR or DQ, NaN present, a zero point per SCA in `ZPTMAG` (26.8266 WFI01, 26.8613 WFI08) | `[intake] reader = "socsims-lite"`, the RimTimSim reader taught the SOC stem: the SOC key and `expid`, the stem's observation identifiers, the file's own centre and WCS, inverse SIP carried; no DQ mask |
| The file names no ePSF reference, and each detector has its own | the overlay's `[psf.epsf] F146`, a list of the 18 references Jacob's science PSFs for these runs were built from (each file's `EPSFREF`) |
| The WCS | right as converted: Gaia DR3 at (−0.028, −0.017) px on 1,640 stars (pass 2, WFI01) and (+0.028, −0.024) on 996 (pass 5, WFI08); median (−0.004, −0.004) over 2,549 frames; no `rederive_wcs`, no `crpix_shift` |
| A confusion-limited bulge | gbtds-r00340's `reference_psf = "science"` |
| SFFT | `dev`'s socsims `[SFFT]` block on the overlay, as Russ ran it (no cross-convolution, bright-source mask 20000 DN/s within 30 px, no gain-match catalogs, no segmentation); the base's OpenUniverse block fails r00340's kernel solve |
| A reference is the field's first 25 pass-2 frames by `mjdobs`; `dev` breaks a tie on `mjdobs` (the SCAs of one exposure) by distance from the tile centre, the loop does not | recorded: on 18 fields, 10 identical to Russ's 10/20 references, 8 sharing 22 to 24 of 25 frames |
| Every difference of the first exposure differenced (2027-10-07 23:52, 18 SCAs) fills the 500-source cap and reads core fraction +0.039 to +0.107 | recorded; the gate holds the sets |

The bring-up record at [`ea54e65c`](https://github.com/Caltech-IPAC/rapid/blob/ea54e65c/docs/foundation-smdc-step.md), part 13 row socsims-1021, holds the numbers, and the
[run 158 post](../log/2026-10-27-socsims-1021.md) sets them beside Russ's.

## OpenUniverse TDS

The OpenUniverse 2024 time-domain simulation, romanisim's
`simple_model` images. STScI's copy is ASDF, 13,256 files over seven
filters in one patch of about 0.27 deg²; IRSA's public release holds the
whole sequence as FITS, 2.06 million files.

**In the inputs bucket** (every input of the live run, 2026-10-25): L2 `g0008-selfcontained/stpubdata/roman/nexus/open_universe/TDS/simple_model/H158/` (16 files, 4.33 GB); truth IRSA's index per image and the observing sequence under `g0008-selfcontained/nasa-irsa-simulations/openuniverse2024/roman/full/RomanTDS/` (17 files, 69.2 MB); the star catalog the packet stage matches, `g0008-selfcontained/host/…/openuniverse-tds-h158-sca10-stars.parquet` (103 kB). The prefix's `_manifest.json` lists every object, its source and its sha256.

- **The pointing is a row of the observing sequence**, whose date is
  the file's exposure start. A visit runs all seven filters over 2.7
  days; visits come every 5 days. A point in the patch has 106 images
  per filter at the median.
- **The truth is in every file**: galaxies, point sources and
  transients (one SCA held 164 transients, 113 core-collapse, 30 SN Ia,
  20 SN Iax, at redshift 0.7 to 2.8). IRSA's index per image gives each
  object's pixel position and realised flux, so completeness is a join
  of each difference image's candidates to its file's transient rows.
  It complements injection: real hosts, light curves and cadence,
  where injection keeps dense control. It comes after HLWAS injection.

| Quirk | Disposition |
|---|---|
| The tree is a plain mapping, not a data model; `data` is float64 counts per exposure, `dq` all zero | a reader of its own: `[intake] reader = "openuniverse"`, an adapter onto the SOC reader's conversion |
| The WCS takes one-based pixels: stars sit at (−1.16, −1.06) px through it | the overlay: `crpix_shift = [-1, -1]`; the truth then sits within 0.0016 px |
| The file's zero point is photons to counts, not AB | the overlay: the AB zero points for counts per second per filter |
| `err` equals `data` on 90% of pixels | recorded; nothing reads it |
| The gWCS cannot be inverted by today's gwcs | recorded; only the forward transform is used, matched by the SIP fit to 1.5e-9″ |
| No ePSF reference is named | the psf stage draws the science PSF with galsim.roman, the simulation's own model, for the file's filter and SCA (`[intake] reader` dispatches it); its centroid sits (−0.16, −0.13) px from the stamp's centre in H158 |
| The file names a pointing, not a visit, exposure and pass | the loop lists `<filter>/` in the legacy spelling for the pipeline's filter name; a pointing is the observing sequence's row, the `expid`; no passes |
| Transients live through the first visits: 348 of 761 lit transient rows in the sample have light in a reference frame | the reference stays the first visits under `before_mjd`; the count judges only transients that start after its last frame with no light in it, and reports the rest apart |
| No Gaia stars in the simulation, and the packet stage needs a catalog | the run's catalog is the truth's star rows on Gaia's schema; the intake's WCS metric reads them, (−0.08, −0.07) px |
| Every difference fills dev's cap of 500 sources (2,077 to 3,682 candidates, 261 to 500 kept above S/N 20) | recorded; it sets the faint end of the count, the next measurement |
| The gain match scales the reference by 2.2 (HLWAS 0.99) | the shipped socsim reference zero point, `zprefimg_h158` 25.6549 against the file's 26.5113: 10^(0.4 × 0.8564) = 2.2006, 124 stars 2.214, not `sca_gain`; the flux of the subtracted transients is right to 0.95. On the science's own zero points it reads 1.018, and with `sca_gain = 1.0` too 1.011, with every check held but false positives 493 against 492 inside the capped 500, so the overlay keeps the socsim values, a tolerance an {ref}`open question <decision-open-questions>` |
| `sca_gain` 2 is not this simulation's: the science sky's std is 1.535 times the gain-2 noise model and 0.980 times the gain-1 model | recorded; the overlay unchanged with the zero points above |

The chain runs end to end under the reader. The sample is H158 on one
SCA, whose live transients are the brightest of the seven filters, in
one field 27 in-season images share: a reference from the first six
visits and ten epochs across the season and the late visits, every job
published on its first attempt. Counted against the truth per image, the
evaluated transients are detected at 1.0 to AB 24, 0.8 at 24.5 and 0.5
at 25, then the source cap ends the count. The run predates
association by the source's field, so every alerted one is in its
image's own field and 16 of the 35 detections, outside it, were not
alerted; the field rule makes such a detection alertable. The chain
has been rerun under it only with SFFT's raw catalog published (24 of
the 410 detected, every one alerted; [difference](difference),
Measured), so ZOGY under the field rule is not measured here. It is a different test from HLWAS injection, which
detects 0.94 to 0.98 to AB 25 on sources placed at will. The
runbook as run at [`940e29b5`](https://github.com/Caltech-IPAC/rapid/blob/940e29b5/docs/foundation-smdc-step.md), part 12 step 3, holds the numbers.

## Flight data

Flight is one dataset, `flight`, for every program; a trial on flight
data takes a dataset name of its own (`flight-trial-<n>`) under the same
overlay. The first flight images held and read: program 1049, "RAPID CAR-198
Implementation" (observed 2026-10-24 10:40 to 11:10 UTC, F062 and F158,
288 L2 rows at MAST). The sample is four dithered F158 epochs of WFI02,
observation 2 visit 1, 10:56 to 11:02 UTC, 60 s each, over COSMOS
(150.27, +2.40). They are about 208 MB each, copied once into the inputs
bucket under `flight-1049/` with a manifest (the source prefix is the
run's `intake.source_root`). WFI02 was taken because every WFI01 row of
the program names a placeholder guide star.

Production chooses its flight images by the scope record, the table
`scope_entries` in the pipeline database. Each entry has a name, a mark
(`process` or `hold`) and conditions on program, filter, detector,
exposure type and exposure start. The fetch duty keeps a copy of every
file version that a `process` entry matches. The arrivals duty then marks
each delivered file by the first entry, in order, that matches it; a
`process` entry marks only the first version of a file, once its copy is
kept. An operator adds or ends an entry with `rapidpipe vpo scope`
([tool](tool)), giving a reason, and the duties follow it at their next
pass, so adding a field needs no code release
({ref}`ruling <decision-scope-record>`).

For trials outside production, flight L2 reaches a source root from MAST
by `scripts/stream_l2_files.py`, outside the pipeline and before any run.
It lists a program's guided WFI imaging L2 files through MAST's Roman
mission search, cut by filter, detector, pass, segment, visit or MJD
when asked, and writes each, `<fileSetName>_cal.asdf`, under the source
root by one conditional write, so nothing there is ever overwritten: a
file already present is skipped, and one that appears meanwhile counts
as present. The inputs bucket accepts only such create-once writes.
Flight's source root is the inputs bucket's `flight/`, every program
under the one prefix (2026-11-14); `flight-1049/` keeps the four files
above and their manifest, which the bucket will not let anyone update.

**In the inputs bucket** (every input of the live run, 2026-10-25): L2 `flight-1049/` (4 files, 833.6 MB), held there already; no truth; Gaia `g0008-selfcontained/host/…/gaia-dr3-flight-1049-box.parquet` (355 kB). The prefix's `_manifest.json` lists every object, its source and its sha256.

| Quirk | Disposition |
|---|---|
| romancal 1.0.2's `wfi_image-2.0.0`, with `chisq`, `dumo`, `amp33` and border reference pixels and no `var_rnoise` or `var_flat` | the `soc-l2` reader, unchanged: the same stem grammar, meta tree and pixel flags; the extra arrays become extra HDUs |
| The data-quality flags are roman_datamodels' pixel flags, as in the simulations | the overlay: `dq_mask_bits = 34671619`, commissioning's default with SATURATED, where the base masks nothing: SATURATED is on 0.001% to 0.002% of each frame, real saturated cores, not every star's core as in HLWAS, so it is masked ({ref}`decisions <decision-dq-mask-base>`); the other bits cover 0.231%; 1.36% carry any flag, the largest unmasked GW_AFFECTED_DATA (the guide window) 0.37% |
| WFI12 has a guide-window ghost the L2 DQ does not flag: a box of near-zero signal, about half its pixels JUMP_DET, at fixed columns 2647 to 2667 (2646 in part) in the guide window's rows moved up one row, wherever the window sits. In all 96 WFI12 cal files of programs 1043 (2026-09-20 to 10-03) and 1049 (2026-10-24), windows at x 968 to 3671 and y 196 to 3781, the box reads 0.02 of the background (at most 0.22) with 37% to 64% of its pixels JUMP_DET; the strips one pixel outside it are clean but column 2646 (half the files) and 2645 (2 files, mildly). No other SCA of program 1049's 288 files of 2026-10-24 shows one. The window is read out on every SCA, guiding or not: 1049's 76 files of SCAs without a guide star (`PGS<sca>00001`) show the same dark, JUMP_DET box at their reported, default window as its 212 guiding files at theirs, and 1043's 8 unguided WFI12 files carry the ghost at their window, so a WFI12 without a guide star is masked too | the overlay: `gw_ghost = [{sca = 12, columns = [2645, 2668], rows = [0, 2]}]`, the box padded one pixel each way, 432 pixels per WFI12 file set NaN ([intake](intake), Settings; {ref}`decisions <decision-gw-ghost>`) |
| The file names its ePSF, `roman_wfi_epsf_0239` (CRDS `roman_0077`), on all four files: stpsf 2.0.0's pre-flight simulation, pedigree SIMULATION, no jitter | the psf stage reduces it by name, as for the SOC files; the ePSF per file is met |
| `meta.photometry` is present | the zero point is the file's, ZPTMAG 25.801 |
| The file names no pixel area map: `meta.ref_file.area` is `INCOMPLETE` on every file checked to 2026-11-20, though CRDS serves an on-orbit one per detector (WFI16's `roman_wfi_area_0085`, pedigree INFLIGHT, useafter 2026-10-13, spanning 0.982 to 1.015) | the overlay: `[pixel_area_map] lookup = true`, so intake takes the map's name from the reference store's index by detector and exposure start and records it as the `l2files` row's `pixel_area_map`; `store` names the maps' copies ([intake](intake.md#the-pixel-area-maps-name), {ref}`decisions <decision-pixel-area-map>`) |
| The per-frame zero point moves with the calibration context: commissioning's files under an older CRDS context run up to 0.29 mag off the rest | the overlay: `[reference.awaicgen] use_nominal_zptmag = true` scales each reference input by its filter's on-orbit `[intake.nominal_zptmag]` value, commissioning 687c93b2's table (the median over the 18 SCAs of the files' own zero points, 7,283 of 8,453 commissioning files; F062 26.04, F087 25.73, F106 25.78, F129 25.77, F146 27.01, F158 25.80, F184 25.34, F213 25.29); `ZPTMAG` and `zptmag_rms` stay the file's ({ref}`decisions <decision-nominal-zptmag>`) |
| A reference PSF measured from ten stars is not reliable, worst in crowded fields | the overlay: `[difference] reference_psf = "precomputed"` with the 1043 per-filter set, `reference_psf_set = "1043_20260928"`, computed for any orientation ({ref}`ruling <decision-reference-psf-precomputed>`); until the set is imported and official, a loop pass that would plan a difference stops and names the missing row |
| Three of the five fatal reference grades (InfoBits 5, 7 and 16) need the PSF-fit catalog, so without it a poor reference cannot be marked bad | the overlay: `[reference.psfcat] enabled = true`, the catalog made with the 1043 set's row, and `sharphi = "1.8"`, set from the OpenUniverse distribution of sharpness values, where 1.0 cut a significant fraction of it; a reference graded status 0 is published but not made official ({ref}`ruling <decision-reference-psfcat-sharphi>`) |
| At Gaia DR3's epoch 2016.0 the intake's Gaia offset reads (−0.08 to +0.16, −0.56 to −0.35) px, proper motion and not WCS | the overlay: `[intake] gaia_proper_motion = true` carries each star to the frame's mid-exposure; the offset reads dx −0.091 to −0.045, dy −0.060 to −0.038 px; no WCS key |
| The program number is real, and one flight dataset holds every program | the overlay: `program_id = ""`, so each file's own `PROGRAM` (1049 here), which must be positive, is its `exposures` row's `program_id` ([intake](intake), Settings) |
| The dithers, 0.04 deg apart, put the four centres in three tessellation fields | the loop builds e4's field reference from e1 to e3, every row before the bound whose `overlapfields` list the field, as `dev` ({ref}`decisions <decision-reference-by-field>`) |
| The reference covers 78.4% of the differenced frame | recorded; usable fraction 0.781, which the gate holds once judged |
| **Hot pixels**: 3,116 pixels sit above 10 sigma of their local background at the same detector position in all four frames; 341 carry no flag | the mask without SATURATED removes 2,644; no single extra bit removes more than 72 of the other 472 (WARM), so not fixed; the ramp's JUMP_DET fires on 1,235 of them every exposure |
| On commissioning's first flight fields (program 1062, F062, WFI06, job 95) SFFT's kernel fit was dominated by one saturated star and by the zero-filled DQ-masked pixels: kernel sum 1.050 | the overlay: `[difference.sfft]` `sfft_zero_margin` 2, `sfft_bsmask_isoarea` 2000, `sfft_bsmask_isofactor` 2.0, commissioning's values (kernel sum 0.997 on that job); not measured on 1049, and tuned with SATURATED masked, as this overlay's mask masks it ({ref}`decisions <decision-sfft-kernel-masking>`) |
| **The pointing**: the Gaia stars are 1.19 to 1.20 times the ePSF's width on every frame, nearly isotropic, with a small common elongation over the ePSF (e 0.025 to 0.043, PA +14 to +47°) | recorded; **pointing oscillation unmet, not observable in four 60 s frames**: broadening and a common elongation do not name jitter over charge diffusion or the model's error; the guide window's time series or a run of short exposures would show it |

Run 126 takes the four epochs through the whole chain under the loop
alone (run 118, the first, had e4's reference submitted by hand under
the loop's earlier field rule; e4 is identical in both):

- the reference for e4's field from e1 to e3 (`before_mjd = 61337.4594`);
- e4 differenced in 223 s, core +0.001 and ring −0.005, registration (−0.018, −0.013) px, S/N > 20 228 positive and 150 negative;
- 328 packets on the topic, sent unjudged below the gate's `min_epochs`;
- every job published on its first attempt and every check clean.

The runbook as run at [`940e29b5`](https://github.com/Caltech-IPAC/rapid/blob/940e29b5/docs/foundation-smdc-step.md), part 13 steps flight-first,
ref-overlap and gaia-pm, holds the numbers.

**The difference stage's flight values** (2026-11-10): the overlay sets
five difference keys to the values the commissioning pipeline runs on
flight data (its commit a7778505), where the base keeps `dev`'s
simulation values. They are not measured on the rebuild.

| Setting | Flight (base) | Reason |
|---|---|---|
| `[difference.psfcat_diffimage] sharphi` | 1.8 (1.0) | DAOStarFinder's sharpness ceiling: 1.8 admits more extended detections into the difference sources, set from the OpenUniverse sharpness distribution, which 1.0 cut a significant fraction of (Azalee, 2026-11-11); IMSS runs 1.8 |
| `[difference.gainmatch] magrefthresmin`, `magrefthresmax`, `refmagkeep` | 10, 30, 30.0 (19.0, 24.0, 23.5) | gain matching's magnitude window and keep limit, widened until they cut nothing; the magnitudes are AB, the gain-match catalogs' zero point 0 plus the reference's added once |
| `[difference.sci_image] repair_extreme_artifact_pixels` | false (true) | the repair is meant off for in-flight data (Azalee, 2026-11-10); the commissioning ini's comment still says to enable it for real data, and this decision supersedes it |
| `[difference.sfft] crossconv_flag` | false (true) | SFFT without cross-convolution, its difference PSF the science PSF; the commissioning value, `dev`'s socsims setting, not a flight measurement ({ref}`ruling <decision-flight-crossconv-off>`) |

**The injected copy, `flight-1049-inj1`** (2026-11-09, for reuse): the
inputs bucket's `flight-1049-inj1/` holds the same four files under `l2/`.
e1 to e3 are byte copies, and e4 carries 200 constant sources, AB 21 to 27
(seed 20261109), drawn through the file's own ePSF (`roman_wfi_epsf_0239`)
with gain 1.6879 e⁻/DN by `dev`'s injection function.
`catalog/truth-flight-1049-inj1.parquet` beside it names every source.
The prefix is create-once. A run reads it with
`--set intake.source_root=".../flight-1049-inj1/l2/"`, the bound
61337.4594 and `flight.toml`, and `scripts/completeness.py --run`
scores it. `scripts/inject_dataset.py` wrote it (rapid PR 571) once it
could read the private root with a signed client and take the start MJD
from each file's own ASDF tree, since flight files have no `_wcs.asdf`
sidecar. Run 210 (`rapid-rebuild:112`) is CLEAN. Every source brighter
than AB 24 that the reference covers is detected (88 of 88), but only 7
of 12 at AB 24, 1 of 8 at 24.5 and none from 25: a 60 s F158 frame's
depth falls between AB 24 and 24.5. The 21 brighter sources it missed
all lie in the 22% of e4 that the reference does not cover. Of the
2,000 packets, 77 are injected sources. The difference's core and ring
(+0.0097, −0.0125) equal the uninjected run 178's (+0.0097, −0.0122).

**The injected HLTDS set, `flight-1062-inj1`** (planned 2026-11-25; run
348 of 2026-12-10, at the `flight` recipe's settings, ran a later
injected set of the program, `flight-1062-inj4/l2/`, under the bound
61314.0, which this page does not yet describe): program 1062, CAR-915's High Latitude Time Domain Survey
demonstration over the Euclid Deep Field South, all six of its filters
(R062, Z087, Y106, J129, H158, F184), two epochs of 307 s exposures (`IM_307_16`): 2026-09-29, 140 files per filter, the
reference's, and 2026-10-11, 88, the differenced. The bound 61318.0
(2026-10-05) falls between them, so each field's reference is built from
the first epoch alone and never holds the frame it is differenced against.
WFI05 and WFI15 have no second-epoch frame.

The sources come from a catalog per filter
({ref}`decision <decision-injection-catalog>`), drawn by
`roman_comm/analysis/prog1062_HLTDS_inj/v2/make_catalog_v2.py` on rapid
from the commissioning H158 reference catalogs of the 51 fields the
program's differences touch, over the 0.37 deg² both epochs cover (each
source at least 100 px inside a second-epoch frame, inside a first-epoch
frame and where the reference catalogs hold sources), 450 sources per SCA
area, about 10,600 per filter:

| Kind | Share | Magnitudes |
|---|---|---|
| hosted (on a galaxy, AB 19 to 24, half-light radius over 2 px; offset drawn from the host's own exponential profile) | 40% | `mag_sci` AB 23 to 28 |
| nuclear (on the host's centre) | 4.4% | `mag_sci` AB 23 to 28 |
| blank (no catalogued source within 3 `A_IMAGE` or 5 px; none within 40 px of one brighter than AB 18.5) | 22% | `mag_sci` AB 23 to 28 |
| star (a variable point source on blank sky, in both epochs) | 33% | base AB 20 to 25 in its fainter epoch, the change AB 23 to 28, brightening or fading at even odds |

No star is brighter than AB 20.0 in either epoch, in any filter. On these
frames a real star's core starts to saturate (its peak pixel leaves the
library's peak fraction, or the ingest's NaN appears beside it) at about
AB 19.5 in R062, 19.25 to 19.5 in Z087, 19.25 in Y106 and J129 and H158,
and 18.5 in F184; a rendered source never saturates, so a brighter one would
not look like the star it stands for. The 3 `A_IMAGE`
exclusion is the visible extent of each catalogued source; the drawn
catalog's earlier 2.5 Kron radii leave a few per cent of this field free
and pile blank sources where its catalog thins. Every epoch-2 frame holds
230 to 550 sources (mean about 390) in every filter, and every epoch-1 frame up to about
350 stars. The sources are drawn from the oversampled library
({ref}`decision <decision-injection-library-epsf>`).

The catalog's own columns (`source_type`, `change_mag`, `change_sign`,
`star_base_mag`, the host's `host_number`, `host_ref_jid`, `host_mag`,
`host_r50_px`, `host_offset_arcsec`, `host_offset_over_r50`) reach the
truth and `completeness.py`'s per-row table, so its completeness splits
by kind. Once per filter, each with its own catalog (`cat1062_v2_<filter>.parquet`,
independent draws, the `src_id` prefixed by the filter's number, 62 to 184),
from flight's source root:

    python scripts/inject_dataset.py --source-root s3://<inputs>/flight/ --filter H158 \
        --scas 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18 --pointings all --programs 1062 --bound-mjd 61318.0 \
        --dest s3://<inputs>/flight-1062-inj1/ --dataset flight-1062-inj1 \
        --truth DIR/truth-flight-1062-inj1-H158.parquet --catalog cat1062_v2_H158.parquet \
        --epsf-library s3://<library>/FILTER/epsf_os3_FILTER_scaSCAID.fits

`--programs 1062` keeps the selection to this program: `flight/` also
holds 1049's files and other programs' in the same filters, and each
selected file without a catalog source on it would otherwise be copied under
`l2/` unchanged, into a dataset that cannot then be cleaned of them. The
dry run lists 228 files per filter (140 and 88). The run reads
`flight-1062-inj1/l2/` under `flight.toml` with the same bound. The uninjected program, the same selection and bound, is its
control.

**Fold-back rows in `flight-1062-inj2`** (found 2026-12-01 in run 281):
`inject_dataset.py` placed each catalog row through the file's stored WCS
inverse (romanisim `toImage`) and kept every row that landed within 50 px
of the frame. That inverse is exact on the frame but folds positions 0.6
to 1.2 degrees off it back onto in-frame pixels, so each file also
carries catalog rows rendered at pixels unrelated to their RA/Dec: about
4 to 5% of the transients in every filter, and stars whose epoch-2
placement has no epoch-1 counterpart in the reference (the whole base
star left in the difference, WFI05 most). The truth's `x`, `y`, `mag_ab`
and `dnps` are what was rendered; its `ra` and `dec` are the catalog's,
wrong for those rows. The file's forward WCS at `x`, `y` gives where each
went: a row more than 0.1″ from its catalog position is a fold-back, and
its `source_type` no longer describes where it sits (a hosted or nuclear
one is off its host, a blank one may sit on a real source). Since rapid
PR 675 a position is placed only where the forward transform at its
pixel returns it to within 0.1″ (`ROUND_TRIP_ARCSEC`, about a pixel); on
four 1062 frames over a ±1 degree grid that keeps about 645 positions,
all within 0.086 degrees of the frame centre, and drops every folded
one. The datasets injected before it are not rewritten.

## RimTimSim, 2026-06-22

TRExS's Roman time-domain image simulator: one Galactic-bulge field
(`dev`'s 4682737, one tessellation field), SCA 2 only, F087 (132
exposures) and F213 (131) from 2027-02-14 to 2027-04-24, 54.72 s each,
dithers within 0.7″ and one roll angle. The rebuild reads `dev`'s
converted `lite` files, `rimtimsim_WFI_<filter>_SCA02_<exposure>_lite.fits.gz`
(the source prefix is the run's `intake.source_root`), the exposure
number GBTDS's. The only truth delivered is the 2025-05-13 delivery's
metadata: an input catalog of 4.97 million stars, injected-parameter
tables and time series per filter.

**In the inputs bucket** (every input of the live runs, 2026-10-25): L2 `g0007-rimtimsim/rimtimsim-260622-lite/` (the 30 files read, 1.77 GB) and the 2025-05-13 truth `g0007-rimtimsim/rimtimsim-250513/metadata/` (27 files, 9.89 GB), held there already; Gaia `g0008-selfcontained/host/…/gaia-dr3-rimtimsim-260622-box.parquet` (24.7 MB). The prefix's `_manifest.json` lists every object, its source and its sha256.

| Quirk | Disposition |
|---|---|
| A FITS file, not ASDF: the image in DN at gain 1, no ERR or DQ, NaN present, a zero point in `ZPTMAG` (25.8573 F213, 26.2982 F087) | a reader of its own: `[intake] reader = "rimtimsim"`, `dev`'s header builders onto the SOC layout; a DQ mask is refused, NaN stay NaN; a file not in DN, without `ZPTMAG`, or whose filter or SCA contradicts its name is refused |
| The file name is the exposure, with no visit or pass | the loop lists the flat prefix; a pointing is the exposure number, the `expid`; no passes |
| The file names no ePSF reference | the overlay's `[psf.epsf]`: CRDS's answer under `roman_0077` for WFI02 per filter, `roman_wfi_epsf_0280` (F213) and `0266` (F087) ({ref}`decisions <decision-rimtimsim-epsf>`) |
| The reference stars measure (100 used of 160 passing, σ 1.32 px) | `reference_psf` stays `"measured"` |
| `dev` transposes the science PSF for this simulation | measured on one epoch: core −0.0694 → −0.0688, ring −0.0339 → −0.0385; not taken |
| `dev`'s artefact repair threshold (10,000 DN/s) is below the stars' cores | the overlay: off, with `dev`'s rimtimsims gain, read noise and saturation |
| The WCS | right as converted: Gaia DR3 at +0.03 to +0.12 / −0.01 to +0.08 px; no `crpix_shift` |
| F213's differences over-subtract star cores (core −0.050 to −0.075, 10k to 13k negative candidates above S/N 20 per epoch) | recorded; the quality gate holds every such set once the run has `min_epochs` differences (a five-epoch sample sends its first four unjudged). `reference_psf = "science"` on epoch 4571 brings the core inside its bound but the ring further outside (core −0.0694 → −0.0044, ring −0.0339 → −0.0557, 30 stars, run 133), so it is not taken; the overlay's comment records it (rapid PR 462). A reference-against-science width mismatch (1.39 against 1.30 px), the next lever a code knob |
| Every epoch fills the 500-source cap, and a difference takes 28 to 72 min | recorded |
| The 2025-05-13 truth's times and star positions match the images, its injected signal does not; its dim-EB time series carry the blended-EB ids | recorded; no completeness until a truth for this delivery exists |

The sample is the first ten frames of each filter as the reference
(`before_mjd = 61455.3`, `dev`'s bound) and the next five epochs. Both
filters ran end to end, every job on its first attempt and every check
clean: F087 1,818 packets on the topic, F213 1,499 with one set held by
the gate. The runbook as run at [`940e29b5`](https://github.com/Caltech-IPAC/rapid/blob/940e29b5/docs/foundation-smdc-step.md), part 13 step
rimtimsim-reader, holds the numbers.

## RAPID's own simulations

Images the team simulates itself with its rapid-sims tool, on sky and
observing sequences of its choosing, for what flight has not observed and
no delivered simulation covers. The tool makes L2 files the way the SOC
made its simulations: romanisim 0.16.0 renders L1 ramps with CRDS
references and the CRDS ePSF, and romancal 1.2.0's exposure pipeline
calibrates them, with `tweakreg` and `source_catalog` skipped. Every
detector image has its own fixed seed, a source that varies is rendered
at its flux in each exposure, and a truth table sits beside every image.
A run's files are in the scratch bucket under the tool's own prefix, and
its L2 prefix is the run's `intake.source_root`.

The first set is a smoke: one field at RA 270, Dec +66, WFI01 and WFI07
in F158, three epochs five days apart from 2027-01-01, 66.41 s each, with
Gaia DR3's stars, random stars and galaxies to 26 mag, and 600 variable
sources between 18 and 24 mag. It was rendered under CRDS context
`roman_0105.pmap`.

| Quirk | Disposition |
|---|---|
| The files have the SOC's stem grammar and `meta` tree, `meta.photometry` included | no reader of its own: `soc-l2`, unchanged |
| Each file's own program is between 90000 and 99999, a range no flight program or SOC simulation uses, and its `meta.program.title` begins `SIMULATED by rapid-sims` | the overlay: `program_id = -5`, `surveys`' `RAPID sims`, one id for every run of the tool; a run is told from another by its dataset |
| The tool places Gaia DR3's stars where their proper motions carry them at the run's date | the overlay: `gaia_proper_motion = true`; the intake's Gaia-offset metric then reads −0.008 / +0.053 px on 119 stars |
| `tweakreg` is skipped when the files are made, so the WCS is the simulation's own | recorded; intake reads no calibration step, the Gaia offset is its check of the WCS, and there is no `crpix_shift` |
| The file names its ePSF, `roman_wfi_epsf_0364` for WFI01 in F158 | the reference store held it already; the PSF stage read it by name |
| No data-quality mask has been measured on these files | the base's `dq_mask_bits = 0` stands; this dataset's next measurement |

One file has been read, `r9000101001001001001_0001_wfi01_f158`: its
catalog import, PSF and intake jobs each published on the first attempt
(run 29, 2027-01-01), with a zero point of 25.749 and a limiting
magnitude of 25.30. Nothing after intake has been run on this dataset:
no reference, difference or packet.
