# The difference stage

**Status: current**

`difference` subtracts one epoch's L2 image from the reference its job
names, with ZOGY (unless `[difference.zogy] run_zogy` is false) and with
SFFT, catalogs both, and declares SFFT's positive difference image and
source set for the publisher: SFFT's is the only difference image
registered ({ref}`ruling <decision-sfft-only-registered>`). ZOGY's PSF-fit catalogs stay under the prefix as
diagnostics, and
the naive subtraction runs as `dev` runs it but makes no PSF-fit catalog
({ref}`decision <decision-naive-no-psfcat>`). The stage ports the science of `dev`'s
`pipeline/awsBatchSubmitJobs_runSingleSciencePipeline.py`, refreshed to
`dev` at d6aac515, under the foundation's `run(job)` contract:
`rapidpipe/stages/difference.py` and `rapidpipe/science/difference/` on
the pipeline repository's `main` branch. The [foundation](foundation)
page states the records it works within, and the
[stage contract](stage-contract) page what a stage is.

## Scope and inputs

The scope is `{"expid", "sca", "fid"}`, the epoch's key without the
dataset, which is the run's. The job names three `input` rows, or four
when it may read a reference PSF set, read in one short transaction and
fetched through `prefix.get`:

| Product | Which |
|---|---|
| `l2files` | the epoch's own row |
| `refimages` | one reference of the scope's filter, imported or made by the [reference](reference) stage; its coverage and uncertainty maps sit beside the mosaic, and its mosaic catalog (`refimcatalogs`, `cattype` 1) gives the reference FWHM |
| `psfs`, kind `science` | the science image's PSF for the scope's filter and SCA |
| `psfs`, kind `reference` | under `reference_psf = "precomputed"`, or `"measured"` with a `reference_psf_set` named: the official row of the run's set for the scope's filter and SCA, key `{dataset, psf_set, fid, sca, kind}` |

Any other product, a second input of one kind, a `reference` row the
settings do not call for or of another set, a missing one they do, or an
input whose key is not the scope's fails the job before a manifest is
written.

