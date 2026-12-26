import datetime as dt
import json
from dataclasses import FrozenInstanceError
import warnings
import pytest
from shamy_hijri import (HijriDate, to_hijri, to_gregorian, month_length, year_length,
                         is_valid, today, SUPPORTED_RANGE)


def test_weekday_names_and_month_names_lengths():
    from shamy_hijri import MONTHS_AR, MONTHS_EN, WEEKDAYS_AR, WEEKDAYS_EN

    assert len(MONTHS_AR) == len(MONTHS_EN) == 12
    assert len(WEEKDAYS_AR) == len(WEEKDAYS_EN) == 7


def test_weekday_names_follow_seven_consecutive_dates():
    from shamy_hijri import WEEKDAYS_AR, WEEKDAYS_EN

    monday = dt.date(2024, 3, 11)
    for i in range(7):
        date = to_hijri(monday + dt.timedelta(days=i))
        assert date.weekday_name_en == WEEKDAYS_EN[i]
        assert date.weekday_name_ar == WEEKDAYS_AR[i]


@pytest.mark.parametrize("field,value", [("year", 1446), ("month", 10), ("day", 2)])
def test_hijri_date_fields_are_immutable(field, value):
    date = HijriDate(1445, 9, 1)
    with pytest.raises(FrozenInstanceError):
        setattr(date, field, value)
    assert (date.year, date.month, date.day) == (1445, 9, 1)

# Reference dates (official Umm al-Qura / widely published)
REFERENCE = [
    ((1446, 1, 1), dt.date(2024, 7, 7)),
    ((1445, 9, 1), dt.date(2024, 3, 11)),    # 1 Ramadan 1445
    ((1445, 10, 1), dt.date(2024, 4, 10)),   # Eid al-Fitr 1445
    ((1444, 12, 10), dt.date(2023, 6, 28)),  # Eid al-Adha 1444
    ((1443, 1, 1), dt.date(2021, 8, 9)),
    ((1400, 1, 1), dt.date(1979, 11, 20)),
    ((1356, 1, 1), dt.date(1937, 3, 14)),
]


@pytest.mark.parametrize("endpoint,offset", [
    (SUPPORTED_RANGE[0], -1),
    (SUPPORTED_RANGE[1], 1),
])
def test_to_hijri_supported_range_immediate_neighbors(endpoint, offset):
    assert to_hijri(endpoint).to_gregorian() == endpoint
    outside = endpoint + dt.timedelta(days=offset)
    with pytest.raises(ValueError, match="outside supported range"):
        to_hijri(outside)

@pytest.mark.parametrize("h,g", REFERENCE)
def test_reference_roundtrip(h, g):
    assert to_gregorian(*h) == g
    assert to_hijri(g) == HijriDate(*h)

def test_every_day_roundtrip_whole_range():
    d, end = SUPPORTED_RANGE
    n = 0
    while d <= end:
        h = to_hijri(d)
        assert h.to_gregorian() == d
        d += dt.timedelta(days=1); n += 1
    assert n > 55000

def test_matches_independent_library():
    hc = pytest.importorskip("hijri_converter")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from hijri_converter import Gregorian, Hijri
        d, end = dt.date(1937, 3, 14), dt.date(2076, 12, 31)
        while d <= end:
            ref = Gregorian(d.year, d.month, d.day).to_hijri()
            assert tuple(to_hijri(d).__dict__.values()) == (ref.year, ref.month, ref.day), d
            d += dt.timedelta(days=7)

def test_month_lengths():
    # Whole supported range: the irregular months and years are named above, so
    # everything else has to be the usual 29/30 months and 353/354/355 years.
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        for m in range(1, 13):
            if (y, m) in KNOWN_IRREGULAR_MONTHS:
                continue
            assert month_length(y, m) in (29, 30), (y, m)
        if y not in KNOWN_IRREGULAR_YEARS:
            assert year_length(y) in (353, 354, 355), y


@pytest.mark.parametrize("year,month,day,next_year", [
    (1445, 8, 29, 1445), (1445, 9, 1, 1445), (1445, 9, 2, 1446),
    (1445, 10, 1, 1446), (1500, 9, 1, 1500),
])
def test_ramadan_countdown_example(year, month, day, next_year, capsys):
    import pathlib
    import runpy

    script = pathlib.Path(__file__).resolve().parent.parent / "examples" / "ramadan_countdown.py"
    main = runpy.run_path(str(script))["main"]
    on = to_gregorian(year, month, day)
    first = to_gregorian(next_year, 9, 1)
    assert main(on) == 0
    assert capsys.readouterr().out == (
        f"Ramadan {next_year}: {first.isoformat()} ({(first - on).days} days left)\n"
    )


def test_ramadan_countdown_example_range_end(capsys):
    import pathlib
    import runpy

    script = pathlib.Path(__file__).resolve().parent.parent / "examples" / "ramadan_countdown.py"
    main = runpy.run_path(str(script))["main"]
    assert main(SUPPORTED_RANGE[1]) == 1
    assert "outside the supported range" in capsys.readouterr().out


