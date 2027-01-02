# The loop

**Status: current**

`rapidpipe loop` carries a selection of a live run's data from the
source root to its packet sets, each of which its packet job sends to
the Kafka topic. Each pass admits what is new and moves every ready
epoch one stage forward; the loop sends nothing itself. It is one verb run under a timeout from a host, not a service
and not a scheduler of its own. The [foundation](foundation) page
states the records it reads and writes, and the
[intake](intake) page the stage it starts with.

This page replaces the processing-date loop of the retired run model,
with its operations-registry trigger, loop spec, per-date runs and
promotion. Where an older page still points at that loop's discovery,
classification or commands, this page governs.

## In plain terms

The loop looks at the run's source root and at the database, decides
what can run now, submits it to Batch without waiting, and goes to
sleep. Two minutes later it looks again. A filter and SCA with no PSF
gets a job that derives one, and its files wait for it; a file nobody
has taken in gets an intake job; a field with all its images taken in gets a
reference; an image with a reference gets a difference; and each
field's association and packets advance one epoch at a time, oldest
first. Each packet job sends its own set to the topic as its last
act, and `rapidpipe publish --run`, run beside the loop, sends a set its
job could not. When a pass finds nothing new, nothing running and
nothing to submit, the selection is drained and the loop exits.

## Starting a night