`[difference] reference_psf` chooses the reference image's PSF. Under
`"measured"`, the base, it is derived data, measured by the job
({ref}`ruling <decision-reference-psf-measured>`). Right after
the resampled reference's background is subtracted, the job finds its
stars (DAOStarFinder at 8σ on the pixels finite and covered at the
coverage threshold; peak at least 400 times the clipped noise and at
most 3,500 DN/s, no neighbour within 14 pixels,
the whole 31-pixel stamp usable, and a second-moment width between the
science PSF's and 0.4 pixel more, since resampling only widens a star
while defect pixels are narrower and galaxies wider), builds an
effective PSF from the brightest 100 (`EPSFBuilder`, oversampling 4),
evaluates it at the pixel centres of a stamp the science PSF's size,
re-centred to 0.01 pixel (a secant step, and a grid search where the
step stalls, since the evaluated centroid's two axes are coupled), takes the science PSF's wings beyond 10 pixels (the measured
core within 6, a cosine taper between), normalises it, and gives that to
ZOGY's and SFFT's catalogs as the reference PSF. The wings are the
science PSF's because the ePSF is built on 31-pixel stamps and holds
nothing beyond 15 pixels, where the science PSF still holds 3.3% of its
flux: given the truncated stamp, ZOGY left a ring 10 to 20 pixels out at
every bright star (run 42, pass 4: 190 of 449 sources above S/N 20), and a
sub-pixel resampling kernel leaves the wings unchanged. When the run
names a `reference_psf_set`, any measurement error, fewer than ten stars
or another, falls back to the set's bound row, read as under
`"precomputed"` ({ref}`ruling <decision-reference-psf-fallback>`). With no
set named, any measurement error falls back to the science PSF, where
until 2026-12-06 too few stars stopped the job with exit 65. Every
measurement error sets `infobitssci` bit 12, and the job measures the
resampled reference's PSF under `"science"` and `"precomputed"` too, using
it only for that bit ({ref}`ruling <decision-infobitssci-gate>`); the
manifest's `refpsf` record holds the measurement's `measured_stars` and
`measured_sigma_px`, or its `measure_error`. The stamp is published as `refimage_psf.fits.gz`, and the
manifest's `metrics` hold `refpsf_sigma_px`, `refpsf_stars`,
`sci_psf_sigma_px`, `psf_centroid_offset_x_px` and `_y_px` (the
reference stamp's centroid minus the science stamp's) and
`psf_centroid_offset_radial_px`, their quadrature sum, which with
`refpsf_stars` and `ref_sci_added_variance_px2` (`ref_sigma_px²` less
`sci_star_sigma_px²`, the science image's own stars at the measurement's)
set `infobitssci` bits 18 to 21
({ref}`ruling <decision-infobitssci-refpsf-bits>`). On run 17's pass 4
reference the measurement takes 4.6 s and gives 1.080 pixels from 38
stars, against the science ePSF's 0.947. The peak floor was first 20
DN/s, set on F146, where it is 886 times the noise; in F184 and F213 it
left 8 and 6 stars of 2,100 and 683 detections and failed every
difference, so it is stated in units of the noise (fixes task 5, 400σ:
45 and 19 stars on the resampled references).

Under `"precomputed"` the job reads the bound row of the run's set
({ref}`ruling <decision-reference-psf-precomputed>`): it fetches the
row's `filename`, checks its MD5 against `checksum` and that the stamp is
an odd square the science PSF's size, normalises it, and writes it as
`refimage_psf.fits` with `PSFKIND`, `PSFSET` and `PSFID` saying so. A
missing file or one that fails a check stops the job with exit 65, and so
does a `"measured"` job's fallback that fails them, with the measurement's
error beside its own. The manifest's `refpsf` records the mode, the set,
the row (`psfid`, `filename`, `checksum`) and, under `"measured"` with a
set named, `fallback` and `measure_error`. `"science"` writes the science
PSF for both images, measuring nothing.

**Quality numbers.** Beside those, the manifest's `metrics` carry the
measurements that would have shown the null test's detections to be
artefacts on its first run, each from arrays the job already holds and
absent, never zero, when it cannot be made: the registration offset
(median centroid of science minus resampled reference at the reference
PSF's stars, before the subpixel shift), the reference stars' width and
its ratio to the science PSF's, the core (within 2.5 pixels) and ring
(2.5 to 6) fractions of the difference over star flux at the 30 brightest
isolated stars (when the job measures no reference PSF, under `"science"`,
`"precomputed"` or a fallback, the residual, ring and registration stars are the reference
mosaic's SExtractor catalog mapped onto the science grid, the registration
stars the residual stars' rule applied to it; a star with a hole in its
core is passed over and the next one down the list takes its place, a hole
being a pixel masked in the science image or uncovered in the reference
within 2.5 pixels of the centroid the number uses; on flight a saturated
core is masked), the noise correlation,
the usable fraction (finite and covered pixels), the candidates before the cap and the sources after it,
those above S/N 20, and the share on a reference-catalog source within 3
pixels. The database's `job_metrics` view exposes every job's metrics by
run, stage and scope, and `scripts/inspect_run.py` renders them per run,
with a gallery of the residual stars, each cutout divided by its star's
reference flux, before the run's checks. The metrics also hold the
science stars' own width (`sci_star_sigma_px`) and its ratio to the
science PSF's, the reference's scale factor (`scalefacref`), the
sources near bright stars and in their rings above S/N 20, and every
job's peak resident memory (`peak_rss_kib`, the process and its largest
child). The {ref}`quality gate <foundation-quality-gate>` reads them.

**The bright-star footprint flag.** What the null test leaves above S/N
20 after the fixes is bright stars, and that residual is flagged, not
fixed ({ref}`ruling <decision-bright-star-flag>`). The job sets bit
`1 << 14` (16384) of `sources.flags` on every kept source inside the
footprint of a bright reference source, a mosaic-catalog source with
aperture S/N above 100, whose footprint is a disc of radius
`max(4, 9.5 × 10^(0.2 (15 − m)))` pixels at its magnitude `m` on the
reference's zero point. Nothing is dropped. The bit is informational:
association and the packet stage clear it before their flag tests, so a
flagged source is associated and triggers, and its packet carries the
bit in `psfFitFlags` with no schema change. The metrics count the
flagged sources and their share of those above S/N 20
(`bright_footprint_fraction`), and the packet job counts its flagged
packets. The radius law, derived on run 46's published sources, flags
21 of 23, 15 of 19 and 11 of 15 of the sources above S/N 20 on F146 SCA
8, the fixes' own bright-star counts on those epochs.

## What it runs

The steps follow `dev`'s order, one module each under
`rapidpipe.science.difference`, and every external tool runs in the
work directory with `dev`'s file names and command lines.

The L2 image is moved to the primary HDU and converted to DN/s, with a
simple-model uncertainty image; when the L2 file carries intake's
`GAINEFF` and its `ERR`, the uncertainty image is the L2 err in DN/s
instead, and every difference uncertainty takes the err's source variance
and the effective gain ({ref}`ruling <decision-effective-gain>`). No
image the stage writes keeps `GAIN` or `RDNOISE`; the
background-subtracted science image and every difference image carry
`GAINEFF` [e- per DN/s] and `RDNOIEFF` [e-]. SExtractor catalogs it for the FWHM of
its point sources, with `MAG_ZEROPOINT` the image's `ZPTMAG`, its AB
zero point for DN/s ({ref}`ruling <decision-catalog-ab-zeropoints>`). Its SIP distortion is rewritten as PV, and SWarp
resamples the reference, its coverage and its uncertainty onto the
science grid. bkgest subtracts the background of the science image and
of the resampled reference. Gain matching compares the two images'
SExtractor catalogs for the reference's scale factor and the median
offsets, using the science image's own zero point and the reference's
`MAGZP`; with too few matched sources it falls back to the zero points
and zero offsets. Its two SExtractor runs keep `MAG_ZEROPOINT` 0, as
`dev`'s do, because gain matching adds the reference's zero point to
their magnitudes itself.

NaNs in ZOGY's inputs are replaced, extreme artifact pixels are
repaired when `[difference.sci_image] repair_extreme_artifact_pixels`
is true (the base's value; the flight overlay sets false), and the
reference is shifted by the median offsets. ZOGY runs
by subprocess, unless `[difference.zogy] run_zogy` is false, which skips
everything of ZOGY's in this paragraph
({ref}`ruling <decision-run-zogy>`). Its difference and significance images are masked where
the reference coverage is below threshold, the NaNs are restored, and
negative copies are made. The stage then makes the difference's
uncertainty image and the positive and negative SExtractor and
Photutils PSF-fit catalogs, the SExtractor magnitudes on the science
image's `ZPTMAG`, since every difference image is on the science image's
flux scale. SFFT follows with its own; the naive
subtraction follows with its image, uncertainty and SExtractor catalogs
and no PSF-fit catalog, so its two catalog-outcome bits (4 and 5) are
never set.

Every SExtractor run on a difference image, both signs of each
differencer, takes the science image's L2 `DQ` flags as its flag image,
`-FLAG_IMAGE` with `-FLAG_TYPE OR`: one 32-bit image made from the
converted L2 file's `DQ` HDU, every bit, padded to 4089 x 4089 with 0,
on the grid every difference and detection image shares. Each catalog
row carries `IMAFLAGS_ISO`, the OR of the flags over its isophote, and
`NIMAFLAGS_ISO`, the number of its isophote's flagged pixels, in the
published catalogs only: `xsources` does not store them. A file without
`DQ` gets an all-zero flag image, so its columns are 0. SExtractor
leaves NaN pixels out of an isophote, so the bits of `[intake]
dq_mask_bits`, whose pixels are NaN, never appear; only the bits the
mask leaves can. Any pixel NaN in the detection image drops its bits,
not only those of `dq_mask_bits`: the guide-window ghost boxes, the
science image's own NaNs, the reference's NaN pixels and the pixels
below the coverage threshold
({ref}`ruling <decision-difference-dq-flags>`).

SFFT, `modules/sfft/sfft_rapid_crowded.py`, fits its kernel on the
pixels its masks leave: under the shipped block, the segmentation's
sources less a disc around each gain-match catalog source at or above
the bsmask threshold, each disc centred on the source's catalog position
({ref}`ruling <decision-sfft-mask-offset>`). Where a dataset sets
`sfft_zero_margin` or `sfft_bsmask_isoarea`, the zero-filled pixels and
their margin, and the sources of large isophotal area, are left out too
({ref}`ruling <decision-sfft-kernel-masking>`).

Every external tool runs checked, SFFT included: a nonzero exit fails
the job with exit 70 and `ToolFailed: <tool> exited with code <n>; its
last <k> output lines: …` (up to 20 lines) on the job row, with no
fallback to the other differencer
({ref}`ruling <decision-tool-exit-checked>`). Nothing is caught around the
Photutils PSF fit: on an empty field photutils returns no table, which
is the empty catalog, and it raises only on a fault, such as a zero or
NaN uncertainty under a source, which fails the job.

Every PSF-fit catalog, ZOGY's and SFFT's, positive and
negative, takes the difference's non-finite pixels as its mask: the
finder sees them filled from their neighbours (a Gaussian of σ 1 px; a
hole wider than its 9 × 9 kernel is set to 0), and the finder and the
fit are both given the mask, so no filled value enters a flux; the
residual image is made from the unfilled data. Photutils' finder
otherwise drops any star with a non-finite pixel inside its kernel,
about 4 px, and passing the mask alone does not change that. A star
whose own peak pixel is masked is still missed
({ref}`ruling <decision-psfcat-nan-fill>`).

Under `[psf] fit_model = "oversampled"` ([psf](psf)), SFFT's PSF fits,
its two PSF-fit catalogs and the fit at each xsource, model the source
with the oversampled stamp kept beside the science PSF
(`<science PSF stem>_oversampled.fits`, `OVERSAMP` 3 for commissioning's
library) in place of the science PSF itself, as photutils' `ImagePSF`
with that oversampling, so each source is fitted at its own sub-pixel
phase. A missing companion rejects the job (exit 65), and the setting is
refused with `crossconv_flag` true, where SFFT's difference PSF is no
longer the science PSF. Every other reader of the science PSF keeps the
phase-averaged stamp: SFFT itself and the difference PSF it publishes, the
reference PSF under `reference_psf = "science"`, and ZOGY, whose
catalogs keep its own difference PSF
({ref}`ruling <decision-flight-psf-fit-oversampled>`).

**`dev`'s pixel columns.** On every row of both SFFT PSF-fit catalogs,
before the cap and whichever differencer is published, the job measures
`dev`'s `sumrat` (`sum(p) / sum(|p|)` over a 5 x 5 stamp after a 3 x 3
truncated median filter), `nneg` and `nbad` (the stamp's finite
negative and non-finite pixels), each after a 64 px Background2D local
background subtracted from a copy of the image, each catalog on the
image its sources are positive in. They are columns of the catalog
files and of `sources`, nullable: an unmeasurable value (the stamp off
the image) is NaN in the file and null on the row. Where the local
background fails, they are measured on the unsubtracted image, as `dev`
does ({ref}`ruling <decision-pixel-columns-background>`). They cost 4.3 to 5.2 s a
difference (`pixel_columns_s`).

## Declared outputs

The stage publishes, under `diff/` in the attempt's prefix, the files
`dev` uploads ({ref}`ruling <decision-difference-keeps-dev-files>`, which
replaced the trim of {ref}`2026-10-22 <decision-difference-trimmed>`).
Before the trim that was 72 files and 2.5 GB a job on the HLWAS ramp,
89% of the run's bytes. The files a person or the packet stage reads,
and the reader that earns each:

| File | Why it is kept |
|---|---|
| `sfftdiffimage_masked.fits.gz` | SFFT's positive difference; the `diffimages` row names it, and `packet` reads it for the difference cutout and forced photometry |
| `sfftdiffimage_uncert_masked.fits.gz` | its uncertainty, read by forced photometry |
| `awaicgen_output_mosaic_cov_map_resampled.fits.gz` | the mask: the resampled reference coverage map the difference is masked with |
| `zogy_diffimage_masked_psfcat[_negative].parquet`, `sfftdiffimage_masked_psfcat[_negative].parquet` | the catalogs, uncapped: SFFT's positive and negative ones are the catalogs `sources` is made from ({ref}`ruling <decision-negative-sources>`); the other two (ZOGY's two only when `run_zogy` is true) are diagnostics read by no stage; SFFT's two carry the pixel columns |
| `sfftdiffpsf.fits.gz` | the difference's PSF, for forced photometry on the difference |
| `refimage_psf.fits.gz` | the reference PSF the job measured, or the science PSF or the set's row it copied, and gave the differencers |
| `bkg_subbed_science_image.fits.gz` | forced photometry on the science image, and the science cutout |
| `awaicgen_output_mosaic_image_resampled_gainmatched.fits.gz` | the template cutout |

