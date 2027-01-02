# Contributing to shamy-hijri

Thanks for looking. This is a small library with a narrow promise: Umm al-Qura Hijri to
Gregorian conversion and back, in pure Python, with no dependencies. Contributions that
keep that promise are welcome.

## The rules that matter

1. **No dependencies.** Not runtime, not optional. `pyproject.toml` has no `dependencies`
   and it should stay that way. Test-only tools are fine: add them to the `dev` group in
   `[dependency-groups]` and commit the updated `uv.lock` (`uv lock`) with the change.
2. **Python 3.8 or newer, and Windows as well as Linux.** CI runs the suite on 3.8 through
   3.15 on Ubuntu and on the current Python on Windows, so a change that only works on 3.10+
   or only on a POSIX path will fail.
3. **Tests come with the change.** Behaviour changes and new functions need a test in
   `tests/test_hijri.py`. A bug fix needs a test that fails before the fix.
4. **The supported range is 1343-1500 AH, which is 1924-08-01 to 2077-11-16.** That is
   what the embedded Umm al-Qura table covers. Dates outside it raise `ValueError`. Please
   do not widen the range using a different calendar without saying so in the PR.

## Setting up

The project is managed with [uv](https://docs.astral.sh/uv/getting-started/installation/).

```bash
git clone https://github.com/omarelshamy25x/shamy-hijri.git
cd shamy-hijri
uv sync
uv run pytest -q
```

`uv sync` creates `.venv`, installs the package in editable mode and adds the test
dependencies at the versions pinned in `uv.lock`.

`hijri-converter` (the former name of hijridate) is only used by one comparison test, which skips if it is not installed.
The month table here is derived from hijridate's, so that test is not an independent check
of the calendar. It catches transcription mistakes, so please keep it passing.

## What is useful

- Bug reports with the exact date that came out wrong and what you expected instead.
- Tests around month boundaries, year boundaries and the edges of the supported range.
- Documentation fixes, more examples, better Arabic wording.
- Small API additions a real user asked for, such as parsing, arithmetic or formatting.
  Open an issue first if the change touches the public API.

## What we will not take

- New runtime dependencies, or data files generated from a different calendar.
- Changes that silently alter conversion results. If a date changes, say why and cite a
  published Umm al-Qura source.
- Pull requests that only reformat files.

## Claiming an issue

Say so on the issue and wait for a reply before you start. One account can hold up to three claimed issues at a time: claim more and the first three
stand, while the rest stay open for other people until those are done.

## Pull requests

Keep them small and focused on one thing. Say what changed and why, link the issue it
closes, and add a line to `CHANGELOG.md` under an `Unreleased` heading. CI has to be green
on all six Python versions before merge.

## Licence

Contributions are accepted under the MIT licence that covers this project.