def test_quickstart_example(capsys):
    import pathlib
    import runpy

    script = pathlib.Path(__file__).resolve().parent.parent / "examples" / "quickstart.py"
    runpy.run_path(str(script))
    out = capsys.readouterr().out
    assert "back to Gregorian: 2024-03-11" in out
    assert "round-tripped 55991 days from 1924-08-01 to 2077-11-16" in out


def test_month_calendar_example(capsys):
    import pathlib
    import runpy

    script = pathlib.Path(__file__).resolve().parent.parent / "examples" / "month_calendar.py"
    print_month = runpy.run_path(str(script))["print_month"]
    print_month(1445, 9)
    out = capsys.readouterr().out
    assert "Mon Tue Wed Thu Fri Sat Sun" in out


def test_validation():
    assert is_valid(1445, 9, 29)
    assert not is_valid(1445, 13, 1)
    assert not is_valid(1445, 9, 0)
    assert not is_valid(1600, 1, 1)
    with pytest.raises(ValueError):
        HijriDate(1445, 13, 1)
    with pytest.raises(ValueError):
        to_hijri(dt.date(1900, 1, 1))
    with pytest.raises(ValueError):
        to_hijri(dt.date(2100, 1, 1))


@pytest.mark.parametrize("bad", ["2024-03-11", None])
def test_to_hijri_type(bad):
    with pytest.raises(TypeError, match="datetime.date"):
        to_hijri(bad)


@pytest.mark.parametrize("args", [
    ("1445", 9, 1),
    (None, 9, 1),
    (1445.0, 9, 1.5),
    (True, 9, 1),
])
def test_is_valid_returns_false_for_non_int_args(args):
    assert is_valid(*args) is False


@pytest.mark.parametrize("day", [1.0, 1.5])
def test_float_day_rejected(day):
    with pytest.raises(TypeError, match=r"^HijriDate\(\) day must be an int, got float$"):
        HijriDate(1445, 9, day)


_FIELDS = ("year", "month", "day")
_WRONG_TYPES = [("1", "str"), (1.0, "float"), (True, "bool"), (None, "NoneType")]


@pytest.mark.parametrize("field", _FIELDS)
@pytest.mark.parametrize("value, type_name", _WRONG_TYPES)
def test_to_gregorian_names_the_wrong_type(field, value, type_name):
    args = dict(year=1445, month=9, day=1)
    args[field] = value
    with pytest.raises(TypeError, match=rf"^to_gregorian\(\) {field} must be an int, got {type_name}$"):
        to_gregorian(**args)


@pytest.mark.parametrize("field", _FIELDS)
@pytest.mark.parametrize("value, type_name", _WRONG_TYPES)
def test_hijri_date_names_the_wrong_type_like_to_gregorian(field, value, type_name):
    args = dict(year=1445, month=9, day=1)
    args[field] = value
    with pytest.raises(TypeError, match=rf"^HijriDate\(\) {field} must be an int, got {type_name}$"):
        HijriDate(**args)


@pytest.mark.parametrize("args", [
    (1, 1, 1),        # year before the table
    (1445, 13, 1),    # month outside 1-12
    (1445, 0, 1),
    (1445, 9, 0),
    (1445, 9, 31),    # past the end of the month
])
def test_out_of_range_dates_still_raise_value_error(args):
    with pytest.raises(ValueError, match="Invalid or unsupported Hijri date"):
        to_gregorian(*args)
    with pytest.raises(ValueError, match="Invalid or unsupported Hijri date"):
        HijriDate(*args)


def test_int_day_still_builds_and_converts():
    h = HijriDate(1445, 9, 1)
    assert h.to_gregorian() == dt.date(2024, 3, 11)
    assert str(h) == "1445-09-01"

def test_formatting_and_names():
    h = to_hijri(dt.date(2024, 3, 11))
    assert h.format() == "1 Ramadan 1445 AH"
    assert h.format("ar") == "1 رمضان 1445 هـ"
    assert h.format("ar", arabic_digits=True) == "١ رمضان ١٤٤٥ هـ"
    assert h.weekday_name_en == "Monday" and h.weekday_name_ar == "الاثنين"
    assert str(h) == "1445-09-01"

@pytest.mark.parametrize("lang", ["fr", "EN", "", "ar_EG"])
def test_format_lang_rejects_unsupported_values(lang):
    with pytest.raises(ValueError) as error:
        HijriDate(1445, 9, 1).format(lang)

    message = str(error.value)
    assert repr(lang) in message
    assert "'en'" in message
    assert "'ar'" in message


@pytest.mark.parametrize("arabic_digits", ["no", "False", 1, None])
def test_format_rejects_non_bool_arabic_digits(arabic_digits):
    with pytest.raises(TypeError) as error:
        HijriDate(1445, 9, 1).format("ar", arabic_digits=arabic_digits)

    message = str(error.value)
    assert "arabic_digits must be a bool" in message
    assert type(arabic_digits).__name__ in message


