# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Tests

- Every script in `examples/` is run by the suite now, so an example cannot rot while the README
  points at it. They run in a temporary directory, so a script that writes a file leaves the
  tree alone.

### Packaging

- Tested on Python 3.14 and 3.15. Both are in the CI matrix and in the classifiers, so the
  PyPI sidebar and the badge list stop claiming 3.13 is the newest version this runs on.
  The suite passes on both unchanged.

## [0.1.6] - 2026-12-26

### Added

- `pip install shamy-hijri` now puts a `shamy-hijri` command on the path, the way the rest of
  the family already does, so a shell does not have to know the module name:
  `shamy-hijri 1445-09-01`. `python -m shamy_hijri` still works and takes the same arguments.
  The usage line and `--version` print the name the command was actually typed as.

### Packaging

- The sdist now carries the tests, the benchmark, the examples the README points at, the
  changelog, CONTRIBUTING and CITATION.cff, so a reader who builds from source can run the
  suite, run the examples and read what changed.

## [0.1.5] - 2026-12-19

### Changed

- The PyPI page now links this package's own API reference as Documentation
  (https://omarelshamy25x.github.io/shamy-hijri/) and keeps the family hub under its own link.
  Until this release the Documentation link still pointed at the hub, which is the one of the four
  libraries whose page did that.
- The suite now runs the module as a script, so `python -m shamy_hijri` is exercised rather than
  assumed, and a coverage gate fails the build under 98% (the package is at 100% of lines).

## [0.1.4] - 2026-12-10

### Added
- `benchmarks/compare.py` measures the conversion against hijridate, and the README section
  "How it compares" reports what it printed.
### Packaging
- The PyPI page now carries the full trove classifiers (development status, Python 3.8 to 3.13,
  `Typing :: Typed`, Arabic, text processing), a PEP 639 `MIT` license expression, and
  Documentation, Changelog and Issues links, so the sidebar and the links are no longer empty.

### Fixed
- `to_gregorian()` and `HijriDate()` raise `TypeError` naming the field and the type it got (`to_gregorian() day must be an int, got str`) instead of reporting a wrong type as an invalid date. Out-of-range years, months and days still raise `ValueError` (#108).
- Every `--json` path prints the same object, `{"hijri": ..., "gregorian": ...}`: `--today --json` no longer adds a `formatted` key that the conversion paths omit, and one helper builds the object for all three paths (#102).
- The CLI prints nothing to stdout when one of its arguments fails, so a failed run no longer leaves a partial answer behind (#103).
- Raise `ValueError` for any out-of-range offset passed to `HijriDate.add_days()` (#94).
- `HijriDate.format()` raises `TypeError` when `arabic_digits` is not a bool, instead of treating any non-empty value as true (#96).

### Documentation
- State the real `year_length()` range: 353-356 days, with 1343 and 1349 named as the two 356-day years, in the README API table, the README range section and the docstring; a test now pins the distribution and the wording so they cannot drift apart (#104).
- Document `TypeError` and `ValueError` in docstrings and the README API table for `month_length()`, `HijriDate.shift()`, and `HijriDate.format()` (#99).
- Generate a reproducible Ramadan and Eid date table for 1445–1450 AH from the embedded calendar (#46).
- README examples for sorting and comparing Hijri dates (#28).

### Added
- `--json` flag for the command-line interface prints each conversion as a JSON object (#86).
- The CLI converts multiple Hijri dates or repeated `--gregorian` dates in one run (#85).
- `python -m shamy_hijri --version` prints the installed package version (#82).
- `HijriDate.shift(days)` and `datetime.timedelta` addition/subtraction (`h + delta`, `h - delta`) with range validation (#2).
- Command-line interface via `python -m shamy_hijri` supporting Hijri-to-Gregorian conversion, `--gregorian`, and `--today` (#3).
- `HijriDate.__sub__` so subtracting two `HijriDate` instances returns a `datetime.timedelta` (#14).
- Tests for month/weekday name tuple lengths and English/Arabic names over a complete week (#24).
- Regression coverage that assigning each `HijriDate` field raises `FrozenInstanceError` (#20).
- Tests that both Gregorian range endpoints convert and their immediately adjacent outside dates raise `ValueError` (#66).
- Regression test verifying equal `HijriDate` instances hash identically and work as dict keys and set members (#21).
- A [monthly calendar example](examples/month_calendar.py) that prints a Monday-first grid for a Hijri month.
- Regression test pinning `SUPPORTED_RANGE` to `(1924-08-01, 2077-11-16)` and verifying both endpoints convert to `1343-01-01` and the last day of `1500-12` (#22).
- Parametrized regression test verifying `month_length()` and `year_length()` raise `ValueError` for out-of-range years and months (#23).
- A `py.typed` marker so type checkers use the package's annotations.
- Python 3.12 mypy CI coverage for the package (shamy-arabic-nlp#143).
- `HijriDate.weekday()` returns the day of the week as an integer, Monday 0 through Sunday 6, matching `datetime.date.weekday()`. Contributed by [@sumitkhond111-del](https://github.com/sumitkhond111-del) in #50.
- Tests for `today()`: it matches `to_hijri(datetime.date.today())` (tolerating a midnight boundary) and returns a `HijriDate` that roundtrips.
- Regression test that `to_hijri()` accepts a late-night `datetime` and uses its date part (#63).
- Tests for the `quickstart.py` and `month_calendar.py` examples (#83).

### Changed
- Add a Ramadan countdown example with zero-day and supported-range edge cases (#26).
- Document five public helpers for calendar conversion and validation (#65).
- The project is now managed with [uv](https://docs.astral.sh/uv/): test dependencies live in the `dev` group of `[dependency-groups]`, `uv.lock` pins them, and CI runs `uv sync --locked` plus `uv run pytest`. The build backend moved from setuptools to `uv_build`; the published sdist and wheel carry the same files as before, with the licence declared as the SPDX expression `MIT`. The package itself still has no runtime dependencies, and `pip install shamy-hijri` is unchanged.

### Fixed
- `year_length()` raises `TypeError` when `year` is a `bool` or not an `int`, matching `month_length()` (#90).
- `HijriDate.add_days()` raises `TypeError` when `n` is a `bool` or not an `int`, matching `HijriDate.shift()` (#80).
- `HijriDate.format()` raises `ValueError` for languages other than `en` and `ar`.

## [0.1.3] - 2026-12-01

Documentation correction plus `from_iso()`.

### Changed
- Corrected how the month data is described. The table is derived from hijridate (formerly hijri-converter, MIT), not an independent source, so the README, CONTRIBUTING and data docstring no longer call the comparison test a cross-check against an independent implementation. Added a third-party notice to LICENSE. Thanks to @dralshehri for pointing this out.

### Added
- `HijriDate.from_iso()` parses the `isoformat()` shape and raises `ValueError` otherwise, contributed by [@agenticsymphony-tech](https://github.com/agenticsymphony-tech) in #6.
- Calendar-shape tests: month lengths sum to the year length across the full supported range (1343-1500 AH), and month/year lengths are checked against 29/30 and 354/355 with the documented historical irregular entries listed explicitly as exceptions.

[0.1.3]: https://github.com/omarelshamy25x/shamy-hijri/releases/tag/v0.1.3

## [0.1.2] - 2026-12-01

Metadata release. No code or API changes.

### Changed
- Project URLs (Homepage, Source, PyPI) point at the current repository and the PyPI page.

[0.1.2]: https://github.com/omarelshamy25x/shamy-hijri/releases/tag/v0.1.2

## [0.1.1] - 2026-12-01

Documentation and packaging release. No API changes.

### Changed
- README rewritten and now used as the PyPI project description: install from PyPI, quick start, a full API table, accuracy notes and the project's honest limits.
- Added `[project.urls]` (homepage, source, PyPI) and trove classifiers.
- Added a GitHub Actions workflow that runs the test suite on Python 3.8 to 3.13.

[0.1.1]: https://github.com/omarelshamy25x/shamy-hijri/releases/tag/v0.1.1

## [0.1.0] - 2026-12-01

First public release.

### Added
- `to_hijri()` and `to_gregorian()` conversion for 1343-1500 AH (1924-08-01 to 2077-11-16).
- Immutable, comparable `HijriDate` with `format()` (English and Arabic), month and weekday names in both languages, Arabic-Indic digits, and `isoformat()`.
- `month_length()`, `year_length()`, `is_valid()`, `today()` and `SUPPORTED_RANGE`.
- Full Umm al-Qura month table embedded as a compact string, no data files and no dependencies.
- Tests: every day in range round-trips, published reference dates, and a cross-check against the independent `hijri-converter` package.

[0.1.0]: https://github.com/omarelshamy25x/shamy-hijri/releases/tag/v0.1.0
