# Detector footprints and coverage maps

Read from the package `roman_footprint` in the pipeline's repository and
checked against MAST's Roman search on 2026-12-30: 321 exposures of
every program, exposure type and month observed so far, 5,778 detector
rows. The numbers below are from that check.

An exposure of the Wide Field Instrument falls on 18 detectors, and its
footprint is the four corners of each on the sky. A corner is an outer
corner of the detector's 4,088 by 4,088 science pixels. RAPID's code
gives corners in pixel order: (low x, low y), (high x, low y),
(high x, high y), (low x, high y).

## Which footprint to use

Four descriptions of the same detector exist, and they agree to a
fraction of an arcsecond.

| Source | What it is | Use it for |
|---|---|---|
| MAST's polygon, `s_region` in the Roman search, one for each exposure and detector | The detector's aperture placed by the exposure's pointing | An exposure that has been observed. It is on every row, darks included, from the first exposure on. |
| The file's polygon, `meta.wcsinfo.s_region` in an L2 file | The corners of the file's own fitted world coordinates | Work on that file's pixels. On the one exposure compared, it sits 0.19 arcsec from MAST's polygon at the median and 0.24 at most. |
| RAPID's corners, `ra1` to `dec4` on `l2files` and `diffimages` | The corners of the image as the pipeline took it in, from the image's world coordinates | Anything inside the pipeline. |
| `roman_footprint.detector_corners` | The detectors' apertures placed by a pointing | An exposure that has not been observed: a plan, a schedule, a simulation. |

MAST's polygons hold the same four points as the others and do not all
run in one direction, so two footprints are compared as sets of
corners.

## Corners from a pointing

A pointing is a position, an aperture and an angle. The position is
where the aperture's reference point lies on the sky. The aperture is
the exposure's target aperture: the array's centre (`WFI_CEN`) for 252
of the 321 exposures, one detector for 64 and the boresight for 5. The
angle is the position angle of the aperture's Y axis, the SOC's
`pa_aperture`, from which `v3_position_angle` gives the angle of the
telescope's V3 axis that `detector_corners` takes.

With those three, and the exposure's velocity-aberration scale factor,
the corners of every sky exposure begun on or after 2026-10-13 are
within 0.002 arcsec of MAST's polygon (196 exposures). Each of the
following is needed for that:

- The target aperture. Placing the array's centre at the target of an
  exposure aimed with one detector is wrong by up to 22 arcminutes, the
  distance from the centre to the farthest detector.
- The detector's own angle, for a target aperture that is one detector.
  The angle each file carries (`v3yangle`) differs from the geometry's
  by up to 1.2 degrees, which moved corners by 6 to 61 arcsec.
- The scale factor. Left out, corners move by 0.14 arcsec at the median.

Exposures begun before 2026-10-12 were placed with other detector
positions: the same arithmetic gives their corners to 0.5 arcsec at the
median and 2.3 at worst. An exposure
on an internal target, a dark or a lamp flat, has a target position
that can lie 24 arcminutes from where its polygons are; its polygons
say where the telescope pointed.

The detector positions are one file in the package, `apertures.json`:
each detector's corners and each aperture's reference point in the
telescope's frame, written from pysiaf 0.30.0, which carries the SOC's
aperture-file release PRDOPSRSOC-016. The package reads that file and
does not import pysiaf, because pysiaf 0.29.0 carries the detector
positions from before launch and a footprint should not depend on which
of the two an environment holds. The file is temporary: the pipeline's
Python environment pins pysiaf 0.29.0, and once that pin is at 0.30.0
or later the package reads pysiaf and the file goes.

## Coverage maps

A space-time coverage map says, for any position and time, whether that
point was inside a detector while an exposure was open. It is an IVOA
ST-MOC (the MOC 2.0 standard): a list of HEALPix cells, each with the
time ranges in which it was observed. `python -m roman_footprint
coverage` writes one from a table of MAST's search rows such as the
catalogue duty's `exposures.parquet`, taking each exposure's detector
polygons and its start and end.

A map holds the exposures that image the sky, direct images and spectra
(`WFI_IMAGE`, `WFI_SPECTRAL`), and by default both. Darks, flats and
wavefront-sensing frames have polygons too and are left out. A cell is
covered when a detector's polygon touches it, so a map never misses
observed sky, and it overstates each detector by up to one cell at its
edges. Times are written in TCB, as the standard asks, which runs 93.6
seconds ahead of UTC at the end of 2026; a reader that takes times in
UTC, as mocpy does, converts by itself.

A map's cells are HEALPix cells of one order, and its size follows the
order. From the catalogue's table of 2026-12-30, which holds every
exposure to date, the first direct image being of 2026-09-15:

| Exposures | Sky observed | Order 11 (103 arcsec) | Order 12 (51.5 arcsec) | Order 13 (25.8 arcsec) |
|---|---|---|---|---|
| 17,517 direct images | 345.6 square degrees | 6.5 MiB | 18.9 MiB | 85.3 MiB |
| 1,744 spectra | 32.7 square degrees | 0.7 MiB | 2.1 MiB | 7.9 MiB |

Order 12 is the default: a detector is 7.5 arcminutes on a side, nine
cells of that order. Each map of direct images took 50 seconds to
build. The time resolution is 8.4 seconds; a coarser or finer one
changes a map's size by up to 15 per cent. The sky observed is counted
in order 12 cells.

RAPID makes no map on a schedule and publishes none yet.
