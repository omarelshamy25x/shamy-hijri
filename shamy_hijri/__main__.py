"""Command-line interface for shamy-hijri."""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sys
from typing import NoReturn, Optional, Sequence

from . import __version__
from .core import HijriDate, to_hijri

_ISO_DATE_RE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _prog() -> str:
    """Name the command the way it was invoked: the console script, or `python -m`."""
    argv0 = os.path.basename(sys.argv[0] or "")
    if argv0 in {"", "__main__.py"} or argv0.startswith("python"):
        return "python -m shamy_hijri"
    return argv0


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        raise ValueError(message)


def _parse_gregorian_iso(value: str) -> _dt.date:
    if _ISO_DATE_RE.fullmatch(value) is None:
        raise ValueError(f"Invalid Gregorian ISO date: {value!r} (expected YYYY-MM-DD)")
    try:
        return _dt.date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"Invalid Gregorian date {value!r}: {exc}") from None


def _json_line(hijri: HijriDate, gregorian: _dt.date) -> str:
    """Build the one JSON shape that every CLI path prints."""
    return json.dumps({"hijri": hijri.isoformat(), "gregorian": gregorian.isoformat()})


def main(argv: Optional[Sequence[str]] = None, prog: Optional[str] = None) -> int:
    """Run the shamy-hijri CLI and return a process exit code."""
    parser = _Parser(
        prog=prog or _prog(),
        description="Convert Umm al-Qura Hijri and Gregorian dates.",
        allow_abbrev=False,
    )
    parser.add_argument("date", nargs="*", metavar="YYYY-MM-DD", help="Hijri dates to convert to Gregorian.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--today", action="count", default=0, help="Print today's date in both calendars.")
    parser.add_argument("--gregorian", action="append", metavar="YYYY-MM-DD", help="Gregorian date to convert to Hijri.")
    parser.add_argument("--json", action="store_true", help="Print each conversion as a JSON object, one per line.")

    try:
        args = parser.parse_args(argv)
        gregorian = args.gregorian or []
        if args.today > 1:
            raise ValueError("--today may only be specified once")
        if bool(args.date) + bool(args.today) + bool(gregorian) != 1:
            raise ValueError("specify exactly one of YYYY-MM-DD, --today, or --gregorian YYYY-MM-DD")

        lines: list[str] = []
        if args.today:
            greg = _dt.date.today()
            hijri = to_hijri(greg)
            if args.json:
                lines.append(_json_line(hijri, greg))
            else:
                lines.append(f"{hijri.isoformat()} ({hijri.format()}) / {greg.isoformat()}")
        elif gregorian:
            for value in gregorian:
                greg = _parse_gregorian_iso(value)
                hijri = to_hijri(greg)
                if args.json:
                    lines.append(_json_line(hijri, greg))
                else:
                    lines.append(hijri.isoformat())
        else:
            for value in args.date:
                hijri = HijriDate.from_iso(value)
                greg = hijri.to_gregorian()
                if args.json:
                    lines.append(_json_line(hijri, greg))
                else:
                    lines.append(greg.isoformat())
        for line in lines:
            print(line)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
