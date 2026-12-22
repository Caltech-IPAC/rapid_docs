"""Write reference/columns.md from rapid's database/schema.sql and the meanings below.

Each column's name and type come from ``database/schema.sql`` at a rapid
commit, parsed by that checkout's ``scripts/schema_diagram.py``; its meaning
comes from ``GROUPS`` below, which must name every column of every table and
no other, or the script exits without writing. Rerun it after a schema
change, adding a meaning for each new column:

    python scripts/columns_page.py ~/git/rapid origin/main

The commit's abbreviated hash is written into the page.
"""

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("rapid", type=Path, help="a rapid checkout")
parser.add_argument("commit", help="the rapid commit to read schema.sql at, such as origin/main")
parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "reference" / "columns.md",
                    help="the page to write (default: reference/columns.md)")
args = parser.parse_args()


def git(*argv):
    """One git command's output in the rapid checkout.

    Parameters
    ----------
    *argv : str
        The git arguments.

    Returns
    -------
    str
        Its standard output.
    """
    return subprocess.run(["git", "-C", str(args.rapid), *argv], check=True,
                          capture_output=True, text=True).stdout


COMMIT = git("rev-parse", "--short=8", args.commit).strip()
sys.path.insert(0, str(args.rapid))                     # schema_diagram imports rapidpipe.exitcodes
spec = importlib.util.spec_from_file_location("sd", args.rapid / "scripts" / "schema_diagram.py")
sd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd)
TABLES = sd.parse(git("show", f"{COMMIT}:database/schema.sql"))

CORNERS = {
    "ra0": "right ascension of the centre [deg]",
    "dec0": "declination of the centre [deg]",
    "ra1": "right ascension of corner 1 [deg]", "dec1": "declination of corner 1 [deg]",
    "ra2": "right ascension of corner 2 [deg]", "dec2": "declination of corner 2 [deg]",
    "ra3": "right ascension of corner 3 [deg]", "dec3": "declination of corner 3 [deg]",
    "ra4": "right ascension of corner 4 [deg]", "dec4": "declination of corner 4 [deg]",
}
SKY = {
    "field": "the Roman tessellation field (sky tile) of the centre ([Sky tiling](tiling))",
    "hp6": "level-6 nested HEALPix index of the centre",
    "hp9": "level-9 nested HEALPix index of the centre",
}
KEY = {
    "job": "the job that wrote the row",
    "dataset": "the dataset; part of every scientific key",
    "expid": "the exposure id, from `exposure_ids`",
    "sca": "the detector, SCA 1 to 18",
    "fid": "the filter id (`filters`)",
}

