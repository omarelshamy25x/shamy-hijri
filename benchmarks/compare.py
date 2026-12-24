"""shamy-hijri against hijridate on the same conversion.

    python -m pip install hijridate
    python benchmarks/compare.py

Each number is dates per second: the best of five runs over 2,000 dates spread over
2000-2038, on the machine you run it on. Higher is better.
"""

import datetime
import sys
import time
from importlib.metadata import version

import hijridate

from shamy_hijri import to_hijri

DATES = [datetime.date(2000, 1, 1) + datetime.timedelta(days=i * 7) for i in range(2000)]


def rate(func, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        for day in DATES:
            func(day)
        best = min(best, time.perf_counter() - start)
    return len(DATES) / best


def main():
    ours = rate(to_hijri)
    theirs = rate(lambda day: hijridate.Gregorian.fromdate(day).to_hijri())
    print("| task | shamy-hijri | hijridate | ratio |")
    print("| --- | ---: | ---: | ---: |")
    print(f"| Gregorian to Hijri | {ours:,.0f}/s | {theirs:,.0f}/s | {ours / theirs:.2f}x |")
    print("\nMeasured against hijridate %s." % version("hijridate"))


if __name__ == "__main__":
    sys.exit(main())
