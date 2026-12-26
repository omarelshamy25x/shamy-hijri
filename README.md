# shamy-hijri

[![PyPI version](https://img.shields.io/pypi/v/shamy-hijri.svg)](https://pypi.org/project/shamy-hijri/)
[![Python versions](https://img.shields.io/pypi/pyversions/shamy-hijri.svg)](https://pypi.org/project/shamy-hijri/)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![tests](https://github.com/omarelshamy25x/shamy-hijri/actions/workflows/tests.yml/badge.svg)](https://github.com/omarelshamy25x/shamy-hijri/actions/workflows/tests.yml)
[![API reference](https://img.shields.io/badge/docs-API%20reference-d7613c)](https://omarelshamy25x.github.io/shamy-hijri/)
[![family hub](https://img.shields.io/badge/docs-family%20hub-555)](https://omarelshamy25x.github.io/shamy/)

Umm al-Qura (Hijri) to Gregorian date conversion in pure Python. No dependencies, no data files, no network.

تحويل التاريخ الهجري (أم القرى) والميلادي في بايثون، بدون أي مكتبات خارجية.

```python
>>> import datetime as dt
>>> from shamy_hijri import to_hijri, to_gregorian
>>> to_hijri(dt.date(2024, 3, 11))
HijriDate(year=1445, month=9, day=1)
>>> to_gregorian(1446, 1, 1)
datetime.date(2024, 7, 7)
```

## Why this one

- **The whole calendar is built in.** The Umm al-Qura month table for 1343-1500 AH (1924-08-01 to 2077-11-16) ships as one compact string, so conversion is a `bisect` over month start ordinals: O(log n), no I/O.
- **Both directions, one type.** `HijriDate` is immutable, comparable and sortable, and knows its Gregorian twin.
- **Bilingual output.** Month and weekday names in Arabic and English, with optional Arabic-Indic digits.
- **Tested across the entire range.** Every single day from 1924 to 2077 round-trips, plus published reference dates and a comparison test against `hijridate`. The month table itself is derived from hijridate's (see Month data credit below), so that comparison guards against transcription errors, not against errors in the published calendar.

## Install

```bash
uv add shamy-hijri    # or: pip install shamy-hijri
```

Python 3.8 or newer. Nothing else is required.

The other libraries in this family: shamy-arabic-nlp (normalization and Arabizi), shamy-huruf (spelling folding), shamy-tashkeel (vowel marks), shamy-tashih (typo repair), shamy-tarqim (punctuation), shamy-taqsim (clitics), shamy-arqam (digits and numbers), shamy-waqt (relative time), shamy-jadwal (tables).

## Quick start

```python
import datetime as dt
from shamy_hijri import to_hijri, to_gregorian, HijriDate

h = to_hijri(dt.date(2024, 3, 11))
print(h)                                     # 1445-09-01
print(h.format())                            # 1 Ramadan 1445 AH
print(h.format("ar"))                        # 1 رمضان 1445 هـ
print(h.format("ar", arabic_digits=True))    # ١ رمضان ١٤٤٥ هـ
print(h.weekday_name_en, h.weekday_name_ar)  # Monday الاثنين

print(to_gregorian(1446, 1, 1))              # 2024-07-07
print(HijriDate(1445, 9, 1).to_gregorian())  # 2024-03-11
print(HijriDate.from_gregorian(dt.date(2024, 7, 7)))  # 1446-01-01
print((HijriDate(1446, 1, 1) - HijriDate(1445, 9, 1)).days)  # 118
print(h.shift(30))                           # 1445-10-01
print(h + dt.timedelta(days=30))             # 1445-10-01
print(h - dt.timedelta(days=1))              # 1445-08-29
```

`to_hijri()` also accepts a `datetime`; the time part is ignored.

### Sorting and comparing

```python
>>> from shamy_hijri import HijriDate
>>> early = HijriDate(1445, 9, 1)
>>> middle = HijriDate(1445, 10, 1)
>>> late = HijriDate(1446, 1, 1)
>>> sorted([late, early, middle])
[HijriDate(year=1445, month=9, day=1), HijriDate(year=1445, month=10, day=1), HijriDate(year=1446, month=1, day=1)]
>>> print(min(late, early))
1445-09-01
```

## بداية سريعة

```python
>>> import datetime as dt
>>> from shamy_hijri import to_hijri, to_gregorian
>>> to_hijri(dt.date(2024, 3, 11))
HijriDate(year=1445, month=9, day=1)
>>> to_gregorian(1446, 1, 1)
datetime.date(2024, 7, 7)
```

التحويل في الاتجاهين بين التاريخ الهجري (أم القرى) والتاريخ الميلادي، مع أسماء الشهور وأيام الأسبوع بالعربية.

## Command line

Installing the package puts a `shamy-hijri` command on your path:

```bash
shamy-hijri 1445-09-01             # -> 2024-03-11
shamy-hijri --today                # -> today in both calendars
shamy-hijri --gregorian 2024-03-11 # -> 1445-09-01
shamy-hijri --version              # -> installed version
```

`python -m shamy_hijri` takes the same arguments if you would rather not rely on the script
being on the path.

Invalid or out-of-range dates print an error message to stderr and exit with status 1.

### JSON output

Add `--json` to print one JSON object per line instead of text. Every path prints the same two keys, `hijri` and `gregorian`, as ISO 8601 strings:

```bash
$ shamy-hijri --json 1445-09-01
{"hijri": "1445-09-01", "gregorian": "2024-03-11"}
$ shamy-hijri --json --gregorian 2024-03-11
{"hijri": "1445-09-01", "gregorian": "2024-03-11"}
$ shamy-hijri --json 1445-09-01 1445-10-01
{"hijri": "1445-09-01", "gregorian": "2024-03-11"}
{"hijri": "1445-10-01", "gregorian": "2024-04-10"}
```

`--json --today` prints today's date with the same two keys. Every date you pass gets its own line. The text output above is unchanged, and an invalid date still prints its error to stderr and exits with status 1.

## Examples

Runnable scripts live in [`examples/`](examples/):

- `quickstart.py` — convert a date both ways and print the Arabic and English names.
- `ramadan_countdown.py` — print the next 1 Ramadan and the days left (zero on 1 Ramadan itself).
- `month_calendar.py` — print one Hijri month as a Monday-first weekly grid.
- `age_in_hijri.py` — a Gregorian birth date and the Hijri age today.

Run any of them with `python examples/quickstart.py` from the repo root.

## Ramadan and Eid dates

These Gregorian dates use the Umm al-Qura calendar embedded in this library.
Local moon sighting can differ by a day. Regenerate the table with
`python examples/key_dates.py`; the script output is the source of truth.

| Hijri year (AH) | 1 Ramadan | 1 Shawwal (Eid al-Fitr) | 10 Dhu al-Hijjah (Eid al-Adha) |
| --- | --- | --- | --- |
| 1445 | 2024-03-11 | 2024-04-10 | 2024-06-16 |
| 1446 | 2025-03-01 | 2025-03-30 | 2025-06-06 |
| 1447 | 2026-02-18 | 2026-03-20 | 2026-05-27 |
| 1448 | 2027-02-08 | 2027-03-09 | 2027-05-16 |
| 1449 | 2028-01-28 | 2028-02-26 | 2028-05-05 |
| 1450 | 2029-01-16 | 2029-02-14 | 2029-04-24 |

## API

| Function / attribute | Returns | Notes |
| --- | --- | --- |
| `to_hijri(date_or_datetime)` | `HijriDate` | Raises `TypeError` for arguments that are not a `date` or `datetime`, and `ValueError` outside the supported range. |
| `to_gregorian(year, month, day)` | `datetime.date` | Raises `ValueError` for invalid or unsupported dates. |
| `HijriDate(year, month, day)` | `HijriDate` | Validates on construction; frozen dataclass, so it compares and sorts. |
| `HijriDate.from_gregorian(date)` | `HijriDate` | Same as `to_hijri`. |
| `HijriDate.shift(days)` | `HijriDate` | A new date shifted by `days`; negative values go backwards. Raises `TypeError` if `days` is not an `int` (including `bool`), and `ValueError` outside the supported range. |
| `HijriDate.add_days(n)` | `HijriDate` | A new date `n` days away; negative `n` goes backwards. Raises `ValueError` outside the supported range. |
| `h + delta` / `h - delta` | `HijriDate` | Shift by a `datetime.timedelta` via `shift()`. Raises `ValueError` outside the supported range. |
| `a - b` (`HijriDate.__sub__`) | `datetime.timedelta` | Difference between two `HijriDate` instances; `(a - b).days` is negative when `a < b`. |
| `HijriDate.to_gregorian()` | `datetime.date` | |
| `HijriDate.format(lang="en", arabic_digits=False)` | `str` | `"1 Ramadan 1445 AH"` or `"١ رمضان ١٤٤٥ هـ"`. Raises `ValueError` for unsupported `lang`, and `TypeError` if `arabic_digits` is not a `bool`. |
| `HijriDate.isoformat()` / `str(h)` | `str` | `"1445-09-01"`. |
| `HijriDate.month_name_ar` / `month_name_en` | `str` | |
| `HijriDate.weekday_name_ar` / `weekday_name_en` | `str` | |
| `HijriDate.weekday()` | `int` | Monday is 0 and Sunday is 6, like `datetime.date.weekday()`. |
| `HijriDate.from_iso(value)` | `HijriDate` | Parses `"1445-09-01"` (the `isoformat()` shape); raises `ValueError` otherwise. |
| `month_length(year, month)` | `int` | 29 or 30 (28 or 31 only in pre-1356 AH historical data). Raises `TypeError` if `year` or `month` is not an `int` (including `bool`), and `ValueError` outside the supported range. |
| `year_length(year)` | `int` | 353-356 days: 354 or 355 in most years, 353 in 1344, 1356 and 1401, 356 in 1343 and 1349. |
| `is_valid(year, month, day)` | `bool` | Never raises. Non-`int` arguments (including `bool`) return `False`. |
| `today()` | `HijriDate` | Today in the local timezone. |
| `SUPPORTED_RANGE` | `(date, date)` | `(1924-08-01, 2077-11-16)`. |
| `MONTHS_AR`, `MONTHS_EN`, `WEEKDAYS_AR`, `WEEKDAYS_EN` | tuples | Index 0 is Muharram / Monday. |

## Range and accuracy

- Supported: 1 Muharram 1343 AH (1924-08-01) through the end of 1500 AH (2077-11-16). Anything outside raises `ValueError` instead of returning a quietly wrong date.
- Month lengths follow the published Umm al-Qura calendar. Years before 1356 AH are historical and contain a few 28 or 31 day months; official Umm al-Qura starts at 1356 AH.
- A supported year is 353-356 days long. It is 354 or 355 in 153 of the 158 years, 353 in 1344, 1356 and 1401, and 356 in 1343 and 1349. The two 356-day years come from the same historical data described above; they are not a conversion error.
- Umm al-Qura is an administrative calendar. Actual moon sighting in a given country can differ by a day, so treat this as the Saudi civil calendar, not as a religious ruling.
- The month table is derived from the MIT-licensed [hijridate](https://github.com/dralshehri/hijridate) project (formerly hijri-converter), whose data is compiled from the officially published Umm al-Qura calendars. It is not an independent source, and the test suite's comparison with hijridate only checks that this library reads the table correctly.

## How it compares

[hijridate](https://github.com/dralshehri/hijridate) is the reference implementation of Umm al-Qura
conversion in Python, and the table in this library is derived from it, so the dates agree by
construction. `benchmarks/compare.py` measures the conversion both ways:

| task | shamy-hijri | hijridate | ratio |
| --- | ---: | ---: | ---: |
| Gregorian to Hijri | 396,000/s | 378,000/s | 1.05x |

Measured on a shared container on 2026-12-10; rerun the script for your own machine, and it prints
the version of hijridate it measured against. The two are
within noise of each other. What this adds is a single `HijriDate` type that carries both
calendars and compares, sorts and shifts, Arabic and English names in one call, a JSON CLI, and a
wheel with the table inside it instead of a data file. What it does not add is an independent
calendar: if the table is wrong, both libraries are wrong the same way.

## Development

The project is managed with [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/omarelshamy25x/shamy-hijri.git
cd shamy-hijri
uv sync
uv run pytest -q
```

`uv sync` creates `.venv`, installs the package in editable mode and adds the test
dependencies (`pytest`, `pytest-cov` and `hijri-converter`) at the versions pinned in
`uv.lock`. `uv build` produces the sdist and wheel.

The suite covers every line of the package, the command line included, and
`uv run pytest --cov` enforces that: it fails under 98%.

The test suite walks every day in the supported range, so it takes a few seconds.

## Contributing

Contributions are welcome, including small ones. You do not need to ask first.

1. Pick an issue labelled [`good first issue`](https://github.com/omarelshamy25x/shamy-hijri/labels/good%20first%20issue) and comment that you are taking it. One account holds at most three claimed issues at a time; the rest stay open until those are done.
2. Fork the repo, run `uv sync`, then run `uv run pytest`.
3. Make one focused change with a test, and open a pull request that says what it changes and why.

Details are in [CONTRIBUTING.md](CONTRIBUTING.md). Arabic and English are both fine in issues and pull requests. What changed between versions is in [CHANGELOG.md](CHANGELOG.md).


## License

MIT. See [LICENSE](LICENSE). Copyright (c) 2026 Omar Elshamy.

Month data credit: the month-length table is derived from [hijridate](https://github.com/dralshehri/hijridate) by Mohammed Alshehri (MIT). See the Third-party notice in LICENSE.
