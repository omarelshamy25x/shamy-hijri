"""shamy-hijri: Umm al-Qura Hijri to Gregorian date conversion, and back.

The Umm al-Qura calendar is the one Saudi Arabia uses for civil dates, and it is a table rather
than a formula: month lengths vary by year and no arithmetic rule reproduces them. This library
carries the table for 1343-1500 AH (1924-08-01 to 2077-11-16) inside the wheel, converts both
ways, and gives one ``HijriDate`` type that carries both calendars and compares, sorts and shifts.

    >>> from shamy_hijri import HijriDate, to_gregorian
    >>> to_gregorian(1446, 1, 1)
    datetime.date(2024, 7, 7)
    >>> str(HijriDate(1445, 9, 1))
    '1445-09-01'

The table is derived from the hijridate project (MIT), so this is not an independent source: if
the table is wrong, both libraries are wrong the same way. By Omar Elshamy. MIT.
"""
from .core import (HijriDate, to_hijri, to_gregorian, month_length, year_length,
                   is_valid, today, MONTHS_AR, MONTHS_EN, WEEKDAYS_AR, WEEKDAYS_EN,
                   SUPPORTED_RANGE, ARABIC_DIGITS)

__all__ = ["HijriDate", "to_hijri", "to_gregorian", "month_length", "year_length",
           "is_valid", "today", "MONTHS_AR", "MONTHS_EN", "WEEKDAYS_AR",
           "WEEKDAYS_EN", "SUPPORTED_RANGE", "ARABIC_DIGITS"]
__version__ = "0.1.5"
__author__ = "Omar Elshamy"
