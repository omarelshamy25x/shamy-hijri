"""shamy-hijri: Umm al-Qura (Hijri) date conversion. By Omar Elshamy. MIT."""
from .core import (HijriDate, to_hijri, to_gregorian, month_length, year_length,
                   is_valid, today, MONTHS_AR, MONTHS_EN, WEEKDAYS_AR, WEEKDAYS_EN,
                   SUPPORTED_RANGE, ARABIC_DIGITS)

__all__ = ["HijriDate", "to_hijri", "to_gregorian", "month_length", "year_length",
           "is_valid", "today", "MONTHS_AR", "MONTHS_EN", "WEEKDAYS_AR",
           "WEEKDAYS_EN", "SUPPORTED_RANGE", "ARABIC_DIGITS"]
__version__ = "0.1.4"
__author__ = "Omar Elshamy"
