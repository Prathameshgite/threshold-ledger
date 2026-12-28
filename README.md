# Threshold Ledger

A model flags faulty parts for inspection. A needless inspection costs one unit, but a missed defect costs four. Which scores should trigger inspection?

This Python command searches validation predictions for the lowest observed error cost. No model, third-party packages or network access required.

## Try it

From this directory with Python 3.10 or later run

```sh
python -m unittest
python threshold.py demo.csv --fp 1 --fn 4
```

Expected output on the synthetic fixture

```text
Rule: score >= 0.7
False alarms: 1, misses: 0
Total cost: 1
```

Reverse the costs with `python threshold.py demo.csv --fp 4 --fn 1`. The threshold rises to 0.95, accepting one miss to avoid false alarms.

## Use your own validation data

Supply a UTF-8 CSV with header `score,label`. Each score must be between 0 and 1 inclusive, with higher values indicating stronger evidence of class 1. Labels must be 0 or 1. Set nonnegative integer costs in a common unit, such as cents. At least one cost must be positive.

The search starts with no alerts and lowers the inclusive cutoff one distinct score at a time. Equal scores move together. Total cost is false alarms times their cost plus misses times their cost. Ties favor fewer alerts. With n examples and k distinct scores the search takes O(n + k log k) time and O(k) memory.

## Limits

Costs are fixed across examples. A small or unrepresentative validation sample can give an unstable cutoff. Select on validation data, then evaluate the frozen rule on a separate test set. Recheck when costs or class frequencies change.
