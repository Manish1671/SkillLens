"""Every coding problem whose expected answers come from its own worked solution."""

# Importing each file fills the lists in `reference`.
from app.seed import sheet_arrays, sheet_basics, sheet_search, sheet_structures  # noqa: F401
from app.seed.reference import PROBLEMS as SHEET_PROBLEMS
from app.seed.reference import SPECS as SHEET_SPECS

__all__ = ["SHEET_PROBLEMS", "SHEET_SPECS"]
