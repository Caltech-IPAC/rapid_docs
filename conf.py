"""Sphinx configuration for the RAPID public documentation site."""

import os

project = "RAPID"
author = "RAPID team"
copyright = "2026, California Institute of Technology"
language = "en"

extensions = [
    "myst_parser",
    "sphinx_llms_txt",
]

exclude_patterns = [
    "_build",
    ".venv",
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    ".github",
    "scripts",
    "Thumbs.db",
    ".DS_Store",
    "requirements*",
]

# MyST: colon-fence and deflist for reference pages.
myst_enable_extensions = ["colon_fence", "deflist"]
myst_heading_anchors = 3

# The site origin. Read the Docs exports the canonical URL of the version
# being built (so previews and versions get their own); the production URL
# is the fallback for local builds.
html_baseurl = os.environ.get(
    "READTHEDOCS_CANONICAL_URL", "https://roman-rapid.readthedocs.io/en/latest/"
)

# pydata-sphinx-theme. Navbar links come from the Home toctree; no navbar_*
# overrides needed.
html_theme = "pydata_sphinx_theme"
# Logo and favicon are the PNG renderings from the project's logo spec; the
# vector sources stay out of this public repository (the mark is a licensed
# stock asset).
html_static_path = ["_static"]
html_logo = "_static/RAPID_logo_1x.png"
html_favicon = "_static/RAPID_icon_tile_256.png"
html_theme_options = {
    "logo": {"text": ""},
    "secondary_sidebar_items": ["page-toc", "sourcelink"],
    "footer_start": ["copyright"],
    "footer_end": [],
    "show_prev_next": False,
    "use_edit_page_button": True,
}
html_context = {
    "github_user": "Caltech-IPAC",
    "github_repo": "rapid_docs",
    "github_version": "main",
    "doc_path": "",
}
# sphinx-llms-txt: llms.txt and llms-full.txt at the site root, with
# absolute links under the site origin (html_baseurl).
llms_txt_uri_template = "{base_url}_sources/{docname}{suffix}{sourcelink_suffix}"

# linkcheck
linkcheck_timeout = 30
linkcheck_retries = 2
linkcheck_anchors = True
linkcheck_ignore = []