@pytest.mark.parametrize(
    "lang, arabic_digits, expected",
    [
        ("en", False, "1 Ramadan 1445 AH"),
        ("ar", False, "1 رمضان 1445 هـ"),
        ("en", True, "١ Ramadan ١٤٤٥ AH"),
        ("ar", True, "١ رمضان ١٤٤٥ هـ"),
    ],
)
def test_format_lang_preserves_supported_output(lang, arabic_digits, expected):
    assert HijriDate(1445, 9, 1).format(lang, arabic_digits=arabic_digits) == expected


def test_datetime_and_ordering():
    assert to_hijri(dt.datetime(2024, 7, 7, 23, 59)) == HijriDate(1446, 1, 1)
    assert HijriDate(1445, 9, 1) < HijriDate(1446, 1, 1)

# --- Calendar-shape invariants (issue #4) -------------------------------------
# The month table is published Umm al-Qura data. Pre-1356 AH entries are
# historical and occasionally irregular (28 or 31 days), and a handful of later
# years are 353/356 days. Those values are documented in shamy_hijri/_data.py
# and must not be changed quietly. We therefore assert:
#   1. month lengths always sum to the year length, over the entire range;
#   2. every month is 29/30 and every year 354/355 EXCEPT for the known
#      irregular entries listed below. Any NEW deviation fails the test.
FIRST_YEAR, LAST_YEAR = 1343, 1500
KNOWN_IRREGULAR_MONTHS = {
    (1343, 9), (1345, 5), (1345, 8), (1348, 11),
    (1348, 12), (1349, 10), (1349, 11), (1364, 8),
}
KNOWN_IRREGULAR_YEARS = {1343: 356, 1344: 353, 1349: 356, 1356: 353, 1401: 353}


def test_month_lengths_sum_to_year_length_whole_range():
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        assert sum(month_length(y, m) for m in range(1, 13)) == year_length(y), y


def test_month_lengths_are_29_or_30_except_known_irregular():
    seen_irregular = set()
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        for m in range(1, 13):
            length = month_length(y, m)
            if length in (29, 30):
                continue
            seen_irregular.add((y, m))
            assert length in (28, 31), (y, m, length)
    assert seen_irregular == KNOWN_IRREGULAR_MONTHS


def test_year_lengths_are_354_or_355_except_known_irregular():
    seen_irregular = {}
    for y in range(FIRST_YEAR, LAST_YEAR + 1):
        length = year_length(y)
        if length in (354, 355):
            continue
        seen_irregular[y] = length
    assert seen_irregular == KNOWN_IRREGULAR_YEARS


def test_year_length_distribution_matches_documentation():
    # The README API table, the README range section and the year_length()
    # docstring all state 353-356 with these years named. Pin the counts, so a
    # change to the table fails here instead of only in the docs (#104).
    from collections import Counter

    counts = Counter(year_length(y) for y in range(FIRST_YEAR, LAST_YEAR + 1))
    assert counts == {353: 3, 354: 95, 355: 58, 356: 2}
    assert year_length(1343) == year_length(1349) == 356


