"""Replay a simulated fan check offline. This example has no device interface."""

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

TRACE = Path(__file__).with_name("fan_trace.csv")
DEFAULT_MAX_AGE = 5  # Illustrative seconds, not an appliance specification.


@dataclass(frozen=True)
class Snapshot:
    name: str
    age_seconds: int
    reported_on: bool
    observed_on: bool | None


def compare(sample: Snapshot, max_age: int = DEFAULT_MAX_AGE) -> str:
    """Check the report age before comparing it with the observation.

    >>> compare(Snapshot("fan", 3, True, False))
    'check disagreement'
    >>> compare(Snapshot("fan", 6, True, False))
    'stale report'
    >>> compare(Snapshot("fan", 5, False, False))
    'states agree'
    >>> compare(Snapshot("fan", 1, True, None))
    'observation missing'
    >>> compare(Snapshot("fan", -1, False, False))
    Traceback (most recent call last):
    ...
    ValueError: Ages must be nonnegative
    """
    if sample.age_seconds < 0 or max_age < 0:
        raise ValueError("Ages must be nonnegative")
    if sample.age_seconds > max_age:
        return "stale report"
    if sample.observed_on is None:
        return "observation missing"
    if sample.reported_on != sample.observed_on:
        return "check disagreement"
    return "states agree"


def state(value: str) -> bool | None:
    """A blank field means there is no new information."""
    return {"on": True, "off": False, "": None}[value.strip().lower()]


def replay(path: Path = TRACE) -> Iterator[tuple[int, Snapshot]]:
    """Keep the last board report, but never reuse a physical observation."""
    last_update = None
    last_state = None
    previous = -1
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        if next(rows, None) != ["second", "board_update", "observed_motion"]:
            raise ValueError("Expected second,board_update,observed_motion")
        for row in rows:
            if len(row) != 3:
                raise ValueError(f"Line {rows.line_num}: expected three columns")
            try:
                second = int(row[0])
                reported, observed = state(row[1]), state(row[2])
            except (ValueError, KeyError) as error:
                raise ValueError(
                    f"Line {rows.line_num}: use whole seconds and on, off or blank"
                ) from error
            if second <= previous:
                raise ValueError(f"Line {rows.line_num}: seconds must start at 0 or later and increase")
            previous = second
            if reported is not None:
                last_update = second
                last_state = reported
            if last_update is None or last_state is None:
                raise ValueError("The first row needs a board report")
            yield second, Snapshot("fan", second - last_update, last_state, observed)
        if last_update is None:
            raise ValueError("No readings in this file")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", nargs="?", type=Path, default=TRACE, help="CSV file to replay")
    parser.add_argument("--max-age", type=int, default=DEFAULT_MAX_AGE,
                        help="maximum report age in seconds, inclusive (default: 5)")
    args = parser.parse_args()
    if args.max_age < 0:
        parser.error("--max-age must be nonnegative")
    motion = {True: "turning", False: "stopped", None: "unknown"}
    print(f"Simulated fan check | Maximum report age = {args.max_age} s")
    print(" Time  Board   Age  Observed  Result")
    try:
        for second, sample in replay(args.trace):
            board = "ON" if sample.reported_on else "OFF"
            print(f"{second:3} s  {board:<4}  {sample.age_seconds:2} s  "
                  f"{motion[sample.observed_on]:<8}  {compare(sample, args.max_age)}")
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
