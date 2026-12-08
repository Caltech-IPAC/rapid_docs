# Acronyms

The acronyms in the pipeline's code at `rebuild` commit `ce36bb4a`
(2026-11-30) and on this site. Each expansion is the one its source
spells, and the Source column names where it was read: the code, a page
of this site, or the defining organisation's public page (read
2026-12-01). An acronym whose expansion no source read here states is
given its meaning in the pipeline instead.

| Acronym | Meaning | Source |
|---|---|---|
| ASDF | Advanced Scientific Data Format, the format of Roman's WFI data products and of the L2 files the pipeline reads | [ASDF Standard](https://www.asdf-format.org/projects/asdf-standard/en/latest/) |
| CRDS | Calibration Reference Data System, STScI's service for calibration reference files; the pipeline's jobs read their reference files from its own store of them, by their CRDS names | [HST CRDS](https://hst-crds.stsci.edu/) |
| DSC | Discrete Source Classifier, Gaia DR3's source classification; its probabilities are in `gaiaMatch` | [Gaia DR3 Apsis III](https://arxiv.org/abs/2206.06710) |
| ePSF | effective PSF; the `psf` stage reduces the CRDS ePSF reference to the pipeline's science PSF | [difference](../system/difference) |
| FITS | Flexible Image Transport System, the format of every image the pipeline writes after intake | [FITS Support Office](https://fits.gsfc.nasa.gov/) |
| GBTDS | Galactic Bulge Time-Domain Survey, one of Roman's core community surveys | [STScI, Roman surveys and programs](https://www.stsci.edu/roman/surveys-and-programs.html) |
| HEALPix | Hierarchical Equal Area isoLatitude Pixelation of a sphere; `hp6` and `hp9` are nested HEALPix indexes at orders 6 and 9 | [HEALPix](https://healpix.sourceforge.io/) |
| HLWAS | High-Latitude Wide-Area Survey, one of Roman's core community surveys | [STScI, Roman surveys and programs](https://www.stsci.edu/roman/surveys-and-programs.html) |
| ICRS | International Celestial Reference System, the frame of every position in a packet | [USNO](https://aa.usno.navy.mil/faq/ICRS_doc) |
| IPAC | Infrared Processing and Analysis Center, at Caltech, where RAPID is based | [IPAC](https://www.ipac.caltech.edu/) |
| KONA | the solar-system prediction module the packet stage's solar-system match uses (`rapidpipe.science.alerts.kona`), from propagated Minor Planet Center orbits | code: `[packet]` settings |
| L2 | the SOC's calibrated image of one exposure on one SCA, the `_cal.asdf` file the `intake` stage reads | code: `rapidpipe/stages/intake.py` |
| LVS | Local Volume Sample, NED's local-volume galaxy catalog (NED-LVS), matched into `lvsMatches` | [NED](https://ned.ipac.caltech.edu/) |
| MAST | Barbara A. Mikulski Archive for Space Telescopes | [MAST](https://archive.stsci.edu/) |
| MJD | Modified Julian Date, the time unit of every `Mjd` field | [loop](../system/loop) |
| MPC | Minor Planet Center, of the International Astronomical Union; `ssMatch.designation` is its designation | [MPC](https://data.minorplanetcenter.net/swamo) |
| NED | NASA/IPAC Extragalactic Database, matched into `nedMatches` | [NED](https://ned.ipac.caltech.edu/) |
| PIT | Project Infrastructure Team, what RAPID is for the Roman mission | [home page](../index) |
| RAPID | Roman Alerts Promptly from Image Differencing | [home page](../index) |
| RuBR-AT | the real/bogus classifier that scores each difference-image detection; its score is `reliability` | code: `param_registry.py` |
| RUWE | re-normalised unit weight error, Gaia's astrometric fit quality, in `gaiaMatch.ruwe` | [ESA, Gaia DR2 known issues](https://www.cosmos.esa.int/web/gaia/dr2-known-issues) |
| SCA | Sensor Chip Assembly, one of the WFI's 18 detectors; `detector` in a packet | [Roman documentation](https://roman-docs.stsci.edu/roman-instruments/the-wide-field-instrument/wfi-characterization-activities/wfi-ground-testing-campaigns) |
| SFFT | Saccadic Fast Fourier Transform, the image-subtraction method of the published difference image | [Hu et al., arXiv:2109.09334](https://arxiv.org/abs/2109.09334) |
| SIP | Simple Imaging Polynomial, the FITS convention for image distortion | [FITS registry, SIP](https://fits.gsfc.nasa.gov/registry/sip.html) |
| SMDC | the NASA AWS environment RAPID runs in, reached through the SMDC AWS portal | [day one](../project/day-one) |
| SOC | Science Operations Center; STScI is Roman's | [STScI, Roman partners](https://www.stsci.edu/roman/about/partners) |
| WFI | Wide Field Instrument, Roman's imager | [STScI, Roman](https://www.stsci.edu/roman) |
| ZOGY | the image-subtraction method of Zackay, Ofek and Gal-Yam (2016), run beside SFFT as a diagnostic | [licence audit](../log/2026-11-08-licence-audit) |
