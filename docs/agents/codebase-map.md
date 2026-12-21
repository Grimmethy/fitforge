# Codebase Map

Where each file of fitforge is, and what it is for. Written once by the wiki index from git's file list; add or correct
rows by hand. The last column of each table, Context, holds wiki links only.

## Section 1 — root folder

| File | What it is for | Context |
|---|---|---|
| `LICENSE` | It grants MIT license rights for software copyrighted in 2026 by Grimmethy, including standard warranty disclaimers. | [[doc/index/fitforge-root]] |
| `README.md` | Generates a printable shell enclosure around device parts using build123d, with wall thickness, clearances, and openings. | [[doc/index/fitforge-root]] |

## Section 2 — `fitforge/`

| File | What it is for | Context |
|---|---|---|
| `fitforge/__init__.py` | The file contains a docstring that reads fitforge package. | [[doc/index/fitforge-fitforge]] |
| `fitforge/settings.py` | It defines an EnclosureSettings dataclass and a load function that reads and validates enclosure settings YAML files. | [[doc/index/fitforge-fitforge]] |

## Section 3 — `tests/`

| File | What it is for | Context |
|---|---|---|
| `tests/__init__.py` | an empty file | [[doc/index/fitforge-tests]] |
| `tests/test_settings.py` | Tests for EnclosureSettings defaults, YAML loading, validation of fastening types, numeric fields, ranges, unknown keys, and boolean rejection. | [[doc/index/fitforge-tests]] |
