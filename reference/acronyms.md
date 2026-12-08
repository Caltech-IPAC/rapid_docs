# Acronyms

The acronyms used on this site.

| Acronym | Meaning |
|---|---|
| ASDF | Advanced Scientific Data Format, the format of Roman's WFI data products and of the L2 files the pipeline reads ([ASDF Standard](https://www.asdf-format.org/projects/asdf-standard/en/latest/)) |
| CRDS | Calibration Reference Data System, STScI's service for calibration reference files, the source of the pixel area maps ([HST CRDS](https://hst-crds.stsci.edu/)) |
| DSC | Discrete Source Classifier, Gaia DR3's source classification; its probabilities are in `gaiaMatch` ([Gaia DR3 Apsis III](https://arxiv.org/abs/2206.06710)) |
| ePSF | effective PSF, the PSF as a detector pixel samples it; the pipeline's science PSF is one |
| FITS | Flexible Image Transport System, the format of every image the pipeline writes ([FITS Support Office](https://fits.gsfc.nasa.gov/)) |
| GBTDS | Galactic Bulge Time-Domain Survey, one of Roman's core community surveys ([STScI, Roman surveys and programs](https://www.stsci.edu/roman/surveys-and-programs.html)) |
| HEALPix | Hierarchical Equal Area isoLatitude Pixelation of a sphere; `hp6` and `hp9` are nested HEALPix indexes at orders 6 and 9 ([HEALPix](https://healpix.sourceforge.io/)) |
| HLWAS | High-Latitude Wide-Area Survey, one of Roman's core community surveys ([STScI, Roman surveys and programs](https://www.stsci.edu/roman/surveys-and-programs.html)) |
| ICRS | International Celestial Reference System, the frame of every position in a packet ([USNO](https://aa.usno.navy.mil/faq/ICRS_doc)) |
| IPAC | Infrared Processing and Analysis Center, at Caltech, where RAPID is based ([IPAC](https://www.ipac.caltech.edu/)) |
| L2 | Level 2, the SOC's calibrated image of one exposure on one SCA, the pipeline's input |
| LVS | Local Volume Sample, NED's local-volume galaxy catalog (NED-LVS), matched into `lvsMatches` ([NED](https://ned.ipac.caltech.edu/)) |
| MAST | Barbara A. Mikulski Archive for Space Telescopes ([MAST](https://archive.stsci.edu/)) |
| MJD | Modified Julian Date, the time unit of every `Mjd` field of an alert |
| MPC | Minor Planet Center, of the International Astronomical Union; `ssMatch.designation` is its designation ([MPC](https://data.minorplanetcenter.net/swamo)) |
| NED | NASA/IPAC Extragalactic Database, matched into `nedMatches` ([NED](https://ned.ipac.caltech.edu/)) |
| PIT | Project Infrastructure Team, what RAPID is for the Roman mission |
| RAPID | Roman Alerts Promptly from Image Differencing |
| RuBR-AT | the real/bogus classifier that scores each difference-image detection; its score is `reliability` in an alert |
| RUWE | re-normalised unit weight error, Gaia's astrometric fit quality, in `gaiaMatch.ruwe` ([ESA, Gaia DR2 known issues](https://www.cosmos.esa.int/web/gaia/dr2-known-issues)) |
| SCA | Sensor Chip Assembly, one of the WFI's 18 detectors; `detector` in a packet ([Roman documentation](https://roman-docs.stsci.edu/roman-instruments/the-wide-field-instrument/wfi-characterization-activities/wfi-ground-testing-campaigns)) |
| SFFT | Saccadic Fast Fourier Transform, the image-subtraction method of the published difference image ([Hu et al., arXiv:2109.09334](https://arxiv.org/abs/2109.09334)) |
| SIP | Simple Imaging Polynomial, the FITS convention for image distortion ([FITS registry, SIP](https://fits.gsfc.nasa.gov/registry/sip.html)) |
| SOC | Science Operations Center; STScI is Roman's ([STScI, Roman partners](https://www.stsci.edu/roman/about/partners)) |
| WFI | Wide Field Instrument, Roman's imager ([STScI, Roman](https://www.stsci.edu/roman)) |
| ZOGY | the image-subtraction method of Zackay, Ofek and Gal-Yam (2016), run beside SFFT for comparison |
