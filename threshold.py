"""Pick a binary classifier cutoff using validation scores and error costs."""
import argparse
import csv
from decimal import Decimal, InvalidOperation
from typing import NamedTuple


class Choice(NamedTuple):
    cutoff: Decimal | None
    false_positives: int
    false_negatives: int
    cost: int


def read_scores(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != ["score", "label"]:
        raise ValueError("Expected score,label header")
    for i, row in enumerate(reader, 2):
        try:
            value, label = row
            score = Decimal(value)
            if not score.is_finite() or not 0 <= score <= 1 or label not in ("0", "1"):
                raise ValueError
        except (InvalidOperation, ValueError):
            raise ValueError(f"Invalid score or label in record {i}") from None
        yield score, int(label)


def choose(rows, fp_cost, fn_cost):
    """Sweep distinct scores from high to low, preferring fewer alerts on ties."""
    if min(fp_cost, fn_cost) < 0 or fp_cost + fn_cost == 0:
        raise ValueError("Use nonnegative costs with at least one positive cost")
    counts = {}
    fn = fp = 0
    for score, label in rows:
        counts.setdefault(score, [0, 0])[label] += 1
        fn += label
    if not counts:
        raise ValueError("Empty validation set")
    best = Choice(None, 0, fn, fn * fn_cost)
    for score in sorted(counts, reverse=True):
        negative, positive = counts[score]
        fp += negative
        fn -= positive
        cost = fp * fp_cost + fn * fn_cost
        if cost < best.cost:
            best = Choice(score, fp, fn, cost)
    return best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--fp", type=int, required=True, help="cost of a false alarm")
    parser.add_argument("--fn", type=int, required=True, help="cost of a missed positive")
    args = parser.parse_args()
    try:
        with open(args.file, encoding="utf-8-sig", newline="") as stream:
            result = choose(read_scores(stream), args.fp, args.fn)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    rule = "never alert" if result.cutoff is None else f"score >= {result.cutoff}"
    print("Rule:", rule)
    print(f"False alarms: {result.false_positives}, misses: {result.false_negatives}")
    print("Total cost:", result.cost)


if __name__ == "__main__":
    main()
