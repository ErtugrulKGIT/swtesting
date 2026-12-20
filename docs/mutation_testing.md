# Controlled mutation experiment

The experiment used the corrected application at `54aa6c8` and nine single-change mutants. Each mutant ran against both the two original starter tests and the expanded suite. Both suites passed on clean code before mutation. The runner applies one change at a time to a temporary copy, runs pytest in a fresh process, and restores the clean source before trying the next change.

| Mutant | Location in the corrected baseline | Expression or statement change | Starter | Expanded before | Expanded after |
| --- | --- | --- | --- | --- | --- |
| M01 | `bookstore/pricing.py:4` | `premium and subtotal >= 10000` → `premium and subtotal > 10000` | survived | killed | killed |
| M02 | `bookstore/pricing.py:9` | `return 5` → `return 6` | survived | killed | killed |
| M03 | `bookstore/pricing.py:16` | `subtotal >= 15000` → `subtotal > 15000` | survived | killed | killed |
| M04 | `bookstore/pricing.py:22` | `return 1000` → `return 1001` | killed | killed | killed |
| M05 | `bookstore/pricing.py:27` | `subtotal - discount` → `subtotal + discount` | survived | killed | killed |
| M06 | `bookstore/orders.py:14` | `quantity > self.stock[sku]` → `quantity >= self.stock[sku]` | survived | killed | killed |
| M07 | `bookstore/orders.py:17` | `self.stock[sku] -= quantity` → `self.stock[sku] += quantity` | killed | killed | killed |
| M08 | `bookstore/orders.py:32` | `self.stock[order['sku']] += order['quantity']` → `self.stock[order['sku']] -= order['quantity']` | survived | killed | killed |
| M09 | `bookstore/orders.py:12` | `unit_price <= 0` → `unit_price <= 1` | survived | survived | killed |

The [raw experiment log](../evidence/mutation-results.json) records the exact failing pytest node IDs for both suites and both rounds.

## Mutation scores

| Suite | Clean baseline tests passed | Killed | Non-equivalent survived | Score |
| --- | ---: | ---: | ---: | ---: |
| Starter, both rounds | 2 | 2 | 7 | 22.22% |
| Expanded, first round | 114 | 8 | 1 | 88.89% |
| Expanded, after adding the boundary test | 115 | 9 | 0 | 100.00% |

The score is killed / (killed + non-equivalent survived). Both rounds had zero equivalent mutants, invalid runs, and timeouts. Every mutant was killed by at least one expanded-suite test in the final round, which demonstrates observable behavior differences for the nine changes in this experiment.

## Surviving mutant and follow-up test

M09 changes the minimum valid unit price from one cent to two cents. The initial expanded suite checked rejected zero and negative prices, but its successful orders used higher prices. The new `test_minimum_positive_unit_price_is_allowed` covers requirements R-O1 and R-O2 by placing an order with a one-cent unit price and checking the returned total, stock, and order status. The new test kills M09 by failing when the mutant raises `ValueError` on that valid order.

Statement and branch coverage were already 100% when M09 survived. The original tests executed both outcomes of the validation decision without checking the first valid value next to the boundary. Mutation results describe how well the assertions detect the selected faults.

## Reproduction

Run the following commands from the repository root. The recorded local runs used Python 3.11.4 and pytest 8.4.2.

```sh
python -m pip install -r requirements.txt
python scripts/mutation_experiment.py
```

To reproduce the first round, check out `54aa6c8` into a separate Git worktree, then run this version of the script with `--source PATH_TO_WORKTREE`. Both rounds use the same application code and mutations. The final round adds a single test.
