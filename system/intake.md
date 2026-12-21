# The intake stage

**Status: current**

The `intake` stage turns one SOC L2 file, a calibrated Roman image in
ASDF, into the L2 product the rest of the chain reads: a gzipped FITS
file in `dev`'s layout, one `l2files` row and, for one SCA of each
exposure, one `exposures` row. It is
where a run's data enter the record, so a run that starts from intake
owns every byte from the raw file to the packet. The
[foundation](foundation) page states the records it works within, and
the [stage contract](stage-contract) page what a stage is.

The stage is `rapidpipe/stages/intake.py` on the pipeline repository's
`main` branch. Its conversion, `rapidpipe/science/intake.py`, is
ported from `dev`'s `pipeline/ingestL2Files.py` with `dev`'s logic
unchanged.

## Scope and inputs

A job's scope is one file of one dataset and its exposure's id:
`{"dataset": ..., "file": <stem>, "expid": <id>}`, where the stem is
the SOC file name without its `_cal.asdf` suffix and the id is the one
`exposure_ids` holds for the exposure's name in the dataset, resolved by
the loop before it submits, or by `rapidpipe exposure id` for a hand
run ([exposure id](exposure-id)). The file itself is read from the run's source
root, `[intake] source_root`, a URL prefix given in the run's settings
overlay at `run create` and never in the shipped settings. Flight's L2
reaches its source root from MAST by `scripts/stream_l2_files.py`, one
conditional write per file that never overwrites
([datasets](datasets.md#flight-data)). A public
source root is read anonymously when `[intake] unsigned` is true; a
signed read is not tried after an anonymous one fails.

The job names one input by key: the `psfs` set holding the science PSF
of the file's filter and SCA, used for the limiting magnitude and for
the check that it was made from the file's own ePSF reference. The
`_wcs.asdf` sidecar SOC delivers beside each file is not read, since
the calibrated file carries the same gWCS, fit results and metadata.

## What it runs

1. Fetch `<source_root><stem>_cal.asdf` through `prefix.get`.
2. Parse the stem's program, plan, pass, segment, observation, visit,
   exposure, SCA and filter, and check them against the file's own
   observation metadata and detector. A contradiction fails the job
   before any manifest.
3. Under `[pixel_area_map] lookup`, find the name of the file's pixel
   area map ([below](#the-pixel-area-maps-name)).
4. Convert with `dev`'s `build_fits_file`: a 16-HDU FITS whose primary
   header holds every scalar of the ASDF metadata as a `HIERARCH` card,
   the pixel area map's name as `PAMREF` when one was found, and the
   exposure's mid-time as `MJD-AVG`
   ({ref}`decisions <decision-exposure-midpoint>`);
   the science array in DN with a degree-5 SIP distortion fitted to the
   gWCS, every coefficient to fifth order present; the other arrays
   scaled by their exposure-time exponent, half-precision arrays
   widened; and the tables as binary tables. The uncompressed file is
   made in a temporary directory and only the gzipped one is kept.
5. Derive the effective gain and readout noise from the converted file's
   own `ERR` and `VAR_POISSON` and write them as `GAINEFF` [e-/DN] and
   `RDNOIEFF` [e-] in its PRIMARY and SCI headers, removing any `GAIN`
   and `RDNOISE` card ({ref}`ruling <decision-effective-gain>`). A file
   without those arrays has neither keyword.
6. Gzip at `[intake] gzip_level`.
6. Check that the science PSF was made from this file's own ePSF
   reference: the basename of the file's `meta.ref_file.epsf` card must
   be the PSF file's `EPSFREF`, which the [psf](psf) stage writes and
   `dev`'s copied F146 files also carry. A mismatch fails the job before
   any manifest, naming both; a PSF or a file that names no reference
   is accepted.
7. Measure the limiting magnitude with the science PSF, as `import`
   does.
8. Derive the image centre, corners, tessellation field, overlapping
   fields and HEALPix indexes, as `import` does.
9. Write the rows and the manifest.

The fitted SIP reproduces the gWCS to well under the fit's own 0.1
pixel bound: on a real file, to below 1e-5 arcsec at the corners and
the centre. The difference stage reformats the science image itself,
so intake does not.

## The pixel area map's name

The file's zero point assumes every pixel covers the detector's nominal
sky area. The true area varies across a detector, by 2.5% on WFI01 and
3.3% on WFI16 (measured 2026-11-19), and STScI's pixel area map, the
CRDS `area` reference, holds each pixel's area over the nominal one.
CRDS serves one map per detector, the same for every filter. The
packet stage is to multiply each flux by the map's value at
the source's position when it converts the flux to nJy, as STScI's
aperture photometry tutorial does; that conversion is not yet written,
and until it is the name is recorded and nothing reads it. Not in `dev`.

Intake does not fetch the map, 67 MB per detector. It records the
map's CRDS name, which CRDS never reuses for new content, so a new
delivery reaches new files under a new name and an older file keeps the
map it was calibrated with. The maps themselves are kept once each,
under their names, in the pipeline's reference store (`[crds_store]`:
the `area/` prefix under `crds/` in the catalogs bucket, or a run's own
`[pixel_area_map] store` in its place), which the daily `sync-crds` job
supplies, as it does the ePSF references.

Under `[pixel_area_map] lookup = true`, flight's overlay, intake takes the
name from the first of these that gives one:

1. The file's own `meta.ref_file.area`. Flight L2 files carry
   `INCOMPLETE` there (every file checked to 2026-11-20), so today this
   gives none.
2. The store's newest index (`index-<UTC time written>-<hash>.json`),
   which `sync-crds` writes: per detector, every `area` reference of
   the operational CRDS context with the date it applies from. Intake
   takes its detector's map in force at the exposure start. The index
   is as fresh as the job's last run.

CRDS is not asked ({ref}`ruling <decision-outside-data>`). When neither
gives a name, intake records none, with a warning, and the job
succeeds.

The name is the converted file's `PAMREF` keyword and the `l2files`
row's `pixel_area_map`, null when no name was found. The manifest records
which of the two gave it. Under `lookup = false`, the base's value,
intake asks nothing and records none: a simulation's pixels are not the
flight detectors', and a choice by date would hand it an on-orbit map.

If CRDS fills `meta.ref_file.area` in flight L2 files, step 1 gives the
name with no change here, and step 2 can be retired. The code
marks each place with `TODO(crds-area-keyword)`.

## Declared outputs

| Output | Key | Notes |
|---|---|---|
| the gzipped FITS | | under the attempt's prefix; the `l2files` row's `filename` is its URL |
| `l2files` | dataset, expid, sca, fid | the file's footprint, field, overlapping fields, HEALPix indexes, WCS columns, limiting magnitude, `mjdmid`, the exposure's mid-time ({ref}`decisions <decision-exposure-midpoint>`), `gain_eff` [e-/DN] and `read_noise_eff` [e-], the effective gain and readout noise or null ({ref}`ruling <decision-effective-gain>`), and `pixel_area_map`, its pixel area map's CRDS name or null ([above](#the-pixel-area-maps-name)) |
| `exposures` | dataset, expid | one per exposure: `exptime`, `program_id` (the setting below, or the file's own `PROGRAM` where the setting is `""`) and the converted header's Roman observation identifiers, `dev`'s columns (`execution_plan`, `pass`, `segment`, `observation`, `visit`, `exposure`, `visit_id`, `observation_id`), null for a reader whose files carry none |

The manifest records the file's provenance: its observation
identifiers, romancal's version and the summary of its Gaia WCS fit
(status, geometry, matches, rms and mean absolute error, rotation),
with the conversion's bytes and step times.

**The `expid`.** The key's `expid` is the scope's: an integer the
database handed out for the exposure's name, the stem with its detector
and file-kind suffix removed (`r0034201001001004001_0001`, which holds
the program, plan, pass, segment, observation, visit and exposure), the
same for the 18 SCAs of one exposure as `dev`'s one `Exposures` row per
exposure is, and carrying no meaning (Ben, 2026-11-14 07:14 UTC;
[exposure id](exposure-id)). Before any fetch the stage checks that
`exposure_ids` holds that id for the stem's name in the dataset, and
fails with exit 65 when it holds another or none (a hand-typed scope
naming another exposure's id, or a name the loop never resolved),
naming the name and both ids: the one way two exposures could still
meet under one id. The packing of the time before the serial, `pass *
10**6 + observation * 10**4 + visit * 10**2 + exposure`, left out the
program, plan and segment, so two exposures could share an id (MAST's
listings share 188 of program 1043's 250 packed ids and all 48 of 1062's
between plans); it and the refusal that guarded it are gone.

**The shared `exposures` key.** Because the 18 SCAs share an
`exposures` key, only one job may expect it with no open binding. The
loop has the first intake of an exposure expect it and every other
intake of that exposure leave it out of its expects. An intake writes
the `exposures` row only when its job expects the key, so an exposure
has one row. Before this, every intake wrote it, and the 18-SCA ramp
left 102 unbound duplicates.

The `SWVERS` keyword is `job <id>`: the job names its run, and the run
its code revision.

## Settings

The run's `[intake]` table, with `dev`'s hard-coded values as keys:

| Key | Value | `dev` |
|---|---|---|
| `source_root` | the run's overlay only | `RAPIDL2INPUTBUCKET`; flight's is filled from MAST by `scripts/stream_l2_files.py` |
| `unsigned` | false | |
| `reader` | `"soc-l2"` | the only format `dev` reads; `"openuniverse"` reads OpenUniverse 2024's `simple_model` ASDF through the same conversion; `"rimtimsim"` reads RimTimSim's `<stem>.fits.gz`, `dev`'s converted lite files, into the same layout with `dev`'s converter's headers, the image in DN with the file's WCS and zero point, no uncertainty or DQ HDU ([datasets](datasets)) |
| `sip_degree` | 5 | `SIPDISTORTIONDEGREE`'s default |
| `sip_max_pix_error` | 0.1 | the `to_fits_sip` argument |
| `gzip_level` | 1 | `L2GZIPLEVEL`'s default |
| `program_id` | -1 | the `SOCSIMS` program id (`RAPIDDATASOURCE`); a set value is a simulation's negative id in `surveys`: -1 GBTDS (the base's, which the GBTDS overlays keep), -2 OpenUniverse, -3 RimTimSim, -4 HLWAS. `""`, flight's overlay, reads each file's own `PROGRAM`, so one dataset holds several programs. The sign tells a simulation from flight: a set value of 0 or more, or a file's `PROGRAM` of 0 or less, fails the intake |
| `[intake.nominal_zptmag]` | `dev`'s nominal zeropoints, keyed by Roman filter name | intake's `ZPTMAG` when the file has no photometry metadata; the reference stage's input scaling when `[reference.awaicgen] use_nominal_zptmag` is true ([reference](reference)) |
| `limmag_nsigma`, `limmag_clip_sigma` | 5.0, 3.0 | as `[import]` has them |
| `dq_mask_bits` | 0 | nothing masked, `dev`'s behaviour; a dataset's overlay names the bits whose pixels become NaN, in decimal, and flight's names commissioning PR 238's default with SATURATED ({ref}`decisions <decision-dq-mask-base>`) |
| `gw_ghost` | `[]` | no box, `dev`'s behaviour; not in `dev`. One inline table per SCA, `sca`, `columns = [first, last]` (science pixels, 0-based, inclusive) and `rows = [start, stop]`, offsets added to the exposure's guide window rows (`meta.guide_star.window_ystart` and `window_ystop` less the 4 reference pixels): the box is NaN in `SCI`, `ERR` and `VAR_*` as the DQ mask sets its pixels. No DQ bit is set and the `DQ` array is unchanged. The header of each NaN'd HDU carries the keyword `NGWGHOST`, the box's pixel count, and the manifest's `dq.gw_ghost` records the same count. Only `soc-l2` files carry a guide window, so another reader with a box is refused, and a file of a boxed SCA without window rows passes unmasked, with a warning (on flight data every SCA reports a window, guiding or not). Flight's boxes WFI12's guide-window ghost ({ref}`decisions <decision-gw-ghost>`) |
| `crpix_shift` | `[0.0, 0.0]` | the file's WCS unchanged; a dataset's measured translation, in pixels, added to `CRPIX1` and `CRPIX2` |
| `rederive_wcs` | false | the file's gWCS; true re-derives it from the file's `wcsinfo` and the distortion reference it names, before the SIP fit |
| `gaia_proper_motion` | false | the Gaia offset's stars at the catalog's `ref_epoch`, where the SOC simulations place them; true carries each star by its `pmra` and `pmdec` to the frame's mid-exposure (`MJD-OBS` plus half `EXPTIME`) with the packet stage's propagation, as flight data needs; `dev` has no such metric |

The run's `[pixel_area_map]` table, which the packet stage is to read
too once it converts fluxes. Not in `dev`:

| Key | Value | Meaning |
|---|---|---|
| `lookup` | false | intake asks for no pixel area map and records none; true, flight's overlay, finds the map's name ([above](#the-pixel-area-maps-name)) |
| `store` | empty | a run's own URL prefix holding each map under its CRDS name, with an index, read in place of `[crds_store]`'s `area/`; a location, so a run's `--set` only |

Each dataset's values, and the measurement behind each, are on the
[datasets](datasets) page. When the job names its dataset's Gaia
`catalogs` input, as the loop does once one is official, it reads the
frame's cone from the Gaia mirror ({ref}`the Gaia mirror <decision-gaia-mirror>`) and its
metrics record `gaia_dx_px`, `gaia_dy_px` and `n_gaia_stars`: the median offset
of the isolated Gaia stars on the frame, measured minus predicted
through the published WCS, a check of the WCS on every file. Under
`gaia_proper_motion` the stars are first carried to the frame's epoch,
so on flight data the offset no longer reads proper motion as WCS
(program 1049: dy −0.56 to −0.35 px at 2016.0, −0.060 to −0.038 px
propagated).

## What it measured

On one 204 MB F146 file, in a Batch container: the anonymous fetch
took 0.8 s, the conversion 2.7 s to a 421 MB FITS, gzip at level 1 5.5
s to 195 MB, the limiting magnitude 3.5 s, the rows 1.0 s, upload and
publish 1.5 s; the stage peaked at 906 MiB. On a host whose working
directory is network storage, conversion and gzip took about 4 s each.

Over the F146 ramp on SCA 8, 312 intakes ran in 17.1 to 24.6 s each,
median 20.8 s, at 910 MiB, writing 60.9 GB; their median queue wait was
144 s, because the compute environment scales up from nothing and every
job reserves the difference stage's 24 GiB. The 426 intakes of the run
all published on their first attempt.

## Not decided here

- Gzip is single-threaded and is the stage's largest step on Batch; a
  parallel compressor, or no compression, since the difference stage
  unpacks the file, would roughly halve the stage.
- Intake now asks Batch for 2 GiB, about twice its peak, and packs
  six to an instance, where it takes about twice as long as alone.
  Several files per job would cut the queue wait that dominates it.
- The `l2files` row and the PSF lookup are built by both `import` and
  `intake`; one helper would hold them once.
