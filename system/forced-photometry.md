# Forced Photometry

**Status: current**

In the current pipeline version, forced photometry for each Object will be available only through alert records.
The RAPID team is also in the planning stages of a community tool that will deliver forced photometry upon request (release date TBD).

## In the alert packet

Forced photometry is measured at the fixed position of an object on
every science image that covers it, regardless of whether a source was
detected there. It is computed during alert production and is included
in the alert packet (see [Alerts](alerts)).

For each object for which an alert is produced, PSF-fit photometry is
computed at the original position of the object (see
[Source Detection and Photometry](detection.md#objects)),
on every differenced science image whose footprint contains that position. There is one record
per science image, with two fluxes:

- The flux on the **difference image**, computed with the
  difference-image uncertainty image. This is the change in the object
  relative to the reference image.
- The flux on the **background-subtracted science image**. This is the
  total flux at the position, including the flux in the reference image.
  Its uncertainty is estimated from the local background noise, and not
  from an uncertainty image.

Both fits use the oversampled science-image PSF (see
[Source Detection and Photometry](detection.md#the-oversampled-psf)).
The fluxes are reported in units of nJy, on the flux scale described in
[Source Detection and Photometry](detection.md#flux-scale).
In version 00.10, forced photometry matches are restricted to a windowof 30 days from the triggering source detection.

## Forced photometry tool

Stay tuned for more details!

