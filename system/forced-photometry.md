# Forced Photometry

**Status: DRAFT**

Forced photometry is measured at the fixed position of an object on
every science image that covers it, regardless of whether a source was
detected there. It is computed during alert production and is included
in the alert packet (see [Alerts](alerts)).

For each object for which an alert is produced, PSF-fit photometry is
computed at the founding position of the object (see
[Source Detection and Photometry](detection.md#objects)), with the
position held fixed, on every differenced science image from the
previous 30 days whose footprint contains that position, regardless of
the sky tile on which the image is centered. The 30-day window includes
the triggering science image. No measurement is made on an image where
the position is within 12 pixels of the image edge. There is one record
per science image, with two fluxes:

- The flux on the **difference image**, computed with the
  difference-image uncertainty image. This is the change in the object
  relative to the reference image.
- The flux on the **background-subtracted science image**. This is the
  total flux at the position, including the flux in the reference image.
  Its uncertainty is estimated from the local background noise, and not
  from an uncertainty image.

Both fits use the oversampled science-image PSF (see
[Image Differencing](difference.md#the-science-psf)). Note that the
difference-image PSF is the same as the science-image PSF, because SFFT
is run without cross-convolution.

The fluxes are reported in units of nJy, on the flux scale described in
[Source Detection and Photometry](detection.md#flux-scale).

Forced-photometry measurements that were made for earlier alerts of the
same object are reused, and only the science images not already measured
are processed.