GROUPS = [
    ("Static tables", "Filled when the schema is created.", {
        "filters": ("The eight WFI imaging filters.", {
            "fid": "filter id, 1 to 8 (FITS keyword `FILTERID`)",
            "filter": "filter name, such as `F184` or `W146` (FITS keyword `FILTER`)",
        }),
        "scas": ("The 18 detectors.", {"sca": "SCA number, 1 to 18"}),
        "surveys": ("Roman programs, one row each; the simulations have negative ids.", {
            "program_id": "Roman program number; negative for a simulation",
            "program_title": "program title, from STScI's program pages",
            "category": "program category: CCS, GAS, GI, CAL, COM, ENG, ..., or SIM for a simulation",
            "created": "when the row was inserted",
        }),
        "fields": ("The Roman sky tessellation, one row per field (sky tile).", {
            "field": "the field's index in the Roman tessellation",
            "hp6": "level-6 nested HEALPix index of the field's centre",
            "hp9": "level-9 nested HEALPix index of the field's centre",
            "ra1": "lower-left corner, right ascension [deg]", "dec1": "lower-left corner, declination [deg]",
            "ra2": "lower-right corner, right ascension [deg]", "dec2": "lower-right corner, declination [deg]",
            "ra3": "upper-right corner, right ascension [deg]", "dec3": "upper-right corner, declination [deg]",
            "ra4": "upper-left corner, right ascension [deg]", "dec4": "upper-left corner, declination [deg]",
            "ra0": "centre, right ascension [deg]", "dec0": "centre, declination [deg]",
        }),
    }),
    ("Bookkeeping", "Who ran what, under which settings, and which job's rows are official.", {
        "datasets": ("The datasets, registered by `rapidpipe dataset create` before their first run.", {
            "name": "the dataset's name, carried in every scientific key",
            "description": "what the dataset is",
            "created": "when it was registered",
        }),
        "runs": ("A run: settings someone launched for a reason, for one survey and dataset.", {
            "id": "the run's id",
            "who": "who created it",
            "created": "when it was created",
            "why": "why it was created",
            "revision": "the code revision it was created from",
            "settings": "the full settings body, resolved from the base, the overlay or recipe and the `--set`s",
            "layers": "the settings body's hash and the layers it was resolved from; null on earlier runs",
            "survey": "the survey it was run for",
            "dataset": "its dataset (`datasets.name`)",
            "stopped": "when `rapidpipe run stop` closed it to further jobs; null while it takes them",
            "stopped_by": "who stopped it",
            "stopped_why": "why it was stopped",
        }),
        "jobs": ("A job: one execution of one stage under a run.", {
            "id": "the job's id, which every row it publishes carries as `job`",
            "run": "its run (`runs.id`)",
            "stage": "the stage it runs: `import`, `intake`, `psf`, `reference`, `difference` or `packet`",
            "scope": "what it works on, such as the scientific key of its output",
            "state": "`launched`, `running`, `published` or `failed`",
            "image_digest": "the digest of the container image it ran in; null for a local checkout",
            "instance_type": "the EC2 instance type it ran on; null when unknown",
            "settings_hash": "the hash of the settings body it ran under",
            "published_attempt": "the attempt whose output was published; set exactly when `state` is `published`",
            "manifest": "the published attempt's manifest: its outputs, reads and metrics",
            "refusal": "why the automatic binding was refused, why Batch ended it unrecorded, or why the stage failed",
            "launched": "when it was recorded",
            "started": "when it started",
            "ended": "when it ended",
            "exit_code": "the stage's exit code (0 success, 64 usage, 65 bad input, 70 error, 75 retryable)",
            "kafka_published_at": "a packet job: when every packet of its set was acknowledged by the Kafka topic",
            "kafka_partition": "the partition the acknowledgements named",
            "kafka_first_offset": "the first offset they gave; other sets' messages may interleave",
            "kafka_last_offset": "the last offset they gave",
            "batch_job_id": "the AWS Batch job of its latest submission; null for a local job",
            "attempts": "one entry per Batch submission, keyed by Batch job id",
        }),
        "official": ("The official bindings. A product binding says which job's rows are official for a "
                     "product and scientific key; a live binding says which run is live for a survey and "
                     "dataset. A row is never changed except to close it; each change is attributed.", {
            "id": "the binding's id",
            "product": "a product binding: the product, such as `l2files` or `diffimages`",
            "key": "a product binding: the scientific key, a JSON object of column names and values",
            "job": "a product binding: the job whose rows are official",
            "run": "a live binding: the live run",
            "survey": "a live binding: its survey",
            "dataset": "a live binding: its dataset",
            "opened_group": "the change group that opened the binding",
            "opened_by": "who opened it",
            "opened_at": "when it was opened",
            "opened_why": "why it was opened",
            "closed_group": "the change group that closed it; null while it is open",
            "closed_by": "who closed it",
            "closed_at": "when it was closed",
            "closed_why": "why it was closed",
        }),
        "job_inputs": ("A job's inputs, chosen at launch or recorded from its manifest's reads, and "
                       "the bindings it expects to replace.", {
            "job": "the job",
            "kind": "`input`, a set the job reads, or `expects`, the open binding it expects to replace",
            "product": "the product read or expected",
            "key": "its scientific key",
            "source_job": "`input`: the job whose rows were read",
            "binding": "`expects`: the open binding (`official.id`) it expects to replace; null for none",
        }),
        "exposure_ids": ("The integer id handed out for each exposure's name within a dataset. "
                         "Never changed or deleted, so a name keeps its id across runs.", {
            "expid": "the exposure id; unique within a dataset",
            "dataset": "the dataset",
            "name": "the producer's own name for the exposure",
            "created": "when the id was handed out",
        }),
        "job_fields": ("The fields under which each job's rows of the field-split tables were filed, "
                       "so a reader finds a job's child tables without reading a parent.", {
            "job": "the job",
            "parent": "the table: `objects`, `memberships`, `packets`, `forced`, `xobjects` or `xmemberships`",
            "field": "a field its rows of that table were filed under",
        }),
    }),
    ("Images", "One row per image, with its quality record. See also [Quality columns and InfoBits](quality).", {
        "exposures": ("One row per exposure, written by intake.", {
            **{k: KEY[k] for k in ("job", "dataset", "expid")},
            "dateobs": "exposure start, UTC (`DATE-OBS`)",
            "exptime": "exposure time [s] (`EXPTIME`)",
            "program_id": "the Roman program: the file's `PROGRAM`, or the dataset's `[intake] program_id`",
            "execution_plan": "execution plan number (`EXECPLAN`); null when the source has none",
            "pass": "pass number (`PASS`)",
            "segment": "segment number (`SEGMENT`)",
            "observation": "observation number (`OBSERVTN`)",
            "visit": "visit number (`VISIT`)",
            "exposure": "exposure number (`EXPOSURE`)",
            "visit_id": "visit identifier (`VISIT_ID`)",
            "observation_id": "observation identifier (`OBS_ID`)",
        }),
        "l2files": ("One row per L2 image (exposure and SCA), written by intake.", {
            "rid": "the L2 image's id",
            **{k: KEY[k] for k in ("job", "dataset", "expid", "sca", "fid")},
            **SKY,
            "dateobs": "exposure start, UTC (`DATE-OBS`)",
            "mjdobs": "exposure start, MJD (`MJD-OBS`)",
            "exptime": "exposure time [s] (`EXPTIME`)",
            "infobits": "always 0: no bit is defined for an L2 image",
            "filename": "the intake product: the gzipped FITS file's location",
            "checksum": "MD5 of the gzipped FITS file",
            "status": "1 when intake converted the file",
            "crval1": "WCS reference right ascension [deg] (`CRVAL1`)",
            "crval2": "WCS reference declination [deg] (`CRVAL2`)",
            "crpix1": "WCS reference pixel, x (`CRPIX1`)",
            "crpix2": "WCS reference pixel, y (`CRPIX2`)",
            "cd11": "WCS matrix element (`CD1_1`) [deg/pixel]",
            "cd12": "WCS matrix element (`CD1_2`) [deg/pixel]",
            "cd21": "WCS matrix element (`CD2_1`) [deg/pixel]",
            "cd22": "WCS matrix element (`CD2_2`) [deg/pixel]",
            "ra": "the target's right ascension [deg] (`TARGRA`)",
            "dec": "the target's declination [deg] (`TARGDEC`)",
            "zptmag": "AB zero point [mag] (`ZPTMAG`), for the image in DN/s: divide the DN pixels by `exptime` first",
            "limmag": "5σ limiting magnitude [AB mag]",
            "overlapfields": "the fields the image overlaps",
            **CORNERS,
            "created": "when the row was inserted",
            "pixel_area_map": "the CRDS name of the image's pixel area map (`PAMREF`); null when none",
            "mjdmid": "exposure mid-time, MJD (`MJD-AVG`); null on rows stored before the column",
            "gain_eff": "effective gain [e-/DN] derived from the L2 file's own error arrays (`GAINEFF`); null when they are missing",
            "read_noise_eff": "effective readout noise [e-] derived the same way (`RDNOIEFF`); null when not derivable",
        }),
        "refimages": ("One row per reference image (field and filter), written by the reference job.", {
            "rfid": "the reference image's id",
            **{k: KEY[k] for k in ("job", "dataset")},
            "field": "the reference's field",
            "fid": KEY["fid"],
            "filename": "the mosaic's location",
            "checksum": "MD5 of the mosaic file",
            "status": "1, or 0 when a fatal InfoBit is set; a status 0 reference is not differenced against",
            "infobits": "the reference's InfoBits ([Quality columns and InfoBits](quality))",
            "nframes": "L2 images in the stack",
            "cov5percent": "coverage-depth metric: the summed coverage, each pixel's capped at 5, as a percentage of 5 on every pixel",
            "created": "when the row was inserted",
        }),
        "refimimages": ("The L2 images each reference was built from, one row each.", {
            "job": "the reference's job",
            "rfid": "the reference (`refimages.rfid`)",
            "rid": "an L2 image it was built from (`l2files.rid`)",
        }),
        "refimcatalogs": ("A reference's mosaic catalogs, one row per catalog.", {
            "rfcatid": "the catalog's id",
            "job": "the reference's job",
            "rfid": "the reference (`refimages.rfid`)",
            "cattype": "the catalog type: 1 is the mosaic's SExtractor catalog",
            "filename": "the catalog file's location",
            "checksum": "MD5 of the catalog file",
        }),
        "refimmeta": ("A reference's quality measurements, one row per reference.", None),
        "psfs": ("One row per PSF: a science PSF per filter and SCA, or a reference PSF of an imported set.", {
            "psfid": "the PSF's id",
            **{k: KEY[k] for k in ("job", "dataset", "fid", "sca")},
            "kind": "`science`, a science image's PSF, or `reference`, a reference's",
            "psf_set": "the imported set a reference PSF belongs to; null for a science PSF",
            "filename": "the PSF file's location",
            "checksum": "MD5 of the PSF file",
            "status": "1 when the PSF was made",
            "created": "when the row was inserted",
        }),
        "diffimages": ("One row per difference image (SFFT's positive difference), written by the difference job.", {
            "pid": "the difference image's id",
            **{k: KEY[k] for k in ("job", "dataset", "expid", "sca", "fid")},
            "rid": "the L2 image it differenced (`l2files.rid`)",
            "rfid": "the reference it used (`refimages.rfid`)",
            "field": "the field of its centre",
            "jd": "Julian date of the exposure start",
            **CORNERS,
            "infobitssci": "the difference's InfoBits, its grade ([Quality columns and InfoBits](quality))",
            "infobitsref": "the InfoBits of the reference it was made against",
            "filename": "the difference image's location",
            "checksum": "MD5 of the difference image file",
            "status": "1 when the difference job finished",
            "created": "when the row was inserted",
        }),
        "diffimmeta": ("A difference image's measurements, with the numbers its InfoBits are set from, "
                       "one row per difference.", None),
    }),
    ("Catalogs", "Detections on the difference images and the objects they are associated into. "
                 "Fluxes are instrumental, in DN/s. `sources` and `xsources` keep their rows in child "
                 "tables, one per UT observation date and SCA (`sources_<yyyymmdd>_<sca>`); `objects`, "
                 "`memberships`, `xobjects` and `xmemberships` in one per field (`objects_<field>`). "
                 "The parent tables hold no rows.", {
        "sources": ("The PhotUtils PSF-fit detections on SFFT's positive and negative difference "
                    "images. The packet stage does not read it: the alerts are made from `xsources` "
                    "(rapid_docs decision-packets-from-xsources).", {
            "job": "the source set's job (the difference job)",
            "sid": "the source's id within its set",
            **{k: KEY[k] for k in ("dataset", "expid", "sca", "fid")},
            "pid": "the difference image it was found on (`diffimages.pid`)",
            "id": "its id in the PhotUtils catalog",
            "isdiffpos": "true: found on the positive difference; false: on the negative",
            "field": "the field of its position",
            "hp6": "level-6 nested HEALPix index of its position",
            "hp9": "level-9 nested HEALPix index of its position",
            "mjdobs": "exposure start of its image, MJD",
            "ra": "right ascension [deg]",
            "dec": "declination [deg]",
            "xfit": "the PSF fit's x [pixels, zero-based]",
            "yfit": "the PSF fit's y [pixels, zero-based]",
            "xerr": "uncertainty of `xfit` [pixels]",
            "yerr": "uncertainty of `yfit` [pixels]",
            "fluxfit": "the PSF fit's flux [DN/s]",
            "fluxerr": "uncertainty of `fluxfit` [DN/s]",
            "flags": "PhotUtils' fit flags (bits to 2048), and 16384 for a source in a bright reference "
                     "source's footprint, which is informational",
            "qfit": "PhotUtils' quality-of-fit metric",
            "cfit": "PhotUtils' fit quality at the central pixel",
            "redchi": "reduced χ² of the fit",
            "npixfit": "pixels used in the fit",
            "sharpness": "DAOStarFinder sharpness",
            "roundness1": "DAOStarFinder roundness from symmetry",
            "roundness2": "DAOStarFinder roundness from marginal fits",
            "peak": "peak pixel value [DN/s]",
            "sumrat": "sum(p) / sum(|p|) over a 5 × 5 stamp after a 64 px local background: near 1 for a point source, near 0 for noise or a dipole; null where unmeasurable",
            "nneg": "the stamp's finite pixels below 0",
            "nbad": "the stamp's non-finite pixels",
            "rb": "RuBR-AT real/bogus score; null when not computed",
            "rblabel": "RuBR-AT label: 1 real, 0 bogus, -1 not scored; null when not computed",
        }),
        "xsources": ("The SExtractor detections on SFFT's positive and negative difference images that "
                     "pass the 2 px edge cut and the prefilter: the detections alerts are made from.", {
            "job": "the source set's job (the difference job)",
            "xsid": "the xsource's id within its set",
            **{k: KEY[k] for k in ("dataset", "expid", "sca", "fid")},
            "pid": "the difference image it was found on (`diffimages.pid`)",
            "num": "its `NUMBER` in its SExtractor catalog (one catalog per sign)",
            "isdiffpos": "true: the positive catalog; false: the negative",
            "ra": "right ascension [deg] (`ALPHAWIN_J2000`)",
            "dec": "declination [deg] (`DELTAWIN_J2000`)",
            "x": "x [pixels, one-based] (`XWIN_IMAGE`)",
            "y": "y [pixels, one-based] (`YWIN_IMAGE`)",
            "fluxap": "flux in the 2 px diameter aperture [DN/s] (`FLUX_APER`)",
            "fluxap1": "flux in the 3 px aperture [DN/s] (`FLUX_APER_1`)",
            "fluxap2": "flux in the 4 px aperture [DN/s]",
            "fluxap3": "flux in the 6 px aperture [DN/s]",
            "fluxap4": "flux in the 10 px aperture [DN/s]",
            "fluxap5": "flux in the 14 px aperture [DN/s]",
            "fluxerrap": "uncertainty of `fluxap` [DN/s] (`FLUXERR_APER`)",
            "fluxerrap1": "uncertainty of `fluxap1` [DN/s]",
            "fluxerrap2": "uncertainty of `fluxap2` [DN/s]",
            "fluxerrap3": "uncertainty of `fluxap3` [DN/s]",
            "fluxerrap4": "uncertainty of `fluxap4` [DN/s]",
            "fluxerrap5": "uncertainty of `fluxap5` [DN/s]",
            "awinimage": "windowed semi-major axis [pixels] (`AWIN_IMAGE`)",
            "bwinimage": "windowed semi-minor axis [pixels] (`BWIN_IMAGE`)",
            "fwhmimage": "FWHM [pixels] (`FWHM_IMAGE`)",
            "classstar": "star/galaxy classifier, 1 star-like (`CLASS_STAR`)",
            "flags": "SExtractor's `FLAGS`",
            "field": "the field of its position",
            "hp6": "level-6 nested HEALPix index of its position",
            "hp9": "level-9 nested HEALPix index of its position",
            "mjdobs": "exposure start of its image, MJD",
            "rb": "RuBR-AT real/bogus score; null when not computed",
            "nneg": "finite pixels below 0 in a 5 × 5 stamp after a 64 px local background",
            "nbad": "non-finite pixels in the same stamp",
            "sumrat": "sum(p) / sum(|p|) over the same stamp: near 1 for a point source, near 0 for noise or a dipole",
            "sharpness": "DAOStarFinder sharpness at the nearest peak",
            "roundness1": "DAOStarFinder roundness from symmetry",
            "roundness2": "DAOStarFinder roundness from marginal fits",
            "fluxfit": "a PSF fit's flux [DN/s]; null where not fitted",
            "snrfit": "the PSF fit's S/N",
            "redchi": "the PSF fit's reduced χ²",
            "npixfit": "pixels used in the PSF fit",
            "flagsfit": "the PSF fit's PhotUtils flags",
            "cfit": "the PSF fit's quality at the central pixel",
            "rblabel": "RuBR-AT label: 1 real, 0 bogus, -1 not scored",
            "errx2win": "variance of the windowed x position [pixel²] (`ERRX2WIN_IMAGE`)",
            "erry2win": "variance of the windowed y position [pixel²] (`ERRY2WIN_IMAGE`)",
            "errxywin": "covariance of the windowed position [pixel²] (`ERRXYWIN_IMAGE`)",
            "errawinworld": "position error ellipse, semi-major axis [deg] (`ERRAWIN_WORLD`)",
            "errbwinworld": "position error ellipse, semi-minor axis [deg] (`ERRBWIN_WORLD`)",
            "errthetawinworld": "position error ellipse, angle from the RA axis [deg] (`ERRTHETAWIN_WORLD`)",
            "x2win": "windowed second moment in x [pixel²] (`X2WIN_IMAGE`)",
            "y2win": "windowed second moment in y [pixel²] (`Y2WIN_IMAGE`)",
            "xywin": "windowed cross moment [pixel²] (`XYWIN_IMAGE`)",
            "xfit": "the PSF fit's x [pixels, zero-based]; null where not fitted",
            "yfit": "the PSF fit's y [pixels, zero-based]",
        }),
        "objects": ("The object catalog of `sources`: each object founded by the difference job whose "
                    "unmatched source it was. Its id is a hash of that position. Not read by the packet stage.", {
            "job": "the difference job that founded it",
            "aid": "the object's id",
            "dataset": KEY["dataset"],
            "field": "the field of its founding position",
            "ra0": "founding position, right ascension [deg]: the origin of its members' offsets",
            "dec0": "founding position, declination [deg]",
        }),
        "memberships": ("Each source of a difference job in each object it matched.", {
            "job": "the difference job",
            "object_job": "the object's founding job",
            "aid": "the object (`objects.aid`)",
            "field": "the object's field",
            "source_job": "the source set's job (the same difference job)",
            "sid": "the source (`sources.sid`)",
            "dra": "the source's offset from the object's founding position in RA [deg], wrapped into [-180, 180)",
            "ddec": "the offset in declination [deg]",
            "flux": "the source's `fluxfit` [DN/s]",
        }),
        "xobjects": ("The object catalog of `xsources`, made as `objects` is.", {
            "job": "the difference job that founded it",
            "xaid": "the xobject's id",
            "dataset": KEY["dataset"],
            "field": "the field of its founding position",
            "ra0": "founding position, right ascension [deg]: the origin of its members' offsets",
            "dec0": "founding position, declination [deg]",
            "flux0": "the founding xsource's `fluxap` [DN/s]",
        }),
        "xmemberships": ("Each xsource of a difference job in each xobject it matched.", {
            "job": "the difference job",
            "object_job": "the xobject's founding job",
            "xaid": "the xobject (`xobjects.xaid`)",
            "field": "the xobject's field",
            "source_job": "the source set's job, whose xsources these are",
            "xsid": "the xsource (`xsources.xsid`)",
            "dra": "the xsource's offset from the xobject's founding position in RA [deg], wrapped into [-180, 180)",
            "ddec": "the offset in declination [deg]",
            "flux": "the xsource's `fluxap` [DN/s]",
        }),
    }),
    ("Alerts", "Written by the packet job, one set per difference image. `packets` and `forced` keep "
               "their rows in one child table per field, as `objects` does.", {
        "packets": ("The packet index: one row per alert, locating its Avro bytes.", {
            "job": "the packet set's job",
            **{k: KEY[k] for k in ("dataset", "expid", "sca", "fid")},
            "object_job": "the xobject's founding job",
            "aid": "the xobject (`xobjects.xaid`)",
            "field": "the xobject's field",
            "source_job": "the source set's job",
            "sid": "the triggering xsource (`xsources.xsid`)",
            "trigger_mjd": "the packet's `midpointMjd`: the trigger's exposure start plus half its exposure time",
            "band": "the filter name",
            "schema_version": "the alert schema version",
            "filename": "the packet file holding the alert",
            "byte_offset": "where the alert starts in the file [bytes]",
            "byte_length": "its length [bytes]",
        }),
        "forced": ("Forced photometry of a packet set's objects: one row per object and image.", {
            "job": "the packet set's job",
            "forced_id": "the measurement's id: a hash of the image, the object and the position",
            "aid": "the xobject (`xobjects.xaid`)",
            "field": "the xobject's field",
            "rid": "the L2 image measured (`l2files.rid`)",
            "pid": "the difference image measured (`diffimages.pid`)",
            **{k: KEY[k] for k in ("expid", "sca", "fid")},
            "band": "the filter name",
            "mjdobs": "exposure start of the image, MJD",
            "ra": "the position measured, right ascension [deg]",
            "dec": "the position measured, declination [deg]",
            "x": "x on the difference image [pixels, zero-based]",
            "y": "y on the difference image [pixels, zero-based]",
            "psf_flux": "forced PSF flux on the difference image [DN/s]; null when not finite",
            "psf_fluxerr": "its uncertainty [DN/s]",
            "science_flux": "forced PSF flux on the background-subtracted science image [DN/s]; null when not measured",
            "science_fluxerr": "its uncertainty [DN/s]",
            "flags": "the PhotUtils flags of both fits combined; 65536 for a non-finite fit",
            "time_proc": "when the packet set was made, MJD",
            "mjdmid": "the image's `l2files.mjdmid`; null on rows measured before the column",
        }),
        "external": ("A packet set's matches to external catalogs (Gaia, NED, NED-LVS).", {
            "job": "the packet set's job",
            "source_job": "the source set's job",
            "sid": "the xsource matched (`xsources.xsid`)",
            "catalog_job": "the job that imported the catalog matched against (`catalogs.job`)",
            "catid": "the catalog's own id: Gaia's `source_id` or NED's preferred name",
            "ra": "the catalog source's right ascension [deg]",
            "dec": "the catalog source's declination [deg]",
            "sep": "separation from the detection [arcsec]",
            "pa": "position angle from the detection, east of north [deg]",
        }),
        "catalogs": ("The external catalogs imported as products: Gaia, NED, NED-LVS and solar-system predictions.", {
            "job": "the import job",
            "dataset": KEY["dataset"],
            "name": "the catalog's name",
            "version": "its version",
            "location": "where its copy is stored",
        }),
    }),
]