def test_year_length_documents_real_range():
    # The documentation is the thing #104 reported as wrong, so read it too:
    # both places a caller looks must keep the 353-356 range and name the years.
    import pathlib

    readme = (pathlib.Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    sources = {"README.md": readme, "year_length() docstring": year_length.__doc__ or ""}
    for name, raw in sources.items():
        text = " ".join(raw.split())  # the docstring wraps mid-sentence
        assert "353-356" in text, name
        assert "353 in 1344, 1356 and 1401" in text, name
        assert "356 in 1343 and 1349" in text, name


@pytest.mark.parametrize("year", [FIRST_YEAR - 1, LAST_YEAR + 1])
def test_year_length_range(year):
    with pytest.raises(ValueError, match="year"):
        year_length(year)


def test_year_length_range_boundaries():
    assert year_length(FIRST_YEAR) in (353, 354, 355, 356)
    assert year_length(LAST_YEAR) in (353, 354, 355, 356)


def test_from_iso_parses_and_roundtrips():
    assert HijriDate.from_iso("1445-09-01") == HijriDate(1445, 9, 1)
    d, end = SUPPORTED_RANGE
    while d <= end:
        h = to_hijri(d)
        assert HijriDate.from_iso(h.isoformat()) == h
        d += dt.timedelta(days=1)

@pytest.mark.parametrize("value", [
    "1445-9-1", "14450901", "1445/09/01", "1445-09-01T00:00", "", " 1445-09-01",
    "1445-09-01\n", "abcd-ef-gh", "1445-09-0x", "١٤٤٥-٠٩-٠١",
    "1445-09-31", "1445-13-01", "1445-09-00", "1600-01-01",
])
def test_from_iso_rejects_invalid(value):
    with pytest.raises(ValueError):
        HijriDate.from_iso(value)

def test_add_days_crosses_month_end():
    d = HijriDate(1445, 9, month_length(1445, 9))
    assert d.add_days(1) == HijriDate(1445, 10, 1)

def test_add_days_backwards_across_year_start():
    d = HijriDate(1446, 1, 1)
    assert d.add_days(-1) == HijriDate(1445, 12, month_length(1445, 12))

def test_add_days_zero_returns_equal_date():
    d = HijriDate(1445, 9, 15)
    assert d.add_days(0) == d

def test_add_days_forward_outside_supported_range_raises():
    with pytest.raises(ValueError):
        HijriDate(1500, 12, 1).add_days(60)

@pytest.mark.parametrize("n", [10**9, -(10**9), 2**31, 10**30])
def test_add_days_huge_n_raises_value_error(n):
    with pytest.raises(ValueError, match=r"outside supported range 1924-08-01\.\.2077-11-16"):
        HijriDate(1445, 9, 1).add_days(n)


def test_add_days_backward_outside_supported_range_raises():
    with pytest.raises(ValueError):
        HijriDate(1343, 1, 1).add_days(-1)

def test_add_days_rejects_bool_and_non_int():
    d = HijriDate(1445, 9, 15)
    for bad in (True, False, 1.5):
        with pytest.raises(TypeError, match=r"add_days\(\) n must be an int"):
            d.add_days(bad)  # type: ignore[arg-type]
    assert d.add_days(0) == HijriDate(1445, 9, 15)
    assert d.add_days(1) == HijriDate(1445, 9, 16)
    assert d.add_days(-1) == HijriDate(1445, 9, 14)


def test_weekday():
    assert HijriDate(1445, 9, 1).weekday() == 0
    first, last = SUPPORTED_RANGE
    assert to_hijri(first).weekday() == first.weekday()
    assert to_hijri(last).weekday() == last.weekday()

@pytest.mark.parametrize(
    "month, day, en_plain, en_ar_digits, ar_plain, ar_ar_digits",
    [
        (1, 3, "3 Muharram 1445 AH", "٣ Muharram ١٤٤٥ AH", "3 محرم 1445 هـ", "٣ محرم ١٤٤٥ هـ"),
        (2, 10, "10 Safar 1445 AH", "١٠ Safar ١٤٤٥ AH", "10 صفر 1445 هـ", "١٠ صفر ١٤٤٥ هـ"),
        (3, 14, "14 Rabi' al-awwal 1445 AH", "١٤ Rabi' al-awwal ١٤٤٥ AH", "14 ربيع الأول 1445 هـ", "١٤ ربيع الأول ١٤٤٥ هـ"),
        (4, 21, "21 Rabi' al-thani 1445 AH", "٢١ Rabi' al-thani ١٤٤٥ AH", "21 ربيع الآخر 1445 هـ", "٢١ ربيع الآخر ١٤٤٥ هـ"),
        (5, 5, "5 Jumada al-awwal 1445 AH", "٥ Jumada al-awwal ١٤٤٥ AH", "5 جمادى الأولى 1445 هـ", "٥ جمادى الأولى ١٤٤٥ هـ"),
        (6, 18, "18 Jumada al-thani 1445 AH", "١٨ Jumada al-thani ١٤٤٥ AH", "18 جمادى الآخرة 1445 هـ", "١٨ جمادى الآخرة ١٤٤٥ هـ"),
        (7, 27, "27 Rajab 1445 AH", "٢٧ Rajab ١٤٤٥ AH", "27 رجب 1445 هـ", "٢٧ رجب ١٤٤٥ هـ"),
        (8, 8, "8 Sha'ban 1445 AH", "٨ Sha'ban ١٤٤٥ AH", "8 شعبان 1445 هـ", "٨ شعبان ١٤٤٥ هـ"),
        (9, 1, "1 Ramadan 1445 AH", "١ Ramadan ١٤٤٥ AH", "1 رمضان 1445 هـ", "١ رمضان ١٤٤٥ هـ"),
        (10, 19, "19 Shawwal 1445 AH", "١٩ Shawwal ١٤٤٥ AH", "19 شوال 1445 هـ", "١٩ شوال ١٤٤٥ هـ"),
        (11, 25, "25 Dhu al-Qi'dah 1445 AH", "٢٥ Dhu al-Qi'dah ١٤٤٥ AH", "25 ذو القعدة 1445 هـ", "٢٥ ذو القعدة ١٤٤٥ هـ"),
        (12, 29, "29 Dhu al-Hijjah 1445 AH", "٢٩ Dhu al-Hijjah ١٤٤٥ AH", "29 ذو الحجة 1445 هـ", "٢٩ ذو الحجة ١٤٤٥ هـ"),
    ],
)
def test_format_every_month_1445(month, day, en_plain, en_ar_digits, ar_plain, ar_ar_digits):
    d = HijriDate(1445, month, day)
    assert d.format("en", arabic_digits=False) == en_plain
    assert d.format("en", arabic_digits=True) == en_ar_digits
    assert d.format("ar", arabic_digits=False) == ar_plain
    assert d.format("ar", arabic_digits=True) == ar_ar_digits

def test_year_rollover_1445_to_1446():
    last_day = month_length(1445, 12)
    assert last_day == 30
    last_greg = to_gregorian(1445, 12, last_day)
    assert last_greg == dt.date(2024, 7, 6)
    assert to_hijri(last_greg + dt.timedelta(days=1)) == HijriDate(1446, 1, 1)

def test_today_matches_to_hijri_of_date_today():
    before = dt.date.today()
    result = today()
    after = dt.date.today()
    assert result in (to_hijri(before), to_hijri(after))


def test_today_returns_hijri_date_that_roundtrips():
    h = today()
    assert isinstance(h, HijriDate)
    assert to_hijri(h.to_gregorian()) == h


def test_repr():
    expected = "HijriDate(year=1445, month=9, day=1)"
    assert repr(HijriDate(1445, 9, 1)) == expected
    assert repr(to_hijri(dt.date(2024, 3, 11))) == expected


@pytest.mark.parametrize(
    "fn,args",
    [
        (month_length, (1445, 0)),
        (month_length, (1445, 13)),
        (month_length, (1342, 1)),
        (month_length, (1501, 1)),
        (year_length, (1342,)),
        (year_length, (1501,)),
    ],
)
def test_out_of_range_lengths(fn, args):
    with pytest.raises(ValueError):
        fn(*args)


@pytest.mark.parametrize(
    "year,month",
    [
        (1447, True),
        (1447, False),
        (1447, "9"),
        (True, 1),
        ("1447", 1),
    ],
)
def test_month_length_rejects_bool_and_non_int(year, month):
    with pytest.raises(TypeError):
        month_length(year, month)


@pytest.mark.parametrize("year", ["1445", 1445.0, True])
def test_year_length_rejects_bool_and_non_int(year):
    with pytest.raises(TypeError, match="year must be int"):
        year_length(year)


def test_supported_range():
    assert SUPPORTED_RANGE == (dt.date(1924, 8, 1), dt.date(2077, 11, 16))
    assert to_hijri(SUPPORTED_RANGE[0]) == HijriDate(1343, 1, 1)
    assert to_hijri(SUPPORTED_RANGE[1]) == HijriDate(1500, 12, month_length(1500, 12))


def test_hijri_date_hash_and_equality():
    d1 = HijriDate(1445, 9, 1)
    d2 = HijriDate(1445, 9, 1)
    d3 = HijriDate(1445, 9, 2)
    assert hash(d1) == hash(d2)
    assert len({d1, d2}) == 1
    assert {d1: "ramadan"}[d2] == "ramadan"
    assert d1 != d3


def test_key_dates_example_matches_readme_and_calendar(capsys):
    import pathlib
    import runpy

    root = pathlib.Path(__file__).resolve().parent.parent
    main = runpy.run_path(str(root / "examples" / "key_dates.py"))["main"]
    main()
    table = capsys.readouterr().out
    assert table.strip() in (root / "README.md").read_text(encoding="utf-8")
    rows = table.splitlines()[2:]
    assert len(rows) == 6
    for year, row in zip(range(1445, 1451), rows):
        cells = [cell.strip() for cell in row.strip("|").split("|")]
        assert cells[0] == str(year)
        expected = [to_gregorian(year, month, day).isoformat()
                    for month, day in [(9, 1), (10, 1), (12, 10)]]
        assert cells[1:] == expected


def test_example_age_in_hijri_cli():
    import pathlib
    import subprocess
    import sys

    script = pathlib.Path(__file__).resolve().parent.parent / "examples" / "age_in_hijri.py"

    # Default run (no arguments) uses the built-in sample date.
    res_default = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert res_default.returncode == 0, res_default.stderr
    assert "Birth date: 1995-07-15" in res_default.stdout
    assert "Hijri age:" in res_default.stdout

    # Explicit YYYY-MM-DD argument.
    res_arg = subprocess.run([sys.executable, str(script), "2000-01-01"], capture_output=True, text=True)
    assert res_arg.returncode == 0, res_arg.stderr
    assert "Birth date: 2000-01-01" in res_arg.stdout
    assert "Hijri age:" in res_arg.stdout

    # Birth date after today fails with a clear error.
    future = (dt.date.today() + dt.timedelta(days=1)).isoformat()
    res_future = subprocess.run([sys.executable, str(script), future], capture_output=True, text=True)
    assert res_future.returncode != 0
    assert "future" in res_future.stderr.lower()

def test_to_hijri_datetime_uses_date_part():
    moment = dt.datetime(2024, 3, 11, 23, 59)
    assert to_hijri(moment) == to_hijri(dt.date(2024, 3, 11))
    assert to_hijri(moment) == HijriDate(1445, 9, 1)


def test_hijri_date_sub_same_date_is_zero():
    d = HijriDate(1445, 9, 1)
    diff = d - d
    assert isinstance(diff, dt.timedelta)
    assert diff.days == 0


def test_hijri_date_sub_across_month_and_year_end():
    month_end = HijriDate(1445, 9, month_length(1445, 9))
    next_month = HijriDate(1445, 10, 1)
    assert (next_month - month_end).days == 1
    assert (month_end - next_month).days == -1

    year_end = HijriDate(1445, 12, month_length(1445, 12))
    next_year = HijriDate(1446, 1, 1)
    assert (next_year - year_end).days == 1
    assert (year_end - next_year).days == -1


@pytest.mark.parametrize("other", [dt.date(2024, 3, 11), 1, "1445-09-01"])
def test_hijri_date_sub_rejects_non_hijri_date(other):
    with pytest.raises(TypeError):
        HijriDate(1445, 9, 1) - other  # type: ignore[operator]


@pytest.mark.parametrize("days", [-400, -30, -1, 0, 1, 30, 400])
def test_shift_and_timedelta_match_gregorian(days):
    h = HijriDate(1445, 9, 1)
    expected = to_hijri(h.to_gregorian() + dt.timedelta(days=days))
    delta = dt.timedelta(days=days)
    assert h.shift(days) == expected
    assert h + delta == expected
    assert delta + h == expected
    assert h - (-delta) == expected


def test_shift_year_loop_and_range_endpoints():
    start = HijriDate(1445, 1, 1)
    year_days = year_length(1445)
    cur = start
    for step in range(1, year_days + 1):
        cur = cur.shift(1)
        expected = to_hijri(start.to_gregorian() + dt.timedelta(days=step))
        assert cur == expected == start.shift(step) == start + dt.timedelta(days=step)
    assert cur == HijriDate(1446, 1, 1)
    for step in range(year_days - 1, -1, -1):
        cur = cur.shift(-1)
        expected = to_hijri(start.to_gregorian() + dt.timedelta(days=step))
        assert cur == expected == HijriDate(1446, 1, 1) - dt.timedelta(days=year_days - step)
    assert cur == start

    assert to_hijri(SUPPORTED_RANGE[0] + dt.timedelta(days=1)).shift(-1) == to_hijri(SUPPORTED_RANGE[0])
    assert to_hijri(SUPPORTED_RANGE[1] - dt.timedelta(days=1)).shift(1) == to_hijri(SUPPORTED_RANGE[1])


def test_sub_and_subday_timedelta():
    h1, h2 = HijriDate(1445, 9, 1), HijriDate(1445, 10, 1)
    diff = h2 - h1
    assert isinstance(diff, dt.timedelta) and diff == dt.timedelta(days=30)
    assert h2 - diff == h1 and h1 + diff == h2

    g = h1.to_gregorian()
    for delta in (dt.timedelta(hours=12), dt.timedelta(hours=-1), dt.timedelta(days=1, hours=18)):
        assert h1 + delta == to_hijri(g + delta)
        assert h1 - delta == to_hijri(g - delta)


@pytest.mark.parametrize(
    "start,days",
    [
        (to_hijri(SUPPORTED_RANGE[0]), -1),
        (to_hijri(SUPPORTED_RANGE[1]), 1),
        (HijriDate(1445, 9, 1), 10_000_000),
        (HijriDate(1445, 9, 1), -10_000_000),
    ],
)
def test_shift_and_timedelta_out_of_range(start, days):
    for op in (
        lambda: start.shift(days),
        lambda: start + dt.timedelta(days=days),
        lambda: start - dt.timedelta(days=-days),
    ):
        with pytest.raises(ValueError, match="outside supported range"):
            op()


def test_shift_huge_int_and_invalid_types():
    h = HijriDate(1445, 9, 1)
    for days in (10**5000, -(10**5000)):
        with pytest.raises(ValueError, match="outside supported range"):
            h.shift(days)
    for bad in (True, False, 1.5, "1", None):
        with pytest.raises(TypeError):
            h.shift(bad)  # type: ignore[arg-type]
    for bad_op in (1, "1", dt.date(2024, 3, 11), HijriDate(1445, 9, 2)):
        with pytest.raises(TypeError):
            h + bad_op  # type: ignore[operator]
        with pytest.raises(TypeError):
            bad_op + h  # type: ignore[operator]
    assert h.__add__(1) is NotImplemented  # type: ignore[operator]
    assert h.__radd__(1) is NotImplemented  # type: ignore[operator]
    assert h.__sub__(1) is NotImplemented  # type: ignore[operator]
@pytest.mark.parametrize(
    "argv,expected",
    [
        (["1445-09-01"], "2024-03-11\n"),
        (["--gregorian", "2024-03-11"], "1445-09-01\n"),
    ],
)
def test_cli_converts_dates(argv, expected, capsys):
    from shamy_hijri.__main__ import main

    assert main(argv) == 0
    captured = capsys.readouterr()
    assert captured.out == expected
    assert captured.err == ""


@pytest.mark.parametrize(
    "argv,expected",
    [
        (["1445-09-01", "1445-09-02"], "2024-03-11\n2024-03-12\n"),
        (["--gregorian", "2024-03-11", "--gregorian", "2024-03-12"], "1445-09-01\n1445-09-02\n"),
    ],
)
def test_cli_converts_multiple_dates_in_order(argv, expected, capsys):
    from shamy_hijri.__main__ import main

    assert main(argv) == 0
    captured = capsys.readouterr()
    assert captured.out == expected
    assert captured.err == ""


def test_cli_today_and_help(capsys):
    from shamy_hijri.__main__ import main

    before = dt.date.today()
    code = main(["--today"])
    after = dt.date.today()
    assert code == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    valid = {
        f"{to_hijri(d).isoformat()} ({to_hijri(d).format()}) / {d.isoformat()}\n"
        for d in (before, after)
    }
    assert captured.out in valid

    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert "usage:" in captured.out.lower()
    assert captured.err == ""


def test_cli_json_hijri_to_gregorian(capsys):
    from shamy_hijri.__main__ import main

    assert main(["1445-09-01", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == '{"hijri": "1445-09-01", "gregorian": "2024-03-11"}\n'
    obj = json.loads(captured.out)
    assert list(obj) == ["hijri", "gregorian"]
    assert obj == {"hijri": "1445-09-01", "gregorian": "2024-03-11"}


def test_cli_json_gregorian_to_hijri(capsys):
    from shamy_hijri.__main__ import main

    assert main(["--gregorian", "2024-03-11", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    obj = json.loads(captured.out)
    assert list(obj) == ["hijri", "gregorian"]
    assert obj == {"hijri": "1445-09-01", "gregorian": "2024-03-11"}


def test_cli_json_multiple_hijri_dates(capsys):
    from shamy_hijri.__main__ import main

    assert main(["1445-09-01", "1445-10-01", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    lines = captured.out.splitlines()
    assert [json.loads(line) for line in lines] == [
        {"hijri": "1445-09-01", "gregorian": "2024-03-11"},
        {"hijri": "1445-10-01", "gregorian": "2024-04-10"},
    ]


def test_cli_json_multiple_gregorian_dates(capsys):
    from shamy_hijri.__main__ import main

    assert main(["--gregorian", "2024-03-11", "--gregorian", "2024-04-10", "--json"]) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    lines = captured.out.splitlines()
    assert [json.loads(line) for line in lines] == [
        {"hijri": "1445-09-01", "gregorian": "2024-03-11"},
        {"hijri": "1445-10-01", "gregorian": "2024-04-10"},
    ]


def test_cli_json_today(capsys):
    from shamy_hijri.__main__ import main

    before = dt.date.today()
    assert main(["--today", "--json"]) == 0
    after = dt.date.today()
    captured = capsys.readouterr()
    assert captured.err == ""
    obj = json.loads(captured.out)
    assert list(obj) == ["hijri", "gregorian"]
    valid = [
        {
            "hijri": to_hijri(d).isoformat(),
            "gregorian": d.isoformat(),
        }
        for d in (before, after)
    ]
    assert obj in valid


def test_cli_json_shape_is_the_same_for_today_and_a_conversion(capsys):
    from shamy_hijri.__main__ import main

    assert main(["1445-09-01", "--json"]) == 0
    conversion = json.loads(capsys.readouterr().out)
    assert main(["--today", "--json"]) == 0
    today = json.loads(capsys.readouterr().out)
    assert list(conversion) == ["hijri", "gregorian"]
    assert set(today) == set(conversion)
    assert list(today) == list(conversion)


def test_cli_non_json_output_unchanged(capsys):
    from shamy_hijri.__main__ import main

    assert main(["1445-09-01"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "2024-03-11\n"
    assert captured.err == ""

    assert main(["--gregorian", "2024-03-11"]) == 0
    captured = capsys.readouterr()
    assert captured.out == "1445-09-01\n"
    assert captured.err == ""


def test_cli_json_error_is_plain_text_on_stderr(capsys):
    from shamy_hijri.__main__ import main

    assert main(["not-a-date", "--json"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error:")
    assert "invalid hijri iso date" in captured.err.lower()


def test_cli_version(capsys):
    from shamy_hijri import __version__
    from shamy_hijri.__main__ import main

    with pytest.raises(SystemExit) as exc:
        main(["--version"], prog="python -m shamy_hijri")

    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert captured.out == f"python -m shamy_hijri {__version__}\n"
    assert captured.err == ""

    # The installed console script names itself, so usage and --version match what was typed.
    with pytest.raises(SystemExit):
        main(["--version"], prog="shamy-hijri")
    assert capsys.readouterr().out == f"shamy-hijri {__version__}\n"


def test_the_installed_console_script_runs():
    """The script pyproject declares has to exist after an install and answer to its own name."""
    import pathlib
    import subprocess
    import sys

    from shamy_hijri import __version__

    bindir = pathlib.Path(sys.executable).parent
    script = next((p for p in (bindir / "shamy-hijri", bindir / "shamy-hijri.exe") if p.exists()), None)
    if script is None:
        pytest.skip("the package is not installed here, so there is no console script to run")

    version = subprocess.run([str(script), "--version"], capture_output=True, text=True)
    assert version.returncode == 0
    assert version.stdout.strip() == f"shamy-hijri {__version__}"

    convert = subprocess.run([str(script), "1445-09-01"], capture_output=True, text=True)
    assert convert.returncode == 0
    assert convert.stdout == "2024-03-11\n"


@pytest.mark.parametrize(
    "argv0,expected",
    [
        ("/usr/local/bin/shamy-hijri", "shamy-hijri"),
        ("/usr/local/bin/python3.12", "python -m shamy_hijri"),
        ("/usr/lib/python3.12/shamy_hijri/__main__.py", "python -m shamy_hijri"),
        ("", "python -m shamy_hijri"),
    ],
)
def test_cli_names_itself_the_way_it_was_invoked(argv0, expected, monkeypatch):
    from shamy_hijri.__main__ import _prog

    monkeypatch.setattr("sys.argv", [argv0])
    assert _prog() == expected


def test_the_console_script_is_declared():
    """`pip install shamy-hijri` has to put a `shamy-hijri` command on the path."""
    import pathlib
    import re

    from shamy_hijri.__main__ import main

    pyproject = (pathlib.Path(__file__).resolve().parent.parent / "pyproject.toml").read_text(encoding="utf-8")
    assert re.search(r'^shamy-hijri = "shamy_hijri\.__main__:main"$', pyproject, re.MULTILINE)
    assert callable(main)


def test_the_docstring_examples_run():
    """The package docstring is the API reference's front page; its examples have to run."""
    import doctest

    import shamy_hijri

    assert doctest.testmod(shamy_hijri).failed == 0


def test_the_module_runs_as_a_script():
    """The README documents `python -m shamy_hijri`, so run it that way, not just main()."""
    import subprocess
    import sys

    from shamy_hijri import __version__

    res = subprocess.run([sys.executable, "-m", "shamy_hijri", "--version"],
                         capture_output=True, text=True)
    assert res.returncode == 0
    assert res.stdout.strip() == f"python -m shamy_hijri {__version__}"


@pytest.mark.parametrize(
    "argv,expected",
    [
        (["not-a-date"], ("invalid hijri iso date",)),
        ([""], ("invalid hijri iso date",)),
        (["-1445-09-01"], ("unrecognized arguments", "invalid hijri iso date")),
        (["1445-09-31"], ("invalid or unsupported hijri date",)),
        (["1600-01-01"], ("invalid or unsupported hijri date",)),
        (["--gregorian", "20240311"], ("invalid gregorian iso date",)),
        (["--gregorian", ""], ("invalid gregorian iso date",)),
        (["--gregorian", "-2024-03-11"], ("expected one argument", "invalid gregorian iso date")),
        (["--gregorian", "2023-02-29"], ("invalid gregorian date '2023-02-29'",)),
        (["--gregorian", "1900-01-01"], ("outside supported range",)),
        (["--gregorian", "bad", "--gregorian", "2024-03-11"], ("invalid gregorian iso date",)),
        (["--today", "--today"], ("only be specified once",)),
        ([], ("exactly one",)),
        (["", "--today"], ("exactly one",)),
        (["--today", "--gregorian", "2024-03-11"], ("exactly one",)),
        (["1445-09-01", "--gregorian", "2024-03-11"], ("exactly one",)),
        (["--tod"], ("unrecognized arguments",)),
        (["--unknown"], ("unrecognized arguments",)),
    ],
)
def test_cli_invalid_or_out_of_range_returns_exit_code_1(argv, expected, capsys):
    from shamy_hijri.__main__ import main

    assert main(argv) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    err = captured.err.lower()
    assert any(fragment in err for fragment in expected)


@pytest.mark.parametrize(
    "argv",
    [
        ["1445-09-01", "extra"],
        ["1445-09-01", "extra", "--json"],
        ["--gregorian", "2024-03-11", "--gregorian", "1900-01-01"],
        ["--gregorian", "2024-03-11", "--gregorian", "1900-01-01", "--json"],
    ],
)
def test_cli_prints_nothing_when_one_argument_fails(argv, capsys):
    from shamy_hijri.__main__ import main

    assert main(argv) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith("error: ")


def test_readme_json_examples_match_the_cli(capsys):
    # A reader copies the JSON section from the README, so run every command it
    # shows and compare the printed lines; the docs cannot drift from the CLI (#101).
    import pathlib

    from shamy_hijri.__main__ import main

    readme = (pathlib.Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")
    assert "### JSON output" in readme
    section = readme.split("### JSON output", 1)[1].split("## Examples", 1)[0]
    block = section.split("```bash", 1)[1].split("```", 1)[0]

    cases, expected = [], []
    for line in block.strip("\n").splitlines():
        if line.startswith("$ shamy-hijri "):
            cases.append(line[len("$ "):].split())
            expected.append([])
        elif line.strip():
            expected[-1].append(line)

    assert len(cases) == 3
    for argv, want in zip(cases, expected):
        assert argv[0] == "shamy-hijri" and "--json" in argv, argv
        assert main(argv[1:]) == 0
        captured = capsys.readouterr()
        assert captured.err == ""
        assert captured.out.splitlines() == want, argv
