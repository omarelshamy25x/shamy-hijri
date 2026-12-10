"""Core Umm al-Qura conversion logic (pure Python, no dependencies)."""
from __future__ import annotations

import bisect
import datetime as _dt
import re
from dataclasses import dataclass
from itertools import accumulate
from typing import Union, overload

from ._data import EPOCH_ISO, FIRST_YEAR, LAST_YEAR, LENGTHS

MONTHS_AR = ("محرم", "صفر", "ربيع الأول", "ربيع الآخر", "جمادى الأولى", "جمادى الآخرة",
             "رجب", "شعبان", "رمضان", "شوال", "ذو القعدة", "ذو الحجة")
MONTHS_EN = ("Muharram", "Safar", "Rabi' al-awwal", "Rabi' al-thani", "Jumada al-awwal",
             "Jumada al-thani", "Rajab", "Sha'ban", "Ramadan", "Shawwal",
             "Dhu al-Qi'dah", "Dhu al-Hijjah")
# index = datetime.weekday() (Monday=0)
WEEKDAYS_AR = ("الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد")
WEEKDAYS_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

_EPOCH = _dt.date.fromisoformat(EPOCH_ISO).toordinal()
_LEN = [28 + int(c) for c in LENGTHS]
_STARTS = [_EPOCH] + [_EPOCH + s for s in accumulate(_LEN)]  # month start ordinals
_END = _STARTS[-1] - 1  # last supported day (ordinal)

SUPPORTED_RANGE = (_dt.date.fromordinal(_STARTS[0]), _dt.date.fromordinal(_END))
_ISO_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")


def _month_index(year: int, month: int) -> int:
    if not (1 <= month <= 12) or not (FIRST_YEAR <= year <= LAST_YEAR):
        raise ValueError(f"Hijri month out of supported range: {year}-{month}")
    return (year - FIRST_YEAR) * 12 + month - 1


def month_length(year: int, month: int) -> int:
    """Return the number of days in an Umm al-Qura month for ``year`` and ``month``.

    Raises TypeError if ``year`` or ``month`` is not an ``int`` (including ``bool``),
    and ValueError if the year or month is outside the supported range.
    """
    if not (type(year) is int and type(month) is int):
        raise TypeError("year and month must be int")
    return _LEN[_month_index(year, month)]


def year_length(year: int) -> int:
    """Return the days in an Umm al-Qura year, or raise ValueError outside the supported range.

    A supported year is 353-356 days long: 354 or 355 in most years, 353 in
    1344, 1356 and 1401, and 356 in 1343 and 1349.
    """
    if type(year) is not int:
        raise TypeError("year must be int")
    if not (FIRST_YEAR <= year <= LAST_YEAR):
        raise ValueError(f"Hijri year out of supported range {FIRST_YEAR}-{LAST_YEAR}: {year}")
    return sum(month_length(year, m) for m in range(1, 13))


def is_valid(year: int, month: int, day: int) -> bool:
    """Check whether the integer fields form a supported Umm al-Qura date."""
    if not all(type(v) is int for v in (year, month, day)):
        return False
    try:
        return 1 <= day <= month_length(year, month)
    except ValueError:
        return False


def _check_field_types(caller: str, year, month, day) -> None:
    """Raise TypeError naming the first field that is not an int (bool does not count)."""
    for name, value in (("year", year), ("month", month), ("day", day)):
        if type(value) is not int:
            raise TypeError(f"{caller} {name} must be an int, got {type(value).__name__}")


