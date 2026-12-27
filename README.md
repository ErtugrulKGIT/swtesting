# Online Bookstore Testing Project

[![Bookstore tests](https://github.com/ErtugrulKGIT/swtesting/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ErtugrulKGIT/swtesting/actions/workflows/tests.yml)

This project tests a Python bookstore application against the requirements in the course brief. It covers discounts, shipping, order totals, inventory changes, and the order lifecycle. All prices and fees are integer cents.

The two starter tests passed on the original code. The first expanded suite exposed **three defects** through seven failing cases. After the fixes, a mutation experiment revealed one more gap in the tests. The final suite contains **115 passing cases**.

## Quick start

Use Python 3.12 and run the following commands from the repository root in a virtual environment.

```sh
python -m pip install -r requirements.txt
python -m pytest -v
```

To measure statement and branch coverage and generate `coverage.xml`, run:

```sh
python -m pytest --cov=bookstore --cov-branch --cov-report=term-missing --cov-report=xml
```

The project uses pytest for test execution, pytest-cov and coverage.py for coverage measurement, and GitHub Actions for continuous integration. See [third-party tools and AI use](docs/tools_and_ai_usage.md) for details.

## Repository structure

| Path | Contents |
| --- | --- |
| [bookstore/pricing.py](bookstore/pricing.py) | Discount rates, shipping fees, and order totals |
| [bookstore/orders.py](bookstore/orders.py) | Order validation, stock reservation, shipping, and cancellation |
| [tests/](tests/) | Starter tests and expanded pytest suite |
| [scripts/mutation_experiment.py](scripts/mutation_experiment.py) | Controlled mutation runner |
| [docs/](docs/) | Test design, traceability, results, and experiment instructions |
| [evidence/](evidence/) | Recorded mutation results and failing test IDs |
| [.github/workflows/tests.yml](.github/workflows/tests.yml) | CI configuration and coverage artifact upload |

## Test design

The course brief defines the expected behavior. The [test design and traceability matrix](docs/test_design.md) maps requirements to pytest cases.

- **Equivalence partitioning and boundary analysis** cover valid and invalid quantities, prices, stock levels, and subtotals around 10,000 and 15,000 cents.
- **Decision tables** exercise all eight combinations of the threshold and two flags for each of the discount and shipping rules.
- **State-transition tests** check valid and rejected operations on placed, shipped, and cancelled orders. They also check that rejected operations preserve inventory and order data.

## Defects and corrections

| Defect in the original implementation | Correction |
| --- | --- |
| A premium customer received 10% off at exactly 10,000 cents. | [Apply the 15% rate at the threshold](https://github.com/ErtugrulKGIT/swtesting/commit/590e549c9c0185512b1b92ab24104ca010b48973) |
| An order for the entire remaining stock was rejected. | [Accept quantities equal to available stock](https://github.com/ErtugrulKGIT/swtesting/commit/6baebe0dae9d15c6e1c3bdb25a344dc864ca2cdd) |
| Cancelling a shipped order returned the items to stock. | [Allow cancellation only for placed orders](https://github.com/ErtugrulKGIT/swtesting/commit/144140d497c72aac5ab418474d271d9a9b539fe7) |

## Test results

| Snapshot | Passing cases | Statement coverage | Branch coverage |
| --- | ---: | ---: | ---: |
| [Original starter](https://github.com/ErtugrulKGIT/swtesting/actions/runs/49750743585) | 2 | 30/50 (60.00%) | 11/26 (42.31%) |
| [Corrected application](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50267416010) | 114 | 50/50 (100%) | 26/26 (100%) |
| [After the one-cent regression test](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50666372810) | 115 | 50/50 (100%) | 26/26 (100%) |

The [coverage analysis](docs/coverage.md) explains how the two percentages were calculated and which paths the starter suite missed.

## Mutation testing

Run the experiment from the repository root:

```sh
python scripts/mutation_experiment.py
```

The runner applies one change at a time in a temporary copy and runs both suites against the same nine mutants. It prints a JSON report with the outcomes and failing test IDs.

| Suite on corrected code | Mutants killed | Mutation score |
| --- | ---: | ---: |
| Starter | 2/9 | 22.22% |
| Expanded, first round | 8/9 | 88.89% |
| Expanded, after adding a boundary test | 9/9 | 100% |

Despite full coverage, the 114-case suite missed a change that rejected a valid one-cent price. The added test checks that the order succeeds, costs 1,001 cents including shipping, and reduces stock by one.

[Experiment and reproduction instructions](docs/mutation_testing.md) · [Recorded results](evidence/mutation-results.json)

## Continuous integration

GitHub Actions runs the suite on pushes and pull requests using Python 3.12 on Ubuntu. The workflow uploads the XML coverage report whenever it is available, including after a failing test.

The [CI demonstration](docs/ci_fault_demo.md) documents a [passing baseline](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50666372810), a [deliberate failure](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50672694315), and a [successful recovery](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50672773033). The temporary change and its reversal are on the `ci/fault-recovery-demo` branch.

## Test isolation

A separate [order-dependence experiment](docs/flaky_test.md) alternated the order of two tests. Sharing a bookstore instance caused six of twelve trials to fail. Giving each test a fresh instance produced twelve successful trials. The demonstration runs separately from the regular suite.
