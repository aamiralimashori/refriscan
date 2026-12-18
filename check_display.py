"""Read-only demonstration with invented data, independent of device firmware."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Snapshot:
    name: str
    age_seconds: int
    reported_on: bool
    observed_on: bool | None


def compare(sample: Snapshot, max_age: int = 5) -> str:
    """An illustrative freshness rule, followed by an observation check.

    >>> compare(Snapshot("A", 3, True, False))
    'check disagreement'
    >>> compare(Snapshot("B", 6, True, False))
    'stale report'
    >>> compare(Snapshot("C", 5, False, False))
    'states agree'
    >>> compare(Snapshot("D", 1, True, None))
    'observation missing'
    >>> compare(Snapshot("E", -1, False, False))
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


if __name__ == "__main__":
    examples = [
        Snapshot("A", 1, True, True),
        Snapshot("B", 9, True, False),
        Snapshot("C", 2, False, True),
        Snapshot("D", 3, False, None),
    ]
    print("Synthetic reports only")
    for sample in examples:
        print(f"Channel {sample.name}  {compare(sample)}")
