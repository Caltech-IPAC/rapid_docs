# Day one

This page takes a new member of the team from an SMDC login to a merged
pull request and one epoch run on their own SMDC workstation, an EC2
instance. It links the pages that hold each step rather than repeating
them. Three repositories are involved:

| Repository | Holds | Visibility |
|---|---|---|
| [Caltech-IPAC/rapid](https://github.com/Caltech-IPAC/rapid) | the pipeline, on branch `main` | public |
| [Caltech-IPAC/rapid_docs](https://github.com/Caltech-IPAC/rapid_docs) | this site | public |
| `IPAC-SW/rapid_systems` | the SMDC infrastructure, the `rapid` command and the team's access files | private, in the IPAC-SW organization |

## Your SMDC login

RAPID runs in an SMDC AWS account. Sign in to the
[SMDC AWS portal](http://aws.sciencecloud.nasa.gov/) and check that
`smdc-aws-roman-rapid` is listed. If it is not, email
support@smce.nasa.gov.

## The infrastructure checkout

`rapid_systems` is private and lives in a different GitHub organization,
`IPAC-SW`, from the pipeline and this site, which are under
`Caltech-IPAC`. You need membership of `IPAC-SW` before you can clone
it. An owner of that organization adds you.

```sh
git clone git@github.com:IPAC-SW/rapid_systems.git
```

An Operator adds you to the roster, which makes your login and your own
workstation (a Personal EC2 on SMDC). How you connect to it depends on
your group, Operator or User (`rapid_systems`' README, People). A User
follows the pipeline README's
[Connecting from a laptop](https://github.com/Caltech-IPAC/rapid/blob/main/README.md#connecting-from-a-laptop),
which needs no checkout of `rapid_systems`. An Operator uses the `rapid`
command from this checkout (the same README, Using an environment). The
managed Python environment on every RAPID host is
`/opt/rapid/conda/envs/rapid`. The runbook's `$PY` is its `python3`.

## The pipeline checkout

The pipeline's default branch is `main`; `dev` and `commissioning` hold
the pre-rebuild pipeline and are frozen. Clone the default branch:

```sh
git clone git@github.com:Caltech-IPAC/rapid.git
cd rapid
git config core.hooksPath .githooks     # the public-safety check, before your first push
```

A blobless clone downloads the full commit history but fetches the
contents of past versions of a file only when a command needs them, so
it is faster to make:

```sh
git clone --filter=blob:none git@github.com:Caltech-IPAC/rapid.git
```

## One epoch on your workstation

Run this on your workstation, the Personal EC2 described above, not on a
laptop: the image pull below is granted to RAPID hosts through their
instance roles.

The README's
[Getting started](https://github.com/Caltech-IPAC/rapid/blob/main/README.md)
takes one HLWAS epoch through every stage, inside the pipeline image,
against a throwaway PostgreSQL 18. It takes about five minutes and needs
16 GB of memory. It needs two inputs, and the README says how to get
each one:

- **The pipeline image.** From any RAPID host, log in to the account's
  container registry and pull a `rapid-pipeline:<commit>-<base8>` image.
  The fleet's instance roles carry the pull grant (`rapid_systems`
  `stacks/base.yaml`).
- **The Gaia DR3 catalog.** The README gives the query that built the
  team's file. It runs inside the image against the public Gaia archive,
  so it needs no AWS access. The team's copy and its location are on
  [Datasets](../system/datasets.md#hlwas-r00342).

## Your first pull request

[Contributing to the pipeline](https://github.com/Caltech-IPAC/rapid/blob/main/CONTRIBUTING.md)
holds the rule. Branch from `main`, open the pull request to
`main`, and merge once CI is green. A pull request names the page on
this site that it implements or corrects, and a page is corrected before
the code that disagrees with it. One review by a named maintainer will
be required once the team names one; until then, green CI and the
doc-first rule are the gate. Changes to this site follow
[Contributing](contributing).

## A night on Batch

The loop page's [Starting a night](../system/loop.md#starting-a-night)
is the recipe. A night runs against the team's database and the Batch
queue, from a checkout of `main` on a RAPID host. The pipeline repository's
runbook, [`docs/runbook.md`](https://github.com/Caltech-IPAC/rapid/blob/main/docs/runbook.md),
holds the environment, the reference bounds and the checks.

## What needs Project-Admin today

`Project-Admin` is the SMDC role for IAM-scope stacks. A member of the team
is an Operator or a User, and each group's workstations carry its instance
role (`rapid_systems`' README, People). Read from the tips of the three
repositories on 2026-12-30:

| Step | Who can do it today |
|---|---|
| The SMDC login and the `smdc-aws-roman-rapid` account | SMDC support |
| Membership of `IPAC-SW` | an owner of the organization |
| One epoch locally, a pull request, CI | anyone with the two checkouts and a RAPID host |
| Building an image for a merged commit and registering its `rapid-pipeline` job-definition revision | an Operator, on an Operator host: `rapidctl pipeline build <commit>` |
| Submitting a scratch run's jobs to Batch from your workstation | you: the workstation's instance role carries the grant, with no `AWS_PROFILE` set (the runbook's section The environment) |
| Submitting a production run's jobs | an Operator, from an Operator host |
| A dated schema file on the team's database | an Operator, from an Operator host: `rapidctl db apply` |
| The control stack: the deploy role, the guard on the kept stores and the alert topic | `Project-Admin` |

Open, and not promised here:

- **A second `Project-Admin`** is required by the specification
  ([Constraints](../system/specification.md#constraints)), and no one is
  designated yet.
- **The access question** for each member and tier is one of the team's
  [questions for its first week](../system/migration.md#questions-for-the-teams-first-week),
  as is who builds the next image.
