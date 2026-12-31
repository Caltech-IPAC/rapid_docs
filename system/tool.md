# The command-line tool

**Status: current**

`rapidpipe` is the team's single command-line tool, shipped in the
pipeline repository and the image's entrypoint. This page lists the
commands it has on the `main` branch, as `rapidpipe --help` and each
command's `--help` print them; the [foundation](foundation) page's "The
verbs" section says what each does to runs, jobs and bindings, and the
[loop](loop) page covers `loop`. A command not on this page does not
exist. An earlier version of this page described the run model the
foundation replaced (`run start`, `run status`, `run list`, `run promote`,
`check run`, `release cut`, `loop run`, `loop plan` and others); it stays
in this repository's history.

## Commands

| Command | Does |
|---|---|
| `run create [--who] --why [--revision] [--settings FILE] [--overlay FILE] [--set TABLE.key=VALUE ...] --survey --dataset` | Records a run with its body resolved from the three layers and prints its id; `--who` defaults to the login name (`root` is refused as a default), `--revision` to `RAPID_SOURCE_REVISION`, the commit of the code running here, which the image and `scripts/dev.sh` set, and is required where it is unset. The dataset must be registered (`dataset create`): a name `datasets` does not hold exits 64, naming the registered datasets, and records nothing ({ref}`ruling <decision-datasets-table>`) |
| `dataset create --name --description` | Registers a dataset, printing its name. A name already registered exits 1 and changes nothing |
| `dataset list` | Prints every registered dataset (`name`, `description`, `created`) as JSON, ordered by name |
| `run show <id> [--toml FILE]` | Prints one run, its live binding and its jobs as JSON; with `--toml` writes the run's stored settings body to FILE as TOML instead, which `run create --settings FILE` stores as the same body with the same `settings_hash` |
| `run diff RUN [OTHER] [--settings FILE] [--overlay FILE] [--set TABLE.key=VALUE ...]` | Prints one line per settings key on which run RUN's stored body differs from run OTHER's or, without OTHER, from the body `run create` would resolve from the layers given, creating no run: `key: RUN's value -> the other's`, values as JSON, `(absent)` where a body lacks the key. A recipe ([datasets](datasets)) is given as the `--overlay`. Exit 1 when they differ, 0 when not |
| `run stop --run N [--who] --why` | Records the run as stopped and asks Batch to cancel or terminate every job of it that has not ended; from then on `loop`, `job local`, `job submit` and `job run` refuse the run (exit 1), saying who stopped it and why. A stopped run is not started again; a new run takes the work on. Repeat it to ask Batch again |
| `run cleanup --run N [--delete]` | For a stopped run whose every job has ended, lists as JSON the attempt directories under `RAPIDPIPE_OUTPUTS_ROOT` that belong to its jobs and hold no published or official product, with file counts; refuses, naming the job, while a job is not shown to have ended. `--delete` removes the listed files, checking each attempt again as it reaches it, and keeps and names any that was published meanwhile (exit 1) |
| `run account --run N` | Prints the run's account as JSON from the database alone, reading no file, topic or Batch: its jobs by stage and state, the failed and refused ones grouped by the start of their refusal with one example each; what each L2 file its intake jobs wrote became (a difference published, outstanding or failed, a reference epoch, no reference, `no_difference`, `not_yet_planned` while jobs are pending, or `unaccounted`) and what each of its differences' packet set became; its official packet sets sent, held by the gate, inside their send window and unsent past it; under `matches_not_run`, each catalog whose match did not run for a published packet set of the run, with the number of sets and one example job ({ref}`ruling <decision-catalog-matches>`); per stage and `job_metrics` metric, its median beside the median of its dataset's five most recent earlier runs with a published job (named under `compared_with`), numbers only; and the calibration software version and CRDS references its intake jobs recorded, each marked new when none of those runs recorded it. `live` says whether the run holds its dataset's live binding: under a run that is not live, a job published unbound for that reason alone is counted `unbound`, not as a failure. `attention` lists plain reasons a person should look (failed jobs, bindings refused under the live run, sets unsent past their window, unaccounted keys, sets issued without a catalog match), `outstanding` the work not finished (jobs launched or running, sets inside their window). Exit 1 when `attention` names anything, else 2 while anything is outstanding, else 0. The loop prints the same account when it drains ([loop](loop.md#the-runs-account)) |
| `job show <id>` | Prints one job, its recorded inputs and its bindings as JSON |
| `job local --run --stage --scope JSON [--inputs JSON] [--expects JSON]` | Records a job, runs its stage in this process under `RAPIDPIPE_OUTPUTS_ROOT`, publishes it and prints the result |
| `job submit --job-definition D [--job N \| --run --stage --scope JSON [--inputs JSON] [--expects JSON]] [--job-queue Q]` | Records a job (or, with `--job`, takes an existing one's next attempt) and submits one Batch job running `job run --job <id>`; prints the job and Batch job ids |
| `job run --job N` | Runs an existing job's next attempt in this process and publishes it; a published job stops before touching a file |
| `job wait --job N [N ...] [--timeout S] [--interval S]` | Blocks until every named job is published or failed and prints the states |
| `official change --group FILE [--who] --why` | Applies one change group (a JSON list of items, each with `close` and/or `open`) in one transaction and prints its id |
| `official undo <group-id> [--who] --why` | Applies the inverse of a change group and prints the new group's id: the way to take a run's products out of official. It leaves the files, the rows and the run in place, and does not recall a packet already sent. The dataset does not take the run's files in again: the loop plans an intake for a file only when no intake job of the dataset is published for it, whatever the bindings, so `reprocess`, by stem or by selection, or a new dataset name is the way to process them again |
| `reprocess --run N (--stem STEM \| SELECTION) [--skip-intake] (--job-definition D [--job-queue Q] \| --local \| --dry-run) [--timeout S] [--interval S]` | Processes one L2 file of the run's dataset again: an intake, a difference and a packet job, or the difference and packet alone with `--skip-intake`, each recorded once the one before it is published and expecting the binding open on its key then, on Batch or here with `--local`; `--dry-run` prints the jobs and records none. Prints the jobs with their states, groups and refusals as JSON. The file must have an official `l2files` row read from `STEM` (exit 64 otherwise); a failed job or a binding refused under the live run stops the chain (exit 1), as does a job of the run already pending on the file or its key; a Batch job not ended within `--timeout` seconds (default 7000 per job) exits 2 and is left running. Under a run that is not live every job is an unbound candidate for a change group ({ref}`ruling <decision-reprocess-verb>`). SELECTION is the `loop`'s terms (`--filters`, `--scas`, `--pointings`, `--passes`, `--exposures`, `--programs`, `--stems`, `--mjd` or `--dates`, at least one not `all`; not with `--stem`), each bounding the official L2 rows of the dataset by the file its intake read: every admitted file goes through the same chain, stage by stage (every intake, then every difference, then every packet), each stage in chunks of at most the run's `[batch] max_submissions_per_pass` and differences of at most its `max_differences_in_flight`, each chunk waited for before the next, `--timeout` per chunk. A file whose job fails or is refused stops alone, and a file a job of the run is pending on is not started. `--dry-run` prints the count and the files' stems and keys. Prints each file's chain and outcome; exit 0 when every file completed, 1 when one failed, was refused or was not started, 2 when the rest completed and one had a job not ended, 64 when the selection admits no official row ({ref}`ruling <decision-reprocess-selection>`) |
| `publish --run N [--settings FILE]` | Produces every official packet set of the run not yet stamped to the Kafka topic, stamping each once acknowledged; prints the counts |
| `publish --dataset NAME --topic TOPIC [--settings FILE]` | Copies every official packet set of the dataset, of whichever run and sent before or not, to the named topic on the same cluster; the gate holds what it holds for a run's send; stamps nothing and records nothing, so a second copy sends every set again |
| `loop --run [--filters] [--scas] [--pointings] [--passes] [--exposures] [--programs] [--stems] [--mjd LO-HI \| --dates LO..HI] (--job-definition D [--job-queue Q] \| --local \| --dry-run) [--stage NAME] [--max-intake N] [--interval S] [--once]` | Admits what is new under the run's `[intake] source_root` for the selection and submits every ready job one stage forward on Batch, one summary line per pass, until a pass finds nothing new, pending or to submit; `--local` runs each job here instead, `--dry-run` prints the pass's plan and does nothing, `--stage` keeps one stage's. Sent SIGUSR1 it drains on request: it submits nothing more but the packets of the differences already submitted and exits 2 ([loop](loop.md#draining-on-request)). Every selection term is `all` when left out, and its help says whether it bounds the files taken in, the official rows, or both; a first pass that admits nothing exits 64 naming the term that admits no file. `--job-definition` stays required for Batch: a definition names its image by digest and one image is registered under several, so the tool cannot choose it from the run ([loop](loop)). Name it by a numbered revision, `rapid-pipeline:R`: a bare name is Batch's newest revision when the job is submitted, which a release registered meanwhile changes |
| `vpo run DUTY [--dry]` | Makes one pass of a duty of regular operations and prints its line of JSON; `--dry` says what the pass would do and changes nothing. `vpo status` lists the duties, `vpo show DUTY` describes one, and `vpo pause` and `vpo resume` stop and restart one without touching the others; `rapidpipe vpo --help` lists the rest |
| `vpo scope add NAME --mark process\|hold [conditions] --why [--before ENTRY] [--dry]`, `vpo scope end NAME --why [--dry]`, `vpo scope show [--all]` | Adds, ends and lists the entries of the scope record, which say which delivered L2 files an environment fetches and processes ([datasets](datasets), Flight data). `--dry` prints what the change would do and records nothing. A change takes effect at each duty's next pass. The conditions and the procedure for adding a field are in the pipeline repository's `docs/runbook.md` |
| `exposure id --dataset D --name N` | Prints the `expid` the dataset holds for the exposure's name (the stem without its detector and file-kind suffix), assigning one when it has none: what the loop does for every file it takes in, for a hand-run `intake` or an `import` of an epoch ([exposure id](exposure-id)) |

The stages the loop submits (`psf`, `intake`, `reference`, `difference`,
`packet`) and `import`, which a person runs by hand before the loop, are
reached through `job local`, `job submit` and `job run`. The older
contract's `stage` and `selftest` commands were retired on 2026-10-25
(rapid PR 464).

## What the tool does not have

There is no command that lists runs or jobs, watches a run or cancels
one job. To look: `run show`, `job show`, the loop's per-pass line, the
pipeline repository's `scripts/check.py` (any check of a run, on request) and `scripts/inspect_run.py`,
and the named queries in `database/queries.sql`. To end every job of a
run, `run stop`; to cancel one Batch job: `aws batch terminate-job`.

There is no command that deletes rows, and nothing deletes a run.
Deletion is by dataset, an administrator's deliberate act by hand (Ben,
2026-12-09), with the pipeline repository's `scripts/delete_dataset.py`:
`--dataset NAME` lists the dataset's runs, its rows per table, the
child tables it would drop or clear and its runs' output prefixes, and
changes nothing; it reads with any login, the pipeline's included, and
refuses when a row of another dataset names one of the dataset's rows.
The removal runs as the schema's owner, who logs in only on the database
host, so on the estate it takes two steps: `--dataset NAME --sql FILE
--confirm NAME` writes the whole removal as one SQL transaction, and
`bin/rapidctl db apply rapid FILE` in a rapid_systems checkout runs it
there as `postgres`, as it runs a dated schema file. The file first locks
the dataset's rows and stops, removing nothing, if the dataset has
changed since the plan (other runs, another number of jobs, a job not
yet ended) or if a row of another dataset now names one of its rows or
shares a child it would drop. `--dataset NAME --execute --confirm NAME`
runs the same statements on its own connection, for a login that is the
owner's (the tests' database). Either prints the prefixes for the
administrator to delete by hand ([foundation](foundation), the open
design gaps).

## Exit codes

Every `rapidpipe` process uses `rapidpipe/exitcodes.py` (`ExitCode`);
the [stage contract](stage-contract) page lists what `job run` returns.

| Code | Meaning |
|---|---|
| 0 | Success; also a job published unbound only because its run is not live, the refusal on its row and on standard error |
| 1 | A refused change group or a job published with its binding refused; `job wait` when a job failed or was published with its binding refused, unless only because its run is not live; `run account` when its `attention` names a reason; `run diff` when the two bodies differ; `loop`, `--once` included, when a job of the run failed or was published with its binding refused (a status 0 reference among them) |
| 2 | `job wait`'s `--timeout` passed first; `run account` with nothing under `attention` and work outstanding (ask again later); `loop` drained on request (SIGUSR1) with no failed or refused job, its selection unfinished |
| 64 | Usage: every argparse parse failure (help exits 0), a missing run, job or group (the foundation's `NotFound`, no other lookup error), an unreadable file, `RAPIDPIPE_OUTPUTS_ROOT` unset, a database configuration error, and `loop` when its first pass finds no stem of the selection under the source root |
| 65 | A declared input rejected by the stage reading it: difference, reference or import (`CommandExit: <reason>` on the row) |
| 70 | An unexpected error, logged with its traceback: a stage's own `KeyError` or `IndexError`, a missing dependency, a failed product write; a failed external tool (`ToolFailed`) |
| 75 | A transient failure: the database unavailable or failing mid-query, a storage or AWS call throttled, timed out or unreachable; Batch retries it |

A failed job's row records the same code its process exits with.

A reference whose frames do not cover enough of its field (under
`[reference.selection] selection_type = "coverage"`, the flight
overlay's) is recorded `failed` with 65 and the refusal
`CommandExit: estimated coverage <f> < <minimum>` or `measured coverage`,
and the loop then exits 1. That rejection is expected, and is told from a
fault by the row's reason; any other failed job of the run keeps its own
code and reason.

## Where it runs

On a fleet host or a workstation, with the image's environment or a
checkout on `PYTHONPATH`. It reads:

- `RAPIDPIPE_OUTPUTS_ROOT`: the `file://` or `s3://` root every job's
  prefix is under (`job local`, `job run`, `job submit`, `loop`);
- `RAPIDPIPE_BATCH_JOB_QUEUE`: the Batch job queue when `--job-queue` is
  not given; the job definition is always `--job-definition`, by a
  numbered revision. `aws batch describe-job-definitions --job-definitions
  rapid-pipeline:R --query 'jobDefinitions[0].containerProperties.image'
  --output text` prints that revision's image, `…@sha256:<digest>`, and
  that digest is what the systems repository's
  `rapidctl pipeline promote` takes, so the build promoted is the build tested;
- `RAPIDPIPE_BATCH_JOB_NAME_PREFIX`: the Batch job name's prefix
  (default `rapid`);
- the database: the `PG*` variables when set, else `RAPID_DB_SECRET_ID`
  for the credential, else the SSM parameter tree `RAPID_PARAMETER_PATH`
  names (`rapidpipe/db/connection.py`); a job on Batch has the first two
  from its job definition and reads no parameter;
- `RAPIDPIPE_REFERENCES_BUCKET` and `RAPIDPIPE_MODEL_BUCKET`: the
  deployment's buckets for the reference store and the real-bogus model,
  set by the job definition; elsewhere the parameters the settings name
  are read ([foundation](foundation), A job on Batch reads no parameter
  store);
- `RAPIDPIPE_LOG_LEVEL`, which overrides the log level.

A production run is a scratch run with two of these changed and nothing
added. `RAPIDPIPE_OUTPUTS_ROOT` is `s3://roman-rapid-products/rapidpipe`:
the production job role writes under that root and nowhere else, so a
production run left on a scratch root fails at its first job's upload.
`--job-definition` is `rapid-pipeline-production:P`, by its number, `P`
the revision `aws batch describe-job-definitions --job-definition-name
rapid-pipeline-production --status ACTIVE` prints. No model override is
needed: a job is given the real-bogus model's bucket by its job
definition (`RAPIDPIPE_MODEL_BUCKET`, the value of the parameter
`/rapid/pipeline/s3/inputs-bucket`), so a production run sets no
`difference.rubrat.model_prefix`. Production moves only by
`rapidctl pipeline promote sha256:<digest>` of a build a scratch run has
checked, which any Operator runs from an Operator host
({ref}`ruling <decision-operators-promote>`).
