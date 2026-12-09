# How the project is run

RAPID develops an image-differencing pipeline for Roman observations,
with a public alert stream and data products for time-domain astronomy.
Its design supports both routine production and the research needed to
develop the pipeline. A small team maintains the system throughout the
mission, so the design favors familiar tools and workflows that
scientific programmers can understand and operate.

## Development approach

Scientific methods and tuning are tested with simulations and refined
through commissioning and survey observations. An end-to-end pipeline
provides a working basis for that development, with recorded inputs,
code and configuration so results can be compared. Individual steps can
be tested and revised independently without affecting published
products.

## Working together

Team members work independently on the pipeline and discuss decisions
that would be costly to change. There is no lead role and no review
gate: the team owns the design. GitHub issues hold open questions and
their discussion, and Git history records changes.

## Documentation

The [RAPID Pipeline](../system/index) pages describe what the pipeline does to
the data, independently of its authors. They are updated in place as
the pipeline changes.
