# Quickstart

## Installation

1. Download [rapid-rally.tar.gz](https://zenodo.org/records/25083225) which includes:
    - environment and requirements files
    - 2 example notebooks
    - CSV files with information on each dataset
    - truth catalogs for the injected sources
2. Upload the contents of the rapid-rally.tar.gz file to the [Roman Research Nexus](https://roman.science.stsci.edu/) (RRN; recommended). The
   RRN is not required for working with RAPID products but is recommended to give a uniform environment.
3. Start a terminal on the RRN and cd into the directory that you loaded the files to
4. Create a new environment for RAPID work and install the required packages with the following commands:

   ```
   kernel-create rapid environment.yml "RAPID"
   source kernel-activate rapid
   uv pip install -r requirements.txt
   ```
5. Make sure you set the kernel to RAPID for any work you do with RAPID products

## Commissioning Datasets

The RAPID project has processed 3 datasets to enable the community to develop scientific workflows.
These data were taken at different points during commissioning and thus the quality of the data varies within each set. More information can be found on the [Roman Commissioning Datasets](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets).
All RAPID products are available for the following datasets.

### Euclid Deep Field South (High Latitude Time Domain Survey Demonstration; program 1062)

[This program](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/image-mosaics-datasets#ImageMosaicsDatasets-DatasetA–HLTDSTestFieldObservingStrategyDataA) observed the Euclid Deep Field South in 6 filters (F062, F087, F106, F129, F158, and F184) over two epochs (2026-09-29 and 2026-10-11). The first epoch was coadded to generate reference files and difference images were created from the second epoch. Forced photometry is only run on the second epoch. These data were taken before the focus was finalized.

### COSMOS Field (RAPID Processing Test; program 1049)

[This program](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/image-mosaics-datasets#ImageMosaicsDatasets-DatasetG–RAPIDProcessingTestDataG) observed the COSMOS field in two filters (F062 and F158) over three epochs (2026-10-24, 2026-11-12, and 2026-12-08). The first epoch was coadded to generate reference files and difference images, alerts, and forced photometry were generated from the second and third epoch. Each epoch was taken with a different attitude control configuration affecting pointing stability by up to 15 mas in the first epoch.

### Kepler (NGC 6811) Field (programs 1043 and 1087)

[Program 1043](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/deep-imaging-and-spectroscopy-datasets#DeepImagingandSpectroscopyDatasets-DatasetN–IceCharacterizationImagingandSpectroscopyDataN) and [Program 1087](https://roman-docs.stsci.edu/roman-news-hub/roman-commissioning-datasets/image-mosaics-datasets#ImageMosaicsDatasets-Fig-DataE) (Pass 16 on 2026-10-10 only) observed the open cluster NGC 6811. We use only datasets taken after guiding was enabled covering 16 epochs from 2026-09-28 to 2026-12-06 with all filters at most epochs. Reference images were generated from images taken on 2026-09-28 and 2026-09-29.  Difference images, alerts, and forced photometry were generated for all other epochs. We note that this dataset covers observations which deviate significantly from the reference roll angle. Future processing will not limit reference creation to specific date ranges, allowing more of the later epochs to be differenced.

## Working with Early Data Products

We have created CSV tables to help
connect MAST products to our difference images, references, and alert packets.
These data are available on AWS via `s3://roman-rapid-rally`:
```
aws s3 ls --no-sign-request s3://roman-rapid-rally/
```

Each dataset lives in its own prefix:
```
cosmos/                     program 1049
hltds/                      program 1062
kepler/                     programs 1043 and 1087
synthetic/hltds-injected/   program 1062 with synthetic sources added
```
```{Note}
It is recommended that you stream files rather than downloading them and opening them as shown in the
notebooks described below.
```

Two Jupyter notebooks are provided in the [rapid-rally.tar.gz](https://zenodo.org/records/25083225) file linked above. `difference_image_quicklook.ipynb`
demonstrates the workflow for identifying the reference, science, and difference image associated with
a transient of interest and viewing the full frame images and the associated source catalogs using pixel
clarity and matplotlib. `read_alert_packet.ipynb` demonstrates the workflow for identifying an alert
associated with a transient of interest, viewing the alert meta data, and plotting the light curve from detections and forced photometry and the reference, science, and difference cut outs.