def short(sqltype):
    """The column type as the page shows it.

    Parameters
    ----------
    sqltype : str
        The type as schema.sql declares it.

    Returns
    -------
    str
        The type with the long PostgreSQL names shortened.
    """
    return (sqltype.replace("character varying", "varchar").replace("double precision", "double")
            .replace("timestamp without time zone", "timestamp")
            .replace("timestamp with time zone", "timestamptz"))


documented = {t for _, _, tables in GROUPS for t in tables}
if documented != set(TABLES):
    sys.exit(f"tables: missing {sorted(set(TABLES) - documented)}, unknown {sorted(documented - set(TABLES))}")

lines = [
    "# Database columns", "",
    f"Read from the pipeline's `main` branch at commit `{COMMIT}`: `database/schema.sql`, "
    "with its comments, and the code that writes each table. Generated by "
    "`scripts/columns_page.py`: edit the meanings there and rerun it, not this page.",
    "Every table of the schema is here, each column with its type and meaning.", "",
    "Conventions:", "",
    "- Every product row names the `job` that wrote it; the job names its run (`jobs.run`). "
    "A row is never changed after it is published.",
    "- Positions are right ascension and declination in degrees.",
    "- Fluxes in these tables are instrumental, in DN/s; the alert packets calibrate them to nJy.",
    "- A null means the value was not computed, or the row was written before the column existed.",
    "", "## The official views", "",
    "Each product table has a view, `<table>_official`, showing only the rows of the jobs whose "
    "bindings are open in `official`. Read the views, not the tables, unless you need every job's rows. "
    "Each view has its table's columns and two more:", "",
    "| Column | Type | Meaning |", "|---|---|---|",
    "| `binding` | bigint | the open binding (`official.id`) that makes the row official |",
    "| `run` | bigint | the run of the row's job (`jobs.run`) |", "",
    "`objects_official` and `xobjects_official` have no `binding`, since an object has no binding of its "
    "own. They show an object with at least one official membership, with `run` and its official "
    "memberships' sums, from which its mean position and flux and their spreads follow:", "",
    "| Column | Type | Meaning |", "|---|---|---|",
    "| `nsources` | integer | official memberships |",
    "| `sumra`, `sumra2` | double | sum of the members' `dra`, and of its square [deg, deg²] |",
    "| `sumdec`, `sumdec2` | double | sum of the members' `ddec`, and of its square [deg, deg²] |",
    "| `sumflux`, `sumflux2` | double | sum of the members' `flux`, and of its square [DN/s, (DN/s)²] |", "",
    "`job_metrics` is a view of each job's manifest metrics, one row per job and metric.", "",
]
for title, intro, tables in GROUPS:
    lines += [f"## {title}", "", intro, ""]
    for table, (what, meanings) in tables.items():
        lines += [f"### `{table}`", "", what, ""]
        if meanings is None:
            lines += [f"Its columns are described on [Quality columns and InfoBits](quality).", ""]
            continue
        columns = [c[0] for c in TABLES[table]]
        if set(meanings) != set(columns):
            sys.exit(f"{table}: missing {sorted(set(columns) - set(meanings))}, "
                     f"unknown {sorted(set(meanings) - set(columns))}")
        lines += ["| Column | Type | Meaning |", "|---|---|---|"]
        lines += [f"| `{name}` | {short(sqltype)} | {meanings[name]} |"
                  for name, sqltype, *_ in TABLES[table]]
        lines.append("")
args.out.write_text("\n".join(lines))
print(f"wrote {args.out}: {len(TABLES)} tables, {sum(len(c) for c in TABLES.values())} columns")
