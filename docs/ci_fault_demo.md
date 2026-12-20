# GitHub Actions fault and recovery demonstration

The `Bookstore tests` workflow runs on pushes and pull requests. It checks out the project on `ubuntu-latest`, sets up Python 3.12, installs `requirements.txt`, and runs pytest with statement and branch coverage. The artifact step runs even when pytest fails and uploads `coverage.xml` when available.

| Stage | Branch | Commit | GitHub Actions result |
| --- | --- | --- | --- |
| Clean baseline | `main` | [`12dab65`](https://github.com/ErtugrulKGIT/swtesting/commit/12dab65c19a7eefb45ab754ad25114ab144e18a0) | [Run 8: success](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50666372810) |
| Temporary fault | `ci/fault-recovery-demo` | [`9eb6dcd`](https://github.com/ErtugrulKGIT/swtesting/commit/9eb6dcd91ca7c478073969efba2fb0694548b494) | [Run 10: failure](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50672694315) |
| Restored code | `ci/fault-recovery-demo` | [`ab9d290`](https://github.com/ErtugrulKGIT/swtesting/commit/ab9d290c3ab94f67b212abd39d4725dffdddc946) | [Run 11: success](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50672773033) |

The temporary change in `Bookstore.place` replaced `unit_price <= 0` with `unit_price <= 1`. The failing job reported `ValueError: invalid order` from `tests/test_orders_place.py::test_minimum_positive_unit_price_is_allowed`. The job summary was **1 failed, 114 passed**. [Failing test job](https://github.com/ErtugrulKGIT/swtesting/actions/runs/50672694315/job/156360158154)

The recovery commit restored the original comparison. GitHub's comparison showed zero changed files between the baseline and the recovery commit. The faulty and recovery commits are retained on the demonstration branch as evidence.
