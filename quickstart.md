# Quickstart

## Installation
1. Download this zip file which includes:
    - `requirements.txt`
    - 2 example notebooks
    - CSV files with information on each dataset
2. Upload the contents of the zip file to the [Roman Research Nexus](https://roman.science.stsci.edu/) (RRN; recommended). The
RRN is not required for working with RAPID products but is recommended to give a uniform environment.
3. Start a terminal on the RRN and cd into the directory that you loaded the files to
4. Create a new environment for RAPID work and install the required packages:
```
kernel-create rapid environment.yml "RAPID"
source kernel-activate rapid
uv pip install -r requirements.txt
```
5. Make sure you set the kernel to RAPID for any work you do with rapid products
## Commissioning Dataset
The RAPID project has processed 3 datasets to enable the community to develop scientific workflows.
All rapid products are available for the following datasets. We have created CSV tables to help
connect MAST products to our difference images, references, and alert packets.
These data are available on AWS via `s3://roman-rapid-rally`:
```
aws s3 ls --no-sign-request s3://roman-rapid-rally/
```

Each dataset lives in its own directory:
```
cosmos/                     program 1049
hltds/                      program 1062
kepler/                     programs 1043 and 1087
synthetic/hltds-injected/   program 1062 with synthetic sources added
```

### Early Demonstration of High-latitude Time Domain Survey Strategy and Performance (program 1062)
This program observed the Euclid Deep Field South in 6 filters (F062, F087, F106, F129, F158, and F184) over two epochs (2026-09-29 and 2026-10-11). The first epoch was coadded to generate reference files and difference images were created from the second epoch. Forced photometry is only run on the second epoch.
This created

### Cosmos

### Kepler Field

## Working with Early Data Products


### Images and Catalogs

### Alerts
