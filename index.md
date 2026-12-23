# RAPID

The Nancy Grace Roman Space Telescope will discover in the infrared a ever-growing menagerie of transient
and variable events with a range of luminosities and timescales.
Roman will be an efficient discovery machine for time domain astronomy.
Roman Alerts Promptly from Image Differencing (RAPID) is a NASA-funded
Project Infrastructure Team for Roman,
based at Caltech/IPAC, that will generate and disseminate low-latency alerts from image differencing
for every part of the sky that Roman observes at least twice. This website describes the technical
aspects of the project. For more general information and to keep up with the latest science results and activities, please see [https://rapid.ipac.caltech.edu](https://rapid.ipac.caltech.edu).

For every part of the sky that Roman images more than once, RAPID will deliver:

**Prompt products** (available as made via Roman Research Nexus and AWS s3):
- Reference and difference image
- Souce catalogs from both the reference anddifference images
- Alert packets and a kafka alert stream incl.source light curve history, catalog crossmatching, and reference, science, and differenceimage cut outs


**Archived products** (periodically delivered to the Mikulski Archive for Space Telescopes):
- Reference products
- Difference products
- Alert products
- Source-matched light curves
- Forced-photometry service



```{toctree}
:hidden:

quickstart
system/index
alerts/index
reference/index
project/index
```

*RAPID project infrastructure team acknowledges NASA support under award
80NSSC24M0020 (program NNH22ZDA001N-ROMAN).*