@dataclass(frozen=True, order=True)
class HijriDate:
    """Immutable Umm al-Qura Hijri date, validated on construction.

    Raises TypeError when a field is not an int, and ValueError for invalid or unsupported dates.
    """

    year: int
    month: int
    day: int

    def __post_init__(self):
        _check_field_types("HijriDate()", self.year, self.month, self.day)
        if not is_valid(self.year, self.month, self.day):
            raise ValueError(f"Invalid or unsupported Hijri date: {self.year}-{self.month}-{self.day}")

    def to_gregorian(self) -> _dt.date:
        """Convert this Hijri date to the corresponding datetime.date."""
        return to_gregorian(self.year, self.month, self.day)

    @classmethod
    def from_gregorian(cls, d: _dt.date) -> "HijriDate":
        """Construct a HijriDate from a datetime.date or datetime.datetime."""
        return to_hijri(d)

    @classmethod
    def from_iso(cls, value: str) -> "HijriDate":
        """Parse 'YYYY-MM-DD' as produced by isoformat(); raise ValueError otherwise."""
        m = _ISO_RE.fullmatch(value) if isinstance(value, str) else None
        if m is None:
            raise ValueError(f"Invalid Hijri ISO date: {value!r}")
        return cls(int(m.group(1)), int(m.group(2)), int(m.group(3)))

    @property
    def month_name_ar(self) -> str:
        """Arabic month name, such as 'رمضان'."""
        return MONTHS_AR[self.month - 1]

    @property
    def month_name_en(self) -> str:
        """English month name, such as 'Ramadan'."""
        return MONTHS_EN[self.month - 1]

    @property
    def weekday_name_ar(self) -> str:
        """Arabic weekday name, such as 'الاثنين'."""
        return WEEKDAYS_AR[self.to_gregorian().weekday()]

    @property
    def weekday_name_en(self) -> str:
        """English weekday name, such as 'Monday'."""
        return WEEKDAYS_EN[self.to_gregorian().weekday()]

    def weekday(self) -> int:
        """Day of the week as an integer, where Monday is 0 and Sunday is 6."""
        return self.to_gregorian().weekday()

    def isoformat(self) -> str:
        """Format as 'YYYY-MM-DD'."""
        return f"{self.year:04d}-{self.month:02d}-{self.day:02d}"

    def shift(self, days: int) -> "HijriDate":
        """Return a new HijriDate shifted by ``days``; negative days go backwards.

        Raises TypeError if ``days`` is not an ``int`` (including ``bool``), and
        ValueError if the shifted date falls outside the supported range.
        """
        if isinstance(days, bool) or not isinstance(days, int):
            raise TypeError(f"shift() days must be an int, got {type(days).__name__}")
        target = self.to_gregorian().toordinal() + days
        if not (_STARTS[0] <= target <= _END):
            raise ValueError(
                f"Date shifted from {self} is outside supported range "
                f"{SUPPORTED_RANGE[0]}..{SUPPORTED_RANGE[1]}"
            )
        return _from_ordinal(target)

    def add_days(self, n: int) -> "HijriDate":
        """A new HijriDate n days away; negative n goes backwards.

        Raises ValueError outside the supported range, like to_hijri does."""
        if isinstance(n, bool) or not isinstance(n, int):
            raise TypeError(f"add_days() n must be an int, got {type(n).__name__}")
        return self.shift(n)

    def __add__(self, delta: _dt.timedelta) -> "HijriDate":
        """Return a new HijriDate shifted forward by a datetime.timedelta."""
        if not isinstance(delta, _dt.timedelta):
            return NotImplemented
        return self.shift(delta.days)

    def __radd__(self, delta: _dt.timedelta) -> "HijriDate":
        """Support datetime.timedelta + HijriDate."""
        return self.__add__(delta)

    @overload
    def __sub__(self, other: "HijriDate") -> _dt.timedelta: ...

    @overload
    def __sub__(self, other: _dt.timedelta) -> "HijriDate": ...

    def __sub__(
        self, other: Union["HijriDate", _dt.timedelta]
    ) -> Union[_dt.timedelta, "HijriDate"]:
        """Return the difference between two Hijri dates, or shift backwards by a timedelta."""
        if isinstance(other, HijriDate):
            return self.to_gregorian() - other.to_gregorian()
        if isinstance(other, _dt.timedelta):
            return self.shift(-other.days)
        return NotImplemented

    def format(self, lang: str = "en", arabic_digits: bool = False) -> str:
        """Format in English ('en') or Arabic ('ar'), optionally with Arabic-Indic digits.

        Raises ValueError if ``lang`` is not ``'en'`` or ``'ar'``, and TypeError if
        ``arabic_digits`` is not a ``bool``.
        """
        if lang == "ar":
            s = f"{self.day} {self.month_name_ar} {self.year} هـ"
        elif lang == "en":
            s = f"{self.day} {self.month_name_en} {self.year} AH"
        else:
            raise ValueError(f"Unsupported language {lang!r}; expected 'en' or 'ar'")
        if not isinstance(arabic_digits, bool):
            raise TypeError(
                f"format() arabic_digits must be a bool, got {type(arabic_digits).__name__}"
            )
        return s.translate(ARABIC_DIGITS) if arabic_digits else s

    def __str__(self) -> str:
        return self.isoformat()


def to_gregorian(year: int, month: int, day: int) -> _dt.date:
    """Convert a Hijri date to datetime.date.

    Raises TypeError when a field is not an int, and ValueError for invalid or unsupported dates.
    """
    _check_field_types("to_gregorian()", year, month, day)
    if not is_valid(year, month, day):
        raise ValueError(f"Invalid or unsupported Hijri date: {year}-{month}-{day}")
    return _dt.date.fromordinal(_STARTS[_month_index(year, month)] + day - 1)


def _from_ordinal(o: int) -> HijriDate:
    i = bisect.bisect_right(_STARTS, o) - 1
    return HijriDate(FIRST_YEAR + i // 12, i % 12 + 1, o - _STARTS[i] + 1)


def to_hijri(d: _dt.date) -> HijriDate:
    """Convert a date or the date part of a datetime and raise ValueError outside SUPPORTED_RANGE."""
    if isinstance(d, _dt.datetime):
        d = d.date()
    if not isinstance(d, _dt.date):
        raise TypeError(f"to_hijri() needs a datetime.date or datetime.datetime, got {type(d).__name__}")
    o = d.toordinal()
    if not (_STARTS[0] <= o <= _END):
        raise ValueError(f"Date outside supported range {SUPPORTED_RANGE[0]}..{SUPPORTED_RANGE[1]}: {d}")
    return _from_ordinal(o)


def today() -> HijriDate:
    """Return today's local calendar date as a HijriDate."""
    return to_hijri(_dt.date.today())
