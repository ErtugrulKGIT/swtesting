# Test coverage comparison

Both GitHub Actions runs used Python 3.12.16 on Linux and measured the `bookstore` package with statement and branch tracing enabled.

| Snapshot | Tests passed | Statement coverage | Branch coverage | CI evidence |
| --- | ---: | ---: | ---: | --- |
| Starter suite and original application (`7803aa8`) | 2 | 30/50 = 60.00% | 11/26 = 42.31% | [Run 2](https://github.com/ErtugrulKGIT/swtesting/actions/runs/49750743585) |
| Expanded suite and corrected application (`144140d`) | 114 | 50/50 = 100.00% | 26/26 = 100.00% | [Run 6](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50267416010) |

Statement coverage is executed statements divided by executable statements. Branch coverage is executed branch outcomes divided by measured branch outcomes. The starter run missed 20 statements and 15 branch outcomes. Its terminal `Cover` value of 54% combines both denominators, giving (30 + 11) / (50 + 26) = 53.95% before rounding. `BrPart` counts partially covered branches and cannot be used to count all missed outcomes.

## Baseline gaps and tests that exercise them

| Module | Uncovered statement lines on the original commit | Representative expanded tests |
| --- | --- | --- |
| `bookstore/orders.py` | 11, 13, 15, 23–26, 29–33 | Invalid and duplicate orders, orders at the stock limit, valid shipment and cancellation, and rejected transitions from terminal states |
| `bookstore/pricing.py` | 3, 5, 7, 9, 15, 17, 19, 21 | Negative subtotals, discount and shipping decision tables, and the 10,000 and 15,000 cent boundaries |

The corrected run reported zero missed statements and branch outcomes. This comparison measures the starter and corrected project snapshots, so it includes changes to both the tests and the implementation. Coverage measures execution. The mutation experiment will measure how reliably assertions detect deliberately introduced faults.

## Reproduce the measurements

Run the following commands from the repository root on each listed commit in a separate checkout. Each run writes its own `coverage.xml`, also available through the corresponding CI run.

```sh
python -m pip install -r requirements.txt
python -m pytest -v --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

Read `lines-covered`, `lines-valid`, `branches-covered`, and `branches-valid` from the root element of `coverage.xml` to reproduce the totals.