The difference, its uncertainty, the mask and the published catalog
are the trim's. Three of the others are what `packet` reads, the
reference PSF is the one the differencers got, kept for whoever checks
the subtraction (15 KB), and the three other catalogs are what a
comparison of the differencers reads.

The rest of `dev`'s uploads are kept beside them for diagnosis; no stage
reads them:

| Step | Files |
|---|---|
| input | the L2 science image |
| reformat | `<sci>_reformatted.fits.gz`, `<sci>_reformatted_unc.fits.gz`, and its PV-header copy `<sci>_reformatted_pv.fits.gz` |
| resample | `awaicgen_output_mosaic_image_resampled.fits.gz` and `awaicgen_output_mosaic_uncert_image_resampled.fits.gz`, before gain matching |
| PSF | the normalized science PSF, `<sci_psf>_normalized.fits.gz` |
| gain match | `bkg_subbed_science_image_scigainmatchsexcat.txt`, `awaicgen_output_mosaic_image_resampled_refgainmatchsexcat.txt`, `awaicgen_output_mosaic_uncert_image_resampled_gainmatched.fits.gz` |
| SFFT | `sfftsoln.fits.gz`, `sfftdiffimage_masked_negative.fits.gz`; with `crossconv_flag`, `sfftsoln_cconv.fits.gz`, `sfftdiffimage_dconv_masked_negative.fits.gz` and `sfftdiffimage_cconv_masked[_negative].fits.gz` |
| ZOGY (when `run_zogy`) | `zogy_diffimage_masked[_negative].fits.gz`, `zogy_diffimage_uncert_masked.fits.gz`, `diffpsf.fits.gz`, `scorrimage_masked[_negative].fits.gz` |
| naive (when `naive_diffimage_flag`) | `naive_diffimage_masked[_negative].fits.gz`, `naive_diffimage_uncert_masked.fits.gz` |
| catalogs | each differencer's SExtractor text catalogs, `<detection image>[_negative].txt`, each with `IMAFLAGS_ISO` and `NIMAFLAGS_ISO` ({ref}`ruling <decision-difference-dq-flags>`), SFFT's two with their extra columns and each a Parquet copy, `<detection image>[_negative].parquet`; SFFT's and ZOGY's Photutils `*_psfcat[_negative].txt`, `*_psfcat_finder[_negative].txt` and `*_psfcat_residual[_negative].fits.gz` (a sign's three only when its catalog was made) |

The SFFT SExtractor catalogs carry `dev`'s extra columns, appended as
`dev` appends them, for every source before the `xsources` prefilter,
and each has a Parquet copy ({ref}`ruling <decision-sfft-catalog-extra-columns>`).
Every FITS file is gzipped at level 1 as the intake's are
and its original removed; the `diffimages` row names the `.fits.gz`,
and its checksum is the MD5 of the gzipped file. Everything `dev` does
not upload (the input copies, SWarp's weight maps, bkgest's scratch
files, the unmasked ZOGY, S_corr and naive differences, SFFT's
segmentation maps, the science image's SExtractor catalog and the DQ
flag image) is removed before the upload. `packet` finds a difference image's PSF and uncertainty from
the image's own file name, so a run published before the trim, with
plain FITS, or with ZOGY published, reads as before. Trimming and compressing change no pixel: the
packets of four epochs published both ways had byte-equal cutouts, 781
of 781.

SFFT's published difference image carries `INFOBITS`, its `infobitssci`;
`DBPID`, its `diffimages.pid`; `JOBID`, the difference job; and
`BIT00VAL` to `BIT21VAL`, each bit's value with its condition and the
run's threshold as the comment ({ref}`ruling <decision-infobitssci-gate>`,
{ref}`ruling <decision-infobitssci-refpsf-bits>`).
The cards are read from `cdf/infobitssci.txt` in `[difference.paths]
cfg_path`, the bits in `cdf/infobitsref.txt`'s layout, each with its mask
value, `2**nn`, and its `[gate]` threshold key in place of the threshold,
which the run's value replaces; a line whose value is not `2**nn` or that
names no `[gate]` key fails the job. The gate's hold reasons still name
the bits from the code's table, which a test holds line for line to the
file (Russ Laher, 2026-12-15).

