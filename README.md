# rapid_docs

The public documentation site for RAPID (Roman Alerts Promptly from Image
Differencing), built with [Sphinx](https://www.sphinx-doc.org/) and the
[MyST parser](https://myst-parser.readthedocs.io/), hosted on Read the
Docs.

This branch is the slim, science-only site: the RAPID Pipeline section
describes what the pipeline does to the data, for one dataset of flight
images, without implementation or operations detail.

## Building and checking locally

Every check that runs in CI runs locally first; nothing is pushed
unverified.

```
uv venv .venv --python 3.12
uv pip install --python .venv/bin/python -r requirements.txt
scripts/check-public-safety.sh
.venv/bin/sphinx-build -W --keep-going -b html . _build/html
.venv/bin/sphinx-build -b linkcheck . _build/linkcheck
scripts/acceptance.sh _build/html
```

## Hosting

Read the Docs project `roman-rapid`: https://roman-rapid.readthedocs.io/.
Every push to `main` builds `latest` through the repository's webhook;
pull requests get preview builds. The project is owned by a RAPID role
account, with individual maintainers added on top.

## Maintaining

- Sections hold pages only when they have content; no placeholders.
- `system/` holds one page per science step (`intake`, `reference`,
  `difference`, `photometry`, `alerts`). A page states methods and the
  values a reader of the data needs, in prose, with no setting names,
  table names or commands. Each page keeps its status line current.
- Dependencies are pinned exactly in `requirements.in` and resolved to
  `requirements.txt` with `uv pip compile requirements.in -o
  requirements.txt --python-version 3.12 --generate-hashes`.

## Contributing

Pull requests are welcome; the checks above must pass. The pipeline
repository's [CONTRIBUTING](https://github.com/Caltech-IPAC/rapid/blob/main/CONTRIBUTING.md)
and [CODE_OF_CONDUCT](https://github.com/Caltech-IPAC/rapid/blob/main/CODE_OF_CONDUCT.md)
apply here too.

## License

The configuration, scripts, and templates in this repository are licensed
under the BSD 3-Clause License (see `LICENSE`). The documentation text is
licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
