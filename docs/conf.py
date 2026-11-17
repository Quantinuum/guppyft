import sys  # noqa: INP001
from pathlib import Path

import guppyft

sys.path.insert(0, str(Path(__file__).parent / "_ext"))

html_title = f"Guppy FT v{guppyft.__version__} Documentation"

html_theme = "quantinuum_sphinx"
html_theme_options = {
    "sidebar_hide_name": False,
}

html_show_sourcelink = False
html_copy_source = False

templates_path = ["_templates"]
# Generated sources would otherwise be treated as unlinked documents and fail
# strict builds.
exclude_patterns = [
    "build/**",
    "jupyter_execute",
    ".jupyter_cache",
    "**/README.md",
    "_ext/**",
    "conf.py",
    "run_docstring_testcode.py",
]

master_doc = "index"
author = "Quantinuum"

extensions = [
    "sphinx.ext.autodoc",
    "sphinx_autodoc_typehints",
    "sphinx.ext.coverage",
    "sphinx.ext.viewcode",
    "sphinx.ext.autosummary",
    "sphinx.ext.doctest",
    "sphinx_tabs.tabs",
    "myst_nb",
    "sphinx.ext.mathjax",
    "sphinx.ext.intersphinx",
    "quantinuum_sphinx",
    "sphinx_copybutton",
    "sphinx.ext.napoleon",
]

# --- MyST-NB config ---
# https://myst-nb.readthedocs.io/en/latest/configuration.html
nb_custom_formats: dict[str, tuple[str, dict[str, object], bool]] = {
    ".py": ("marimo_reader.read", {}, False)
}
nb_execution_mode = "cache"
nb_execution_show_tb = True  # Show traceback if cell execution fails
nb_execution_raise_on_error = True  # Cell execution failures are errors not warnings
nb_execution_timeout = 90  # Cells which take >90s give timeout error.
nb_merge_streams = True  # Accumulates all stdout streams into one, same with stderr
# ----------------------


myst_enable_extensions = [
    "dollarmath",
    "html_image",
    "attrs_inline",
    "colon_fence",
    "amsmath",
]
# Allow links to depth 2 headings
myst_heading_anchors = 2

# Sphinx autosummary
# https://www.sphinx-doc.org/en/master/usage/extensions/autosummary.html

# __all__ dictates which classes and functions are documented for a module
# The module template lists public submodules independently of __all__.
autosummary_ignore_module_all = False  # Respect __all__ if specified


# Skip private members marked with :meta private: in the docstring
def skip_private(app, what, name, obj, skip, options):  # type: ignore[no-untyped-def]
    docstring = getattr(obj, "__doc__", None) or ""
    if any(line.strip() == ":meta private:" for line in docstring.splitlines()):
        return True
    return None


def setup(app):  # type: ignore[no-untyped-def]
    app.connect("autodoc-skip-member", skip_private)


intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "hugr": ("https://quantinuum.github.io/hugr/", None),
    "zixy": ("https://quantinuum.github.io/zixy/", None),
    "guppylang": ("https://docs.quantinuum.com/guppy/", None),
    "guppyalgos": ("https://docs.quantinuum.com/guppy/algorithms/", None),
}