The manifest declares these tables:

| Table | Rows |
|---|---|
| `diffimages` | one, SFFT's positive difference image, keyed (dataset, expid, sca, fid); `rid`, `rfid`, `field`, `jd`, the centre and four corners, `infobitssci` (the difference's grade, bits 0 to 5 one per differencer and sign with no SExtractor catalog and bits 6 to 21 its quality checks, {ref}`ruling <decision-infobitssci-gate>`, {ref}`ruling <decision-infobitssci-refpsf-bits>`), `infobitsref` (the reference's grade), `status` 1, the file's MD5 |
| `diffimmeta` | one, keyed by `pid`: `dev`'s DiffImMeta columns (`field`, `hp6` and `hp9` of the field's centre, `fid`, `sca`, `nsexcatsources` (both signs' SExtractor rows before the prefilter), the gain match's `scalefacref`, `dxrmsfin`, `dyrmsfin`, `dxmedianfin`, `dymedianfin`) and the quality gate's numbers (`n_xsources_read_positive`, `n_xsources_prefiltered`, `n_xsources_snr_gt20`, `usable_fraction`, `registration_px`, `core_fraction`, `ring_fraction`) and the science image's `sciimage_gmedian`, `sciimage_gdatascale` (DN/s), `sciimage_percentpixsat` (per cent) and `sciimage_fwhm` (arcsec), and the resampled reference's PSF measurement under every mode, `refpsf_stars`, `refpsf_sigma_px`, `ref_sigma_px`, `sci_psf_sigma_px`, `ref_sci_sigma_ratio`, `psf_centroid_offset_x_px`, `psf_centroid_offset_y_px`, `psf_centroid_offset_radial_px`, `sci_star_sigma_px` (pixels) and `ref_sci_added_variance_px2` (pixels²), each null when not computed ({ref}`ruling <decision-diffimmeta>`, {ref}`ruling <decision-infobitssci-gate>`, {ref}`ruling <decision-infobitssci-refpsf-bits>`) |
| `sources` | SFFT's positive and negative PSF-fit catalogs, as `dev`'s loader loads them, each row with its sign as `isdiffpos` and a negative row's `sid` numbered after the positive catalog's ids ({ref}`ruling <decision-negative-sources>`), mapped onto the `sources` columns exactly as the import maps `dev`'s, inside `dev`'s fit-position bounds, through `dev`'s database prefilter (below), then per sign the brightest `max_sources` by flux over its error (shipped -1, no cap, every source, as `dev`; 0 keeps none); `sumrat`, `nneg`, `nbad` and the real/bogus score from the catalog |
| `xsource_scores` | only when `[difference] scorers` names a scorer: one per row the database takes of `xsources`, scorer and version, with the score (`job`, `xsid`, `cell`, `field`, `scorer`, `version`, `score`); RuBR-AT's score is `xsources.rb` and is not here ({ref}`ruling <decision-injection-and-scores>`) |
| `objects` | the objects this job founded: one per accepted source that matched no object of its own field or a neighbouring field as the job read them, founded in the source's own field, its id the position hash of that source |
| `memberships` | this epoch's matches, onto objects it read and onto those it founded: each with the source's offsets from the object's founding position and its flux, the membership's share of the object's sufficient sums |

**`dev`'s database prefilter** ports
the cut `dev`'s loader makes on SFFT's catalog: after the fit-position
bounds and before the cap, a source is kept when its `sumrat` is finite
and above `[difference.sources_database_prefilter] sumrat_prefilter_threshold`
(0.4), for each sign, and its nearest pixel is at least 2 px from every edge. A null
`sumrat` is rejected, where `dev` passes it, and the edge cut is
`dev`'s XSources rule applied here to the PSF-fit catalog. `""`
applies none of it, the raw SFFT control. A source with a finite rb
score at or below `rb_prefilter_threshold` (0.0, `dev`'s) is dropped, an
unscored one passing, and so is one whose PSF-fit S/N, `flux_fit /
flux_err`, is at or below `snr_prefilter_threshold` when one is set; each
is `""` for none, and the S/N one ships `""`: `dev` makes no S/N cut on
its sources and what one costs in recovered transients is unmeasured
({ref}`ruling <decision-sources-prefilter>`). The metrics' `n_candidates` counts after the cut. The quality
metrics (`n_candidates`, `n_sources`, `n_sources_snr_gt20` and the rest)
are the positive sources'; `n_candidates_negative` and
`n_sources_negative` count the negatives. The gate's count is the
xsources': `n_xsources_read_positive`, the positive SExtractor catalog's
rows before the edge cut and the prefilter, and `n_xsources_snr_gt20`, its
kept xsources above PSF-fit S/N 20
({ref}`ruling <decision-gate-xsources-fraction>`).

The stage draws `pid` from the `diffimages` identity sequence while it
reads its inputs, so the source rows carry it. Only SFFT's positive
image is a row; ZOGY's and the naive images never are.
A missing SFFT positive PSF-fit catalog publishes an
empty source set with its outcome bit set (`sources` is declared valid
when empty, `empty_ok`), where `dev`'s loader skips the job. The manifest also
records the zero point and where it came from, both FWHMs, the scale
factor, the registration residuals, the catalog counts, the count of
sources before the cap and kept, per sign, the real/bogus summary per sign, `differencer` and both differencers' source
counts (ZOGY's null when `run_zogy` is false), and the published files with
their plain and gzipped bytes, the gzip's seconds and what was removed.

## Association

The difference job associates its own sources
({ref}`ruling <decision-association-in-difference>`), each by its own
field ({ref}`ruling <decision-association-by-source-field>`). After the
catalog, it groups the sources the run's `[associate]` table accepts
(fit flags zero once the informational bright-footprint bit is cleared,
S/N at least `min_snr`) by the tessellation field each falls in,
wherever on the image that is. It reads the dataset's objects in those
fields and their neighbours in one short query, the objects every
published difference job of the dataset has founded there, of any run
({ref}`ruling <decision-objects-across-runs>`), and records that
read exactly: one `objects` input per founding job it saw, keyed by the
dataset, however many fields that job's objects were read in, in the
manifest's `reads`, which the publisher writes to `job_inputs`
({ref}`ruling <decision-catalog-reads-by-job>`). The xobjects read is
recorded the same way, as `xobjects` inputs.
This is the one input read at execution rather than named at launch.
It then runs `dev`'s first crossmatch pass in memory over every
accepted source: a source matches every object within `match_radius`,
and a source that matches none founds an object in its own field. The
radius is far below a field's width, so matching against the objects
read is matching against the source's own field and its neighbours.
`dev`'s second pass, where a source in a neighbouring field joins
objects only, inside the field's inclusion cone, is not taken: under it
a field no image is centred on founded nothing, and on the injected
SCA 8 footprint 0.40 of the injected sources were alerted while 0.96
were detected. Under the field rule 0.97 of the detected are alerted.

The manifest's `catalog` names `fields`: every field that gained an
object or a membership, and each one's neighbours. At publish, under
transaction-scoped locks on the dataset and each of those fields, taken all
at once or none in one statement that never waits (when one is held the
publisher rolls back and tries again), the publisher reads the objects
founded since the job's read in those fields, by jobs not in its
recorded read, of any run. It finds those jobs in `job_fields`, which
records the fields each job's rows went to, and reads only their
objects, so the read's work follows what was founded since the job's
read and not the fields' whole catalog
({ref}`ruling <decision-publish-lock>`). Two jobs founding either side of a boundary,
or of two runs at one star, share a lock, so they serialise, and no lock cycle can form. A founded object within the radius of one of them is
not inserted; its memberships go to that object, each one whose source
is within the radius of it, rebased to its origin. The manifest records
the outcome as `reconcile`. A job that founded no object has nothing to
reconcile: its memberships are onto objects already published, so the
publisher takes no lock for that catalog and reads nothing, and
`reconcile` records `objects_between` as null. Two epochs of one field in flight at once
therefore publish one object per star, whichever finishes first giving
it its id. A membership onto an object the job read is kept as matched;
a source that a job in flight founded nearby is not added to it, as a
sequential run would have, an edge case the reconcile does not cover.

The metrics add `n_objects_read`, `n_objects_founded`,
`n_memberships` and `n_sources_out_of_field`, the accepted sources
outside the image's own field.

## Settings

The run's `[difference]` table in `rapidpipe/settings/base.toml`
holds `max_sources` (-1, no cap; a non-negative value keeps the
brightest that many per sign, 0 none, and anything below -1 is refused), `dev`'s fit-position bounds, and one
subtable per `dev` ini section with `dev`'s values. The tool tables
(`[difference.sextractor_sciimage]`, `_gainmatch`, `_diffimage`,
`_diffimage_sfft`, `_diffimage_naive` and `[difference.swarp]`) copy
`dev`'s sections verbatim, `sextractor_mag_zeropoint` 0.0 included. At
run time the job's copies of `_sciimage` and `_diffimage` take the
science image's `ZPTMAG` instead, which every difference-image catalog,
SFFT's and the naive subtraction's included, starts from; `_gainmatch`
stays 0 and the run's stored body is unchanged
({ref}`ruling <decision-catalog-ab-zeropoints>`). Likewise the job fills
`_diffimage`'s `sextractor_flag_image` with its DQ flag image's name,
which `dev` reads and omits, and passes it with `sextractor_flag_type`
"OR" to every difference-image run
({ref}`ruling <decision-difference-dq-flags>`). The others, where a
value is new with the port or departs from `dev`:

| Setting | Value | Meaning |
|---|---|---|
| `[difference.paths] python`, `[difference.sfft] python_cmd`, `activate_cmd` | empty | ZOGY and SFFT run in the stage's own interpreter; `dev` hard-codes `python3.11` and its own SFFT environment |
| `[difference.paths] bkgest_code`, `bkgest_include_dir` | `bkgest`, `/opt/rapid/share/bkgest` | bkgest as the pipeline image installs it, where `dev`'s `/code/c` tree is absent |
| `[difference.paths] work_subdirectory` | `diff` | the working directory under the attempt's prefix |
| `[difference.awaicgen] zprefimg` | empty | an override of the reference zero point; empty reads the reference's `MAGZP` |
| `[difference.zogy] astrometric_sigma` | 0.0 | ZOGY's astrometric inputs, 0.0 as `dev` overrides them |
| `[difference.zogy] run_zogy` | true | ZOGY runs, as `dev`'s `[ZOGY] run_zogy`; false skips its images and catalogs (bits 0 and 1 never set) ({ref}`ruling <decision-run-zogy>`) |
| `[difference.sfft] crossconv_flag` | true | SFFT always runs ({ref}`ruling <decision-sfft-only-registered>`), under `dev`'s OpenUniverse block (cross-convolution, segmentation, gain-match catalogs, bsmask 50 / 100), the base's for every dataset ({ref}`ruling <decision-sfft-block-base>`); a dataset's overlay may carry its own values: GBTDS and RimTimSim carry `dev`'s socsims block ({ref}`GBTDS <decision-gbtds-sfft-socsims>`, {ref}`RimTimSim <decision-rimtimsim-sfft-socsims>`) and the flight overlay `crossconv_flag` false ({ref}`ruling <decision-flight-crossconv-off>`, [datasets](datasets)) |
| `[difference.sfft] sfft_zero_margin` | empty; flight 2 | commissioning's kernel-fit masking, not in `dev`: pixels that are 0 in either image (the stage's NaN fill) and those within this many pixels of one are left out of SFFT's kernel fit; empty leaves the option off the command ({ref}`ruling <decision-sfft-kernel-masking>`) |
| `[difference.sfft] sfft_bsmask_isoarea`, `sfft_bsmask_isofactor` | empty, empty; flight 2000, 2.0 | commissioning's: catalog sources with `ISOAREA_IMAGE` at or above the area are also masked, radius the larger of the bsmask radius and the factor times `sqrt(ISOAREA_IMAGE / pi)`, for a star whose missing saturated core leaves `FLUX_MAX` low; the factor is passed only with the area ({ref}`ruling <decision-sfft-kernel-masking>`) |
| `[difference.sumrat]` | `stamp_size` 5, `filter_size` 3, `lower_median` false | `dev`'s `[SUMRAT]`; `false` takes the mean of the two middle values of an even count, so pure noise's sumrat is about 0, where ZTF's median is biased to about −0.32 |
| `[difference.extra_catalog_cols]` | `nneg_nbad_stamp_size` 5, `pixel_cols_bkg_box` 64, `pixel_cols_bkg_filter_size` 3 | `dev`'s `[EXTRA_CATALOG_COLS]`: the `nneg` and `nbad` stamp and the local background the three columns are measured after |
| `[difference.sources_database_prefilter]` | `sumrat_prefilter_threshold` 0.4, `rb_prefilter_threshold` 0.0, `snr_prefilter_threshold` `""` | the `sources`' cuts, both signs, in this job and the import, kept apart from the `xsources`' ({ref}`ruling <decision-sources-prefilter>`): sumrat and the 2 px edge (`""` applies neither), a finite rb at or below 0.0, a PSF-fit S/N at or below the threshold when one is set; `""` is no such cut, and the S/N one ships off until a run has measured its cost |
| `[difference.xsources_database_prefilter]` | `sumrat_prefilter_threshold` 0.4, `rb_prefilter_threshold` 0.0, `snr_prefilter_threshold` 5.0 | `dev`'s `[DATABASE_PREFILTER]`, the `xsources`' cuts and the selection of the xsources the PSF fits run on; `""` is no such cut |
| `[difference.naive_diffimage] naive_diffimage_flag` | true | the naive subtraction runs, a diagnostic; false skips its image and catalogs, as `dev`'s |
| `scorers` | `[]` | the real/bogus scorers run on the xsources beside RuBR-AT, each a name, a version and at most a threshold, which cuts nothing; the one there is, `{name = "stand-in", version = "2027-01-01-science25"}`, has none ({ref}`ruling <decision-injection-and-scores>`) |
| `reference_psf` | `"measured"` | the reference PSF the differencers are given: `"measured"`, from the resampled reference's stars; `"science"`, the science PSF for both images, for a field whose reference stars cannot be measured (the GBTDS bulge, [datasets](datasets)); or `"precomputed"`, the row of the run's `reference_psf_set`, `dev`'s static reference PSF as an option (flight) ({ref}`ruling <decision-reference-psf-precomputed>`); the resampled reference's PSF is measured under every mode, for `infobitssci` bit 12 ({ref}`ruling <decision-infobitssci-gate>`) |
| `reference_psf_set` | `""` | the imported reference PSF set the run reads, by name; `"precomputed"` with none is refused at `run create` ({ref}`ruling <decision-precomputed-needs-set>`), and under `"measured"` a set named is the fallback ({ref}`ruling <decision-reference-psf-fallback>`) |
| `[difference.statistics] clip_correction_seed` | 0 | seeds the clipped-statistics correction's random draw; negative is `dev`'s unseeded draw |

With the seed pinned, the same inputs give the same pixels and rows,
apart from the FITS `DATE` cards and bkgest's time-stamped tables. The
unseeded draw moves every clipped standard deviation by about 3e-4 and,
through the PSF-fit threshold, the source count by a few: 5,539 to
5,544 for one epoch over four runs. Two seeded executions of one epoch
on the same instance type were identical row for row. A third on a
different CPU family gave the same 5,536 sources with 2,156 rows
differing in some column, most by less than a microarcsecond; the cause
is likely floating point that depends on the CPU, and is not verified.

## Measured

On SMDC on 2026-10-21, on Batch with one vCPU and 24 GiB, 69 epochs of
field 4658155, SCA 8, W146 against the 25-frame reference took 1,091 to
1,181 s each in the container (median 1,124 s), against 1,324 to
1,369 s on a two-frame reference; the cause of the difference was not
probed. The largest child process peaked at 14.54 GiB whatever the
reference, and each job wrote 72 files, about 2.8 GB, before the trim.
On 2026-10-23, on the HLWAS data, a trimmed job published 10 objects,
247 MB, against 2,547 MB in 72 for the same epochs before; the gzip
took 7 to 9 s of a 227 s median container, the same median as before.
Uncapped, the
epochs gave 4,708 to 5,748 sources, 365,104 in all, 0.975 of `dev`'s
own catalogs' total.

Against `dev`'s night, which used a reference of 25 frames outside it,
the port's difference images correlate with `dev`'s at 0.961 to 0.978,
with a median absolute deviation of 4.79 against `dev`'s 4.87. Source
positions mostly do not coincide: about 21% of the port's sources lie
within 0.055″ of one of `dev`'s, and the two brightest-500 lists share
12%. With the same reference as `dev`, an earlier host run of one epoch
correlated with `dev`'s difference at 0.99989. The real-tool run
against fixed inputs and the IMSS comparison remain the team's gate
before operational use.

**ZOGY against raw SFFT, on the same bytes** (2026-10-24, rapid PR 418):
the same L2 arrays, reference and PSF rows differenced both ways, with
SFFT's raw positive catalog published and no prefilter.

| | ZOGY | SFFT |
|---|---|---|
| HLWAS injected, `001_0001` SCA 8 F146, passes 4 to 6 (runs 81, 88): detected of 600 injected | 542 | 256 |
| the same: detected at AB 24 / 25 | 0.97 / 0.99 | 0.61 / 0.00 |
| the same: false positives per epoch (bright-flagged) | 228 (145) | 385 (289) |
| the same: core fraction | +0.003 | +0.252 |
| OpenUniverse TDS, H158 SCA 10, ten epochs (runs 80, 89): detected of 410 evaluated | 35 | 24 |
| the same: core fraction | +0.005 | +0.005 |
| difference seconds, median (HLWAS; OpenUniverse) | 205; 292 | 219; 279 |

On HLWAS SFFT leaves about a quarter of each bright star's flux in its
core, so the 500-source cap fills with stars; on OpenUniverse its stars
subtract cleanly and the cap fills with candidates matched to no truth
row. `sumrat > 0.4` keeps 0.90 of the bright-flagged SFFT candidates on
the HLWAS sample, so the column alone does not remove them (run 96: 0.997
of 391 injected, 0.68 of 6,464 noise).

With `dev`'s prefilter on the same injected bytes (rapid PR 432, runs
103, 105 and 107 on `rapid-rebuild:76`), SFFT detects 275 of 600 against
raw SFFT's 256 and ZOGY's 542, none in the AB 25 bin (ZOGY 57 of 57),
with 388 false positives per epoch against 385 and 214. The cut keeps
about 0.7 of SFFT's candidates, but the bright-star residuals it keeps
refill the cap. On the null epoch (runs 104, 102, 106) the packets are
182, 471 and 478. The core and ring fractions are image metrics, the
same with the cut and without it, so the gate's bounds, read on ZOGY,
stand for the shipped flavour.

SFFT's core residual on HLWAS is the stage's zero-filled DQ-masked
science cores in its unmasked kernel fit (5,096 px, 31% of Σ reference²;
masking them alone gives core −0.014). Under `dev`'s OpenUniverse block,
which the HLWAS overlay carries, the core is −0.000 and the ring −0.009
on one pair, with 179 of 200 injected matched against 130 (ZOGY 183;
rapid PR 435, run 109, Batch proof run 111)
({ref}`ruling <decision-hlwas-sfft-block>`). With the prefilter under
that block, on the same injected bytes (rapid PR 440, runs 114 and 113
on `rapid-rebuild:77`), SFFT detects 530 of 600 against ZOGY's 542, the
losses only at AB 26 and 26.5, with 102 false positives per epoch (118
at the highest) against 214 (233) and 86 null packets against 182; the
total detected is short, so `diff_flavor` stayed `zogy`
({ref}`ruling <decision-hlwas-sfft-rearm>`). As the shipped default
(rapid PRs 485 and 490, runs 145 and 146 on `rapid-rebuild:91`, against
ZOGY's 144 and 127): detected 533 against 546 of 600, false positives per
epoch 102.7 (119) against 213.3 (233), 86 null packets against 181
({ref}`ruling <decision-sfft-default>`).

The finder fill (rapid PR 439, on `rapid-rebuild:78`, ZOGY, same
bytes): on SCA 7, whose isolated masked pixels blinded 24% of its area,
detection below AB 25 rises from 0.728 to 0.959 (within 5 px of a mask
9 → 81 of 93), false positives per epoch 174 → 165 (runs 115, 117); on
SCA 8 detected 542 → 545 of 600, false positives 214 (233) unchanged
(run 116). Candidates before the cap rise where the difference has
isolated masked pixels.

The naive PSF-fit catalogs not made (rapid PR 446, `rapid-rebuild:79`,
same bytes, RimTimSim F213 epoch 4571, runs 122 → 124): the difference
job takes 2,645 s against 4,169 s, `sources` equal in all 27 columns,
`diffimages` equal but `checksum`, the MD5 of a file whose header
carries its job id and timestamps (pixels equal). ZOGY's negative and
SFFT's positive PSF-fit catalogs are now 71% of that job.

## Not decided here

- Source-level parity with `dev`. The two references are 25 different
  frames, so their noise differs, and most of a chip's sources sit near
  the 5σ PSF-fit threshold, where which noise peaks cross it would
  differ while the images agree; that reading fits every figure and is
  not verified. A check needs the same reference frames or injected
  sources with known positions.
- Excluding the zeroed DQ cores from SFFT's fit on the simulations. The
  lever is built, `sfft_zero_margin`, and on for flight only, at
  commissioning's value, which was chosen on a commissioning field and
  is not measured on any dataset the rebuild runs; the other datasets'
  blocks are unchecked for the same effect. Under the shipped block
  `n_sources_snr_gt20` sits at the cap on every epoch, so the gate's
  count check could not see such an SFFT epoch off-scale while it read
  that count (it reads the xsources' since
  {ref}`the xsources fraction <decision-gate-xsources-fraction>`).
- Whether the naive subtraction keeps running now that its PSF-fit
  catalogs, and so its two catalog-outcome bits, are gone; its image
  and SExtractor catalogs remain, and turning it off is a settings
  change.