Before the loop runs, a night needs four things: a run that names its
source root and reference bound, that run made live for its survey and
dataset, the dataset's catalog copies (Gaia, NED, NED-LVS) and the solar-system
predictions' root (`ss`) imported under it, and a job
definition revision whose image runs the run's revision. The commands
below run from the top of a checkout of `main`, in the rapid conda
environment, against the team's database. The environment is the
commented block of the
[repository README](https://github.com/Caltech-IPAC/rapid/blob/main/README.md)'s
Getting started section,
with `RAPIDPIPE_OUTPUTS_ROOT` an `s3://` prefix the Batch job role
writes. The example is HLWAS F146, pointing `001_0001`, SCA 8, with
passes 1 to 3 for the reference and pass 4's epoch differenced. It is
a test, so it takes a dataset name of its own, as every trial and test
does. Flight is the one dataset `flight`: a night of flight processing
is its live run admitting new files, and a new run starts only when
the settings or the image change ([datasets](datasets)).

1. **The environment and the names.**

   ```sh
   export PYTHONPATH=$PWD PY=<python3 of the rapid conda environment>
   rp() { $PY -m rapidpipe.cli.main "$@"; }
   D=<a dataset name of your own>                    # e.g. r00342-<initials>-<date>
   SOURCE_ROOT=s3://stpubdata/roman/nexus/soc_simulations/r00342/l2/
   BOUND=61591.4056                                  # the F146 bound, between its third and fourth passes
   GAIA_PREFIX=s3://roman-rapid-catalogs/gaia/DR3/          # the team's Gaia mirror (datasets page)
   NED_PREFIX=s3://roman-rapid-catalogs/ned/36.1_20260527_v2/  # the team's NED copy; NED-LVS is its lvs/
   SS_PREFIX=s3://roman-rapid-catalogs/ss/                   # the solar-system predictions' root, every day under it
   REV=<the 40-character sha of the image the job definition runs>
   JOBDEF=rapid-pipeline:<n>                         # the revision registered for that image
   ```

   The job definition revision comes from `rapid_systems`: `rapidctl
   pipeline build` registers one per image.
   The run records a code revision, not a job definition, so the
   revision is the loop's argument.

2. **The run.** `run create` resolves the settings once, from the base,
   the dataset's overlay and the `--set` values, and prints the run's id.
   The source root and the bound are the two keys the base leaves
   absent, so they always come by `--set`. The other filters' and
   datasets' bounds are in the pipeline repository's
   [runbook](https://github.com/Caltech-IPAC/rapid/blob/main/docs/runbook.md), A run.

   ```sh
   RUN=$(rp run create --who "$USER" --why "<why this night>" --revision $REV \
     --overlay rapidpipe/settings/datasets/hlwas-r00342.toml \
     --set "intake.source_root=\"$SOURCE_ROOT\"" --set reference.selection.before_mjd=$BOUND \
     --survey HLWAS --dataset $D)
   rp run show $RUN | head -20
   ```

3. **Make it live.** A change group is a JSON list of items. This item
   opens the live binding of the survey and dataset for the run:

   ```sh
   echo '[{"open": {"survey": "HLWAS", "dataset": "'$D'", "run": '$RUN'}}]' > live-$D.json
   cat live-$D.json      # [{"open": {"survey": "HLWAS", "dataset": "r00342-...", "run": 91}}]
   rp official change --group live-$D.json --who "$USER" --why "run $RUN live for HLWAS $D"
   ```

   It prints the group's id. A dataset that already has a live run
   refuses the group (exit 1). To replace that run, the same item closes
   its binding as well: `{"close": <the old run's "live" from run show>,
   "open": {...}}`. `official undo <group>` reverses a group.

4. **Register the catalogs.** The packet stage names one official
   catalog of the dataset per switched-on match, `[packet] gaia_match`,
   `ned_match`, `lvs_match` and `ss_match`, all four on as shipped, so one
   import registers the four, once per dataset, on this host; it names
   each one's prefix and copies nothing (NED-LVS is under the NED
   prefix, and `ss` is registered once as version `rolling`, its days
   found by date when a packet is made):

   ```sh
   rp job local --run $RUN --stage import \
     --scope '{"gaia": {"version": "DR3", "prefix": "'$GAIA_PREFIX'"}, "ned": {"version": "36.1_20260527_v2", "prefix": "'$NED_PREFIX'"}, "lvs": {"version": "20260424", "prefix": "'$NED_PREFIX'"}, "ss": {"version": "rolling", "prefix": "'$SS_PREFIX'"}}' \
     --expects '[{"product": "catalogs", "key": {"dataset": "'$D'", "name": "gaia", "version": "DR3"}, "binding": null}, {"product": "catalogs", "key": {"dataset": "'$D'", "name": "ned", "version": "36.1_20260527_v2"}, "binding": null}, {"product": "catalogs", "key": {"dataset": "'$D'", "name": "lvs", "version": "20260424"}, "binding": null}, {"product": "catalogs", "key": {"dataset": "'$D'", "name": "ss", "version": "rolling"}, "binding": null}]'
   ```

   It prints the job's result: `"published": true`, `"live": true`,
   `"refusal": null`. Without a copy whose match is on, the loop exits 64
   when the first packet job is due, printing `rapidpipe loop: the run
   has no official catalogs binding named ss for the packet stage, and
   [packet] ss_match is on` (naming each missing one). A packet job reads
   the newest `ss` day at or before its exposure, and for an exposure
   older than the root's oldest day it reads that oldest day and moves
   it back, so no day is ingested for the past; the set's manifest
   records the day read and `gap_days`, the days from the day's noon to
   the observation (rapid PR 627).

5. **The loop**, under a timeout (which runs the module, since it cannot run the `rp` function), from this host:

   ```sh
   timeout 5400 $PY -m rapidpipe.cli.main loop --run $RUN --filters F146 --scas 8 --pointings 001_0001 --passes 1,2,3,4 \
     --job-definition $JOBDEF --interval 60
   echo "loop exit $?"
   ```

   It prints one JSON line a pass. Its first pass submits the PSF job,
   and later passes the intakes, the reference, the difference and the
   packet. The sample drained in 9 to 15 minutes (runs 86, 87, 90 and 97, 2026-10-24).

6. **Check the run.** The account after every run is `rapidpipe run
   account`. For a closer look, on request:

   ```sh
   python scripts/check.py --run $RUN
   ```

   It prints one line per check, `<name>: <state>, <examined> of <in
   scope> <unit>, <s> s`, the state `passed`, `sample passed`,
   `failed` (with its first counter-example), `not completed` or `not
   applicable`, and exits 1 on a failure, 2 when a check did not
   complete. `--list` gives each check's contract and cost, `--only`
   chooses checks, `--sample K` or `--full` the size and `--budget S`
   each check's seconds. `scripts/check_run.sh`, the October
   acceptance suite, is not run after production runs.
7. **Close the test.** A test's dataset is live only while it runs
   (Ben, 2026-10-30): once the run is checked, close its live
   binding, the `live` id `run show` prints, so a loop started on it by
   mistake submits nothing and the live list names what is running.
   ```sh
   LIVE=<the live id that run show prints>
   echo '[{"close": '$LIVE'}]' > close-$D.json
   rp official change --group close-$D.json --who "$USER" --why "night $RUN checked"
   ```
   `official undo <group>` reopens it. The bindings of the 113 finished
   nights of 2026-10-21 to 10-27 were closed in one group (30820) on
   2026-10-30, leaving runs 158 and 159 live. `flight`'s live run is not
   closed at a night's end: it stays live, admitting new files, until a
   new run of `flight` takes its place (Ben, 2026-11-14 07:17 UTC).

**What the exit codes mean**, as on `main` with the drain on request:

| Code | `loop` | `job local` |
|---|---|---|
| 0 | the selection drained with no failed or refused job (or one `--once` pass saw none) | the job published; one published unbound only because its run is not live has that refusal on stderr and on its row |
| 2 | it drained on request (SIGUSR1, [below](#draining-on-request)) with no failed or refused job; its last line on stderr gives the counts left unsubmitted. Start the loop again to take them up | not returned |
| 1 | the run is stopped (`run stop`; who stopped it and why on stderr, nothing listed or submitted), or it drained around failed jobs, or jobs published with their binding refused. Each is named on stderr and in the last pass's `failed`, and the rest of the selection drained around them. Read the row's `refusal` (`rp job show <id>`), fix the cause, rerun with `rp job submit --job <id> --job-definition $JOBDEF`, then start the loop again | the job published but its binding was refused, for any reason but its run not being live |
| 64 | a usage error: the run does not exist, the selection cannot be parsed, its first pass found no file of the selection under the source root (named in the message: the term that admits no file, or the terms together with their counts, or the root and its reader), or the dataset lacks an official catalog for each switched-on match (Gaia, NED, NED-LVS, `ss`) when a packet job is due | the run or an input does not exist, or the arguments are wrong |
| 65 | not returned | the stage rejected a declared input (difference, reference or import), `CommandExit: <reason>` on the row |
| 70 | an unexpected error, traceback on stderr | the stage failed: an exception (a stage's own `KeyError` among them, with its traceback), or a tool's nonzero exit (`ToolFailed`, with the tool's name, code and last 20 lines on the row) |
| 75 | a transient failure: the database was unavailable, or an AWS call was throttled or timed out. Start the loop again | the same; Batch repeats such a job on its own |

## Draining on request

A running loop can be asked to take nothing more in and finish what it
has: send its process SIGUSR1. From that moment it submits no `psf`,
`intake`, `reference` or `difference` job, the rest of a pass under way
included (a submission already in flight completes), and reruns none of
those whose container died: such a job is reported failed, as today.
Every difference already submitted still gets its packet job when it
publishes, however many passes later, and a difference or packet job
whose container died is still rerun once, since it is work already
taken on. Each pass from the signal on carries `"draining": true` and
`left`, the work left out by stage: `intake` the files not taken in,
`psf` and `reference` the jobs planned and not submitted, `difference`
those planned and not submitted with the deferred ones. A pass before the
signal carries neither.

Once a draining pass finds nothing of the run pending and no packet job
to submit, the loop exits 2, or 1 when a job of the run failed or was
refused its binding, as a drain does; its last line on stderr says it
drained on request and gives the counts left. Started again on the same
run with no signal, the loop takes up what was left. A second SIGUSR1
changes nothing. SIGTERM and SIGINT still end the loop at once, leaving
what it submitted to run on and the packets of the differences that
publish after it unsubmitted; `run stop` still ends the run's work on
Batch at once. `--once`, `--stage` and `--dry-run` make one pass and do
not take the signal as a drain; `--local` does, between or during its
jobs.

To a process:

```sh
kill -USR1 "$LOOP_PID"   # the loop's process id
```

To a loop run as a systemd unit, to the loop's process alone, so that a
wrapper script or anything else the unit started is not signalled:

```sh
systemctl --user kill --kill-whom=main --signal=USR1 <unit>
```

The unit's main process must then be the loop itself (`exec` it from a
wrapper script). `systemctl stop` sends SIGTERM and ends the loop at
once, which is not a drain.

## The run's account

A loop whose pass drains, on its own or on request, prints the run's
account as its last line on stdout, `{"account": ...}`, the same JSON
`rapidpipe run account --run N` prints ([tool](tool.md)), so no person has
to remember to ask for it. The account is read from the database alone:
the run's jobs by stage and state with their failures grouped, what each
L2 file the run took in became and what each of its differences' packet
set became, its packet sets sent, held by the gate, inside their send
window and unsent past it, its quality medians beside its dataset's
five most recent earlier runs with a published job (named under
`compared_with`, so the read does not grow with the history of a dataset
such as `flight`), and the input versions it saw. It informs one decision,
whether someone in operations needs to look at the run, and gives no
verdict on the products' content (Ben, 2026-12-09: the account is the one
routine check after a run, in place of `check_run.sh`'s per-run suite).

The loop's own exit code is unchanged by it: an account that cannot be
read, for any reason, is one line on stderr saying why, and the loop exits
as it would without it. The account's exit codes,
for `run account`: 1 when its `attention` names a reason a person should
look (a failed job, a binding refused under the live run, a packet set
unsent past its send window, an L2 file or a difference unaccounted for,
a packet set issued without a catalog match that could not run),
else 2 while work is
outstanding (a job launched or running, a set inside its send window), so
a caller asks again later, else 0. A packet job sends and stamps its own
set, so a set is inside its window only when that send did not happen;
a loop that drains then gives 2, and `run account` asked again once the
window has passed gives the settled answer.

A run that is not live publishes its rows unbound, which is what such a
run is for, so the account reports `live` and counts its jobs published
unbound for that reason alone as `unbound`, apart from failures and out of
`attention`. The loop itself still counts them among `failed` and exits 1.

An L2 file with no difference is not an error when the database explains
it: a reference epoch (before `[reference.selection] before_mjd`), no
reference for its field and filter, or a reference job pending or failed.
One with an official reference, no difference job and nothing of the run
pending counts as `no_difference` without being called an error, since a
loop's `--mjd` or `--dates` window keeps a row from its difference and is
recorded nowhere. A published difference always gets a packet set (an
empty one when it has no trigger), so one with none and nothing pending
is `unaccounted`.

## The selection

```
rapidpipe loop --run <id> [--filters F146,...] [--scas 8,...] [--pointings VVV_EEEE,...] \
    [--passes 1,2,3] [--exposures PREFIX,...] [--programs 1049,...] [--stems STEM,...] \
    [--mjd LO-HI | --dates YYYY-MM-DD..YYYY-MM-DD] \
    --job-definition <name:revision> [--job-queue <queue>] [--max-intake 125] [--interval 30] [--once]
rapidpipe loop --run <id> [selection] --local [--stage NAME]
rapidpipe loop --run <id> [selection] --dry-run [--stage NAME]
```

The selection is its terms, every one `all` when left out (2026-11-17;
until then filters, SCAs and pointings were required): filters, SCAs,
pointings, either `all` or a list of `VVV_EEEE`, a visit and an
exposure, and the survey's passes, applied to the listed files and the
L2 rows alike: a row is read by the stem its intake job took the file
from (`jobs.scope ->> 'file'`), never by its `expid`, which is a serial
that carries no meaning ([exposure id](exposure-id)); an imported row
has no stem and is selected only when no pass, pointing, exposure or
stem term is set. A GBTDS pointing is the visit modulo six, so it does not
bound that survey's epochs; a sample there is a source root of chosen
files ([datasets](datasets)). Under an OpenUniverse run
(`[intake] reader = "openuniverse"`) a pointing is the observing
sequence's row; the loop lists each
selected filter's prefix in the simulation's legacy spelling
(`--filters F158` lists `H158/`), and `--passes` is refused. Under a
RimTimSim run (`[intake] reader = "rimtimsim"`) the loop lists the
source root's flat prefix of `_lite.fits.gz` files, a pointing is the
file's exposure number, and there are no passes.
Under a socsims lite run (`[intake] reader = "socsims-lite"`, `dev`'s
converted socsims files) the loop lists the SOC observations' flat
`_cal_lite.fits.gz` files and selects them as SOC stems.
`--exposures` bounds any selection by the exposure's name, the stem
with its detector and file-kind suffix removed: comma-separated
prefixes, a file or row admitted when its name starts with any of
them, with the other terms. A SOC name runs program, plan, pass,
segment, observation, visit and exposure in that order, so a prefix is
a stretch of that hierarchy (Russ Laher's 10/20/2026 subset with its
reference frames, pass 2 whole and pass 5 observation 3 visits 61 to
64 of r00340, is `--passes 2,5 --exposures r0034001002,r0034001005001003061,r0034001005001003062,r0034001005001003063,r0034001005001003064`).
`--programs` selects programs within the dataset, comma-separated
program numbers (`1049,1018`, or `-2`), all by default. A listed stem's
program is the one intake will write for it: the run's `[intake]
program_id` when its dataset sets one, else the SOC stem's own five
digits, and a stem with neither is not admitted. An official L2 row's
program is its official `exposures` row's `program_id`, and a row whose
exposure has no official row yet is not selected until it has one. So
references are built only from the selected programs' frames, and only
their images are differenced and packeted; an official reference of the
field, built from frames of any program, is reused, and a difference
job matches its sources against the dataset's objects of every run,
whatever program founded them. Per-program work on flight is a
selection within the one dataset, never a dataset of its own.
`--stems` names files by stem (the L2 file name without `_cal.asdf`),
comma-separated or `@FILE`, one per line: the listing is cut to them,
and an official L2 row is selected when the stem its intake took in
gives a named stem's exposure name, SCA and filter, so the same term
selects a file to ingest and the row it became; an imported row has no
intake stem and is never selected by `--stems`. `--mjd LO-HI` bounds the official L2 rows by `mjdobs`, inclusive,
and `--dates LO..HI` is the same window given as UTC dates, inclusive of
both days. Neither bounds the files to ingest: a stem carries no date
([datasets](datasets)), so under a date selection every new file of the
other terms is taken in, and the window applies from the reference on.
A source root is the unit of what arrives, chosen by
`scripts/stream_l2_files.py`, which queries MAST by date; the window is
the unit of what is processed.
A selection admits only its own reader's stems. A pointing is
the same (visit, exposure) pair in every pass of a filter; the
observation number is not part of it, since it can change between
passes of one filter. The selection is the operator's instruction for
this invocation and is recorded in every pass's summary. It is not part
of the run's recipe: widening it changes nothing in the run's settings,
and the same run can be drained one pointing, one SCA or one footprint
at a time.

The loop is for the live run of a survey and dataset. The run's
settings name its source root, and the run holds exactly one open
catalog binding per switched-on catalog copy (Gaia, NED, NED-LVS),
which every packet job names. The job definition is an
argument because the run records a code revision, not a job
definition. The loop changes no stage code, so it may run from a newer
checkout than the run's revision while the jobs run the run's image.

## Running it here

Three switches run the same pass without Batch (2026-11-17; they
replace the hand-written `job local` chain the README's quickstart
carried, one job record typed per stage).

- `--dry-run` plans one pass and prints it: the submissions the pass
  would make, each with its stage, scope, inputs and expectations as
  `job submit` would take them, and the pass's counts, including what is
  held and why. It records nothing, submits nothing and asks Batch
  nothing; it reads the source root and one snapshot. It assigns no
  exposure id: an exposure the dataset has none for is planned with
  `expid` null and named under `unassigned`, and the real pass gives it
  one ([exposure id](exposure-id)). Intakes are planned once the
  dataset's PSF is official, so a fresh run's dry run shows one `psf`
  submission and the count of files not yet taken in as `new`, and
  names nothing under `unassigned` until the pass after the PSF. It implies
  `--once` and exits 0, or 64 when the pass admits nothing, as a first
  pass does.
- `--local` runs each planned submission here, in the pass's stage
  order, one at a time, through `job local`'s path: the job is recorded,
  its stage runs in this process under `RAPIDPIPE_OUTPUTS_ROOT`, and it
  is published. No job definition is given and no Batch client is made;
  the pass neither reconciles nor reruns. A packet job sends its own set
  to the run's `[kafka]` endpoint as its last act, as under `job local`,
  and the pass reports `held_sets`, the run's unsent sets the quality
  gate holds, and `sets_unsent`, the rest. Nothing is ever pending between
  local passes, so the next pass starts at once and `--interval` has no
  effect: passes repeat until one drains, or until a job fails, which
  holds its key as on Batch and ends the loop with exit 1 once the rest
  has drained. `--max-intake` applies.
- `--stage NAME` keeps only that stage's submissions of the pass, for
  looking at or running one stage at a time. A pass cut to one stage
  can never drain, so it implies `--once`.

`--local` and `--dry-run` need no `--job-definition`; with either,
`--job-queue` is refused. A run on a throwaway database with
`RAPIDPIPE_OUTPUTS_ROOT` a `file://` root, `--local` over a selection of
a few stems, is the quickstart.

## One pass

A pass first asks Batch about the jobs it holds pending, then reads the
source root's listing and one snapshot of the run's tables, decides
every submission from them in a pure function, submits each through
`job submit`'s path without waiting. It sends nothing to the topic.

The listing covers only the selection. A source key's first seventeen
characters name one observation, and an observation is one filter, but
a filter's observation number can differ between passes. So the loop
reads one key of each observation in the source root, keeps the
observations whose filter the selection names, and lists only those in
full. Over the HLWAS simulation that is 23,398 keys instead of 272,160.

Its order:

1. **psf**: the pass's new files are grouped by filter and SCA, and a
   pair without an official science PSF gets one [psf](psf) job, named
   by the pair's first new file, unless a psf job of the run already
   serves it. That SCA's files are held from intake until the row is
   official; they still count as new, so the
   pass is not drained while they wait. A selection needs no PSF
   imported: its first pass derives what is missing.
2. **intake**: one job per listed file the selection admits that no
   published intake of the dataset and no intake job of this run has
   taken, at most `--max-intake` per pass. Before it plans, the pass
   resolves the exposure id of every such file's name in `exposure_ids`
   (inserting the names it has not seen, in one committed operation)
   and puts it in the intake's scope, so the 18 SCAs of an exposure
   carry one id ([exposure id](exposure-id)). Each names its filter's and
   SCA's science PSF. The first intake of an exposure expects the
   shared `exposures` key; the others leave it out.
3. **reference**: one job per field and filter that a selected L2 row
   has as its own field, with no official reference and none pending or
   failed, and only while no intake of the run is pending, so a
   reference coadds every epoch the drain admits rather than the first
   two to land. Its frames are the selected official rows of the
   filter, of any SCA, whose `overlapfields` list the field, at least
   `[reference.selection] min_frames` of them, as `dev` selects them
   ({ref}`ruling <decision-reference-by-field>`). The job's scope records
   the first SCA among the rows it serves.
   With `[reference.selection] selection_type = "coverage"` the frames
   are chosen by how much of the reference they cover instead
   ({ref}`ruling <decision-reference-coverage>`). The candidates are the
   selected official rows of the filter whose `overlapfields` meet any
   tile under the reference's 9100 px footprint, so a frame that covers
   only the reference's margin counts too. The pass walks them in
   `mjdobs` order, then by distance from the reference's centre, then by
   L2 key, skips a frame whose footprint misses the reference, and stops
   once `max_coverage_fraction` of the reference's pixels reach
   `max_coverage_depth` or at `max_frames`. The job names exactly the
   frames chosen, and `min_frames` is not used. A field whose estimated
   fraction of pixels at `min_coverage_depth` falls below
   `min_coverage_fraction` less `coverage_estimate_tolerance` gets no job
   and is held ([The reference bound](#the-reference-bound)).
   With `[reference.psfcat] enabled` the job also names the PSF rows its
   catalog needs at its filter and scope SCA, as `[difference]
   reference_psf` says: the science row under `"measured"` and
   `"science"`, the run's set's row under `"precomputed"` and under
   `"measured"` with a set named. A missing set row stops the pass and
   names it, as for a difference. A missing science row gets one psf job
   for the pair, named by one of the reference's files unless a psf job of
   the run already serves it, and the reference waits under `held` until
   the row is official. Under `"measured"` the job also expects the 18
   `psfs` keys of its own set, `refimage-<field>-<filter>`, each naming
   the binding it replaces, so its measured PSF binds with it
   ({ref}`ruling <decision-reference-psf-stored>`).
   With a reference bound set, the rules change as described under
   [The reference bound](#the-reference-bound), and under
   `[reference.generations] rule = "doubling"` as described under
   [References in generations](#references-in-generations).
4. **difference**: one job per official L2 row whose field has an
   official reference and whose key has no official difference and no
   difference job of the run pending or failed. With a bound, only rows
   at or after it.
   The difference job associates its own sources with the field's
   objects as they stand ([difference](difference), Association).
   Under `[difference] reference_psf = "precomputed"`, and under
   `"measured"` with a `reference_psf_set` named (its fallback), the job
   also names the official reference PSF of the run's set for its filter
   and SCA; with none official the pass stops and names the missing row,
   as for a missing science PSF
   ({ref}`ruling <decision-reference-psf-precomputed>`).
5. **packet**: one job per official source set of the selection with
   no official packet set and no packet job of the run pending or
   failed, in any order. It names the reference, the run's
   catalog copies, the science PSF and the source set; the objects, their
   members, the forced window's images and the official packet sets'
   forced rows it reads as they stand when it runs, and records.
6. **Kafka**: nothing. A pass sends nothing and does not wait for a
   send: a packet job sends its own set as its last act. The recovery
   sweep for a set whose job died before its acknowledgements is
   `rapidpipe publish --run`, run beside the loop as its own process: it
   sends the official, unstamped sets whose Batch job has ended, or,
   where Batch cannot say, whose jobs ended more than `SETTLE_S`
   (3,660 s) ago, and that the quality gate does not hold
   ([foundation](foundation), Publication to Kafka), and reports the sets
   still their container's to send that the gate would send as
   `waiting`, those the gate holds as `held`, and as `late` the run's
   sets stamped more than `SETTLE_S` after their job ended, a lower
   bound on those a sweep sent.

A pass submits at most the run's `[batch] max_submissions_per_pass`
(250), in stage order, and reports the rest as `deferred`: the
breadth night's 3,456 intakes submitted at once throttled the parameter
store and 1,448 failed. The number goes with the interval: 250 every
30 s is the 1,000 every 120 s it was until 2026-12-09. `--max-intake`'s
default is 125 since 2026-12-11 (25 before, the 100 every 120 s of that
night): a job no longer reads the parameter store as it starts, and 125
is what every large run since 2026-12-09 was given by hand (the two
Kepler sets of 14,073 files and the three Rally sets), half of a pass's
250 submissions, so the later stages keep the other half. Neither number
is measured against what limits a pass, how fast it submits; both are to
be re-derived from a large run. A pass makes the run's `[batch]
submissions_at_once` of its submissions at a time, 1 as shipped, each on a
database connection no other uses, and its jobs are listed in the plan's
order all the same. One after another an intake takes about 0.08 s to
submit and any other job 0.13 to 0.16 s (the products duty's passes of
2026-12-31 to 2027-01-02), and Batch takes 50 submissions a second from an
account, so more than 8 at a time gains nothing. A submission that fails
fails its own job: with several at a time the others are still made, none
is begun once as many have failed as are made at a time, and the first
error then ends the pass. With `--job-queue` the submissions go to that
queue; a run whose `[batch.spot]` names a Spot queue sends each stage's
backlog there under the four rules of
[Spot, for bulk work](foundation) and reports `queues` and `attempts`.

There are no field chains and no admission order
({ref}`ruling <decision-association-in-difference>`): every epoch with a
reference is differenced at once, and every official source set gets its
packet job at once, so the loop's only waits are the reference's frames
and the queue.

**Pending and failed.** A job is pending while it is `launched` or
`running`. A job whose container Batch ended without `job run`
recording it is resubmitted once, its Batch name ending `-rerun`, and
held pending; if the rerun's container dies too, the job is failed. A
failed job is reported and never resubmitted: its key counts as taken
until a person reruns it, with `job run --job <id>` on
the host or `job submit --job <id>` on Batch, and the loop then carries
on from it. `job submit --job` marks a failed row `launched` as it
records the new Batch id, so a loop restarted at once counts it
pending. A failed job holds only the work that depends on it: the loop
keeps passing until the rest of the selection drains around it. A job
published with its binding refused counts as failed the same way. A
reference graded status 0 is one: its rows are published, its binding
refused with its fatal bits as the reason, so it is listed under
`failed`, holds its field and filter for the run, gets no difference,
and makes the verb exit 1 once the rest drains
({ref}`ruling <decision-reference-status-0>`). A new run plans it again
from the frames it has then; whether it should is open
({ref}`decision-open-questions`). A
job whose Batch request itself raises (throttled, a queue that does not
exist) is marked `failed` with that error in its `refusal`, never left
`launched` with nothing on Batch, and the error ends the verb (75 when
it is transient).

**The reconcile.** Every job row records the Batch job id it was last
submitted as. At the start of each pass the loop describes the run's
unpublished Batch jobs, a hundred ids a call, and reads the answer two
ways. A Batch job that has ended while its row still says `launched` or
`running` is a container that ended without `job run` recording it: the
row is marked `failed`, with Batch's exit code and its status reason in
the row's `refusal`, and it gets its one rerun (Pending and failed,
above). A row
marked `failed` whose Batch job is still queued or running is Batch's
own retry of exit 75 in flight, and the pass holds it pending rather
than exiting. Once Batch has ended a job, the job's own record is the
authority; a local job, or one Batch no longer describes, is left
alone. The whole reconcile took 0.1 s a pass.

**Drained.** A pass is drained when it found no new file, has nothing
pending and submitted nothing. The verb then exits 0. It exits 0 after
one pass with `--once`, 1 once the selection has drained around a
failed or refused job (or after a `--once` pass that saw one), naming each failed
job's stage and scope in the last pass's `failed` and on stderr, and
64 when the run's dataset lacks each switched-on catalog copy (Gaia, NED, NED-LVS) or when its first
pass admits no file: a selection that matches nothing under the source
root (a mistyped root, filter or pass) is named on stderr with the
root, filters, SCAs, pointings and passes, not read as a drain. A later
pass that admits nothing new is the drain. Each pass prints
one JSON line: submitted and pending per stage, failed, held, new,
admitted, listed, packets and sets produced, the reconcile's counts,
drained, its time and the selection. The next pass starts `--interval`
seconds after the last one started, or at once if the pass ran longer.
The default is 30 s (120 s until 2026-12-09): a stage's jobs are planned
on the pass after their input publishes, so the interval is the wait at
each hand-off between stages, three of them from intake to packet.

## The reference bound

A run may set `[reference.selection] before_mjd`, a modified Julian
date. With it set, a field's reference is built only from the epochs
before the bound that overlap the field, and only for a field an epoch
at or after the bound has as its own. Only the epochs at or after it
are differenced, so no epoch is subtracted from a reference that holds it.
The bound is a date rather than a list of passes because a survey such
as GBTDS has no passes ({ref}`ruling <decision-reference-bound>`). Absent, every
epoch may build the reference and every epoch is differenced, as
before.

With the bound set, a reference job names only those official L2 rows
with `mjdobs` before it, and waits until the selection's intake has
drained: every listed file the selection admits is published and no
intake of the run is pending. No intake pending is not enough on its
own, because a pass admits at most `--max-intake` files and a field's
next epoch can still be listed and unadmitted. The rows before the
bound get no difference, association or packet; the field's chain
starts at the bound.

A field that, once the intake has drained, has fewer than `min_frames`
official rows before the bound that overlap it, none at all included, gets no
reference. The pass reports it under `held`, with the field and the
reason, on every pass. A held field does not keep the loop from
draining, and the verb exits 0: the gap is recorded, with no timeout.

Under coverage selection a field is also held for coverage, with or
without a bound: when the frames the pass would choose give an
estimated coverage below the minimum less the tolerance, the pass
reports the field under `held` with `estimated coverage X < Z` and
plans no job ({ref}`ruling <decision-coverage-held>`). The estimate is
made again on every pass, so the field is planned once enough frames
arrive; with a bound its frames are fixed once the intake drains, so it
stays held for that run and a new run estimates it again. A reference
job that coadds its frames and measures its coverage map below
`min_coverage_fraction` fails with exit 65, the measured fraction its
reason ([reference](reference), What it runs), as any failed job: the
pass reports it under `failed`, its field's key counts as taken until a
person reruns it, and the loop exits 1 for it.

## References in generations

`[reference.generations] rule` says when a tile's reference is built and
what each image is differenced against. Under `"once"`, the base's
value, a tile and filter has one reference, never rebuilt, and every
image is differenced against it, as the steps above describe. Under
`"doubling"` the reference is rebuilt as passes accumulate, and an image
is searched only against passes that ended before its own began
({ref}`ruling <decision-reference-generations>`). A pass here is a
program's execution plan and pass number, read from the file name.

**The reference.** On each tile and filter the passes are put in the
order they ended. Generation n, for n = 1, 2, 4, 8 and so on, is built
from frames of the first n passes, chosen by coverage as above. It is
due once the n-th pass has been quiet for 12 hours, and only while no
intake of the run is pending. Generations are built one at a time,
lowest first, and each replaces the last as the tile's official
reference. One whose estimated coverage is too low is passed over.

**The search.** An image is differenced against generation n, where n is
the largest power of two not above the number of the tile's passes that
ended at least 12 hours before the image's own pass began. Alerts are
made from this difference alone. An image with no such pass, or whose
generation is short of coverage, is not searched and gets no packet set.
The pass counts it under `images`, with the reason.

**The history.** Once a tile has no generation left to build, each image
already searched, or not to be searched, whose official difference is
against another reference is differenced again against the newest one.
This history difference becomes the image's official one, which later
alerts read for their light curves and forced photometry. No alert is
made from it. An image whose search failed gets none.

Under `"doubling"` a pass submits searches and packets before references
and history, so a new image does not wait behind a rebuild. The rule
needs `selection_type = "coverage"`, and a run that also sets
`before_mjd` is refused.

**The replay.** With `replay_step_days` above 0 a run works its images in
the order they were taken, as if each had just arrived. The pass plans
only from the images taken before a clock, which it uses wherever it
would use the time now. The clock stands at the end of a step, the steps
being spans of that many days from the run's earliest image. It moves to
the end of the next step that holds an image once nothing is left to
plan, in work or still to be taken in, and it stops at the time now.
Behind the time now a reference waits for the step's searches and
packets. Each pass reports the clock, and how many images lie after it,
under `replay`.

**Two more settings**, both off in the base. With
`history_needs_another_pass` an image gets a history difference only
against a reference that holds a frame of a pass other than its own, so
sky seen once gets none. With `[difference]
reference_covered_fraction_min` above 0 the difference job measures the
share of the frame its reference covers before it subtracts anything,
and refuses the image below that floor. A refused search leaves its image
not searched, with that reason, and the same difference is not tried
again ({ref}`ruling <decision-gate-covered-part>`).

A label's injected side builds the generations its delivered side built,
from the same frames, and searches each image against the generation its
delivered twin is searched against.

## No chain (2026-10-24)

Until 2026-10-24 a field's object sets formed one chain, one `associate`
per epoch in `mjdobs` order, and its packet sets a second chain behind
it; an earlier epoch that arrived late was a rerun from that epoch. The
association now runs in the difference job against the objects of each
touched field as they stand
({ref}`by the source's field <decision-association-by-source-field>`), so data arriving out of order needs nothing: a late
epoch's memberships appear in the packets issued after it arrives and
never in those already sent
({ref}`ruling <decision-association-in-difference>`). Two SCAs on one
field still share one reference.

## What it measured

On SMDC, 2026-10-22, over the HLWAS simulation's F146 data:

| Selection | Epochs | Passes | Loop start to drained | Jobs | Failed |
|---|---|---|---|---|---|
| one pointing, SCA 8 | 6 | 18 | 34.7 min | 25 | 0 |
| every pointing, SCA 8 | 312 | 15 | 42.8 min | 1,300 | 0 |
| one pointing, all 18 SCAs | 102 | 18 | 34.6 min | 424 | 0 |

- **An idle pass** took 29 to 35 seconds on the ramp, about 30 of them
  the listing of the whole source root, 272,160 keys in 273 pages.
  Listing only the selection's observations brought it to 3.8 to
  5.8 s; the listing itself is 95 requests and about 4 s.
- **Submission** takes 0.17 to 0.3 s a job, two short transactions and
  one Batch request; 200 intakes went out in 34 s.
- **A pass that publishes** (then; since rapid PR 680 a pass sends
  nothing) about 52 packet sets took 251 to 274 s on
  the ramp, about 4.3 s a set and three connections a set, more than
  twice the interval. One connection and one flush per pass brings a
  publishing pass to two connections in all.
- **A chain's span is the pass interval times its depth**: a depth-6
  chain took 20 minutes for about 21 seconds of associate containers,
  and the same across 52 fields at once.

On SMDC, 2026-10-23, the six other filters of the same simulation, one
dataset and one loop each, all six at once:

| Selection | Epochs | Jobs | Loop start to drained |
|---|---|---|---|
| every pointing, SCA 8, six filters | 3,456 | 12,686, 1,448 of them intakes failed and re-planned | 3 h 21 min for all six, with three code fixes and their redeploys; one filter, interrupted once, 49 min |
| one pointing, all 18 SCAs, six filters | 1,088 more | 3,632 | 1 h 22 min, 9 min of it psf reruns |

- **A psf job** adds one queue wait before a pair's first intake: two
  passes, about four minutes, against an imported PSF.
- **A pass can submit thousands of jobs.** The six loops' second passes
  submitted 3,456 intakes in a minute, and 1,448 of them failed reading
  the database parameters from the parameter store, which throttled
  them; each job's read now backs off for minutes, with botocore's own
  retry setting, and none failed after. `--max-intake` is the lever on
  the burst. Since 2026-12-11 a job reads no parameter as it starts
  ([foundation](foundation), A job on Batch reads no parameter store),
  so this cause of the cap is gone for an image and job definition
  revision made after that date; the caps themselves are unchanged until
  a large run re-derives them.
- **Publishing at depth set the pace** while the loop published (until
  rapid PR 680). About 30 packets a second per loop, one set at a time; a pass of 54 sets of about 205 packets took
  about six minutes, so a chain of 13 or 14 advanced one link each six
  minutes on 54 fields at once, and about two minutes on 17.
- **One failed job stops a loop**: it exits 1,
  a job published with its binding refused counting as failed, and every
  other SCA of that filter waits for the rerun. 72 psf jobs failing at
  once on the CRDS server stopped all six loops for nine minutes.

## Not decided here

- Where the loop runs on a schedule, and at what cadence, once real
  deliveries exist. Today a person starts it under a timeout on a host.
- A chain that advances faster than one link per pass, by passing again
  as soon as chain work ends or by running `associate` and `packet` in
  one Batch job. At GBTDS depth this is the loop's latency.
- An unbounded run's field with fewer than `min_frames` rows still
  waits without a `held` report under `"nframes"`; only a bounded run
  reports it. Under `"coverage"` a field short of coverage is reported
  either way.
- Where the bound goes in general. On the HLWAS simulation each
  filter's bound is the midpoint of its own third and fourth passes at
  the first pointing, a run setting per filter; a survey without passes
  needs another rule. Whether a reference disjoint from its epochs
  costs residuals by its depth or by its disjointness is open too
  ([foundation](foundation), Not decided here).
- Whether a failed job should stop only its own filter and SCA rather
  than the whole loop.
- A reconcile of a Batch job that Batch no longer describes is
  unit-tested only; it has not been seen live.
- The mission's own delivery layout and manifest, once the interface is
  defined; today the source root is a directory of SOC files.
- Lanes or resource profiles dedicated to the loop.
