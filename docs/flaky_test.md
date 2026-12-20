# Order-dependent test demonstration

Two demonstration tests use the real `Bookstore` implementation at `4aa7cb4`. One places an order and checks that stock falls from three to two. The other checks that its initial stock is three.

With a module-scoped fixture, both tests receive the same mutable shop. If the purchase runs first, the initial-stock test sees two and fails with `assert 2 == 3`. Reversing the same two tests makes them both pass. The repair changes the fixture to function scope so each test receives a fresh shop.

| Fixture scope | Purchase first | Initial-stock check first | Overall |
| --- | ---: | ---: | ---: |
| Module | 0/6 runs passed | 6/6 runs passed | 6/12 runs passed |
| Function | 6/6 runs passed | 6/6 runs passed | 12/12 runs passed |

Each trial ran both test cases in a fresh pytest process with an explicit order. The same alternating sequence was used before and after the repair. The demonstration lives in this document. The normal pytest suite contains neither demonstration test.

## Reproduce

Install `requirements.txt`. Save the following code as `reproduce_flaky_test.py` and run `python reproduce_flaky_test.py` from the repository root. It creates and removes the demonstration test file in a temporary directory.

```python
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest


TESTS = """from bookstore.orders import Bookstore
import pytest

@pytest.fixture(scope={scope!r})
def shop():
    return Bookstore({{"A": 3}})

def test_place_reduces_stock(shop):
    shop.place("O1", "A", 1, 100)
    assert shop.stock["A"] == 2

def test_fresh_stock(shop):
    assert shop.stock["A"] == 3
"""
TEST_IDS = ("test_place_reduces_stock", "test_fresh_stock")

print(f"Python {sys.version.split()[0]}, pytest {pytest.__version__}")
with TemporaryDirectory(prefix=".flaky-demo-", dir=Path.cwd()) as folder:
    demo = Path(folder) / "test_stock_demo.py"
    for scope in ("module", "function"):
        demo.write_text(TESTS.format(scope=scope), encoding="utf-8")
        for run in range(1, 13):
            order = TEST_IDS if run % 2 else TEST_IDS[::-1]
            result = subprocess.run(
                [sys.executable, "-B", "-m", "pytest", "-q", "--color=no",
                 "-p", "no:cacheprovider", *(f"{demo}::{name}" for name in order)],
                capture_output=True, text=True, timeout=30, check=False,
            )
            should_fail = scope == "module" and run % 2 == 1
            if should_fail:
                assert result.returncode == 1, result.stdout + result.stderr
                assert "::test_fresh_stock - assert 2 == 3" in result.stdout, result.stdout
                assert "1 failed, 1 passed" in result.stdout, result.stdout
            else:
                assert result.returncode == 0 and "2 passed" in result.stdout, (
                    result.stdout + result.stderr
                )
            summary = result.stdout.strip().splitlines()[-1].strip("= ")
            print(f"{scope},{run},{' -> '.join(order)},{result.returncode},{summary}")
```

## Recorded output

The rows list fixture scope, trial number, test order, pytest exit code, and pytest summary.

```text
Python 3.12.16, pytest 8.4.2
module,1,test_place_reduces_stock -> test_fresh_stock,1,1 failed, 1 passed in 0.04s
module,2,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
module,3,test_place_reduces_stock -> test_fresh_stock,1,1 failed, 1 passed in 0.03s
module,4,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.02s
module,5,test_place_reduces_stock -> test_fresh_stock,1,1 failed, 1 passed in 0.04s
module,6,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.02s
module,7,test_place_reduces_stock -> test_fresh_stock,1,1 failed, 1 passed in 0.05s
module,8,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.02s
module,9,test_place_reduces_stock -> test_fresh_stock,1,1 failed, 1 passed in 0.04s
module,10,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
module,11,test_place_reduces_stock -> test_fresh_stock,1,1 failed, 1 passed in 0.04s
module,12,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
function,1,test_place_reduces_stock -> test_fresh_stock,0,2 passed in 0.01s
function,2,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
function,3,test_place_reduces_stock -> test_fresh_stock,0,2 passed in 0.02s
function,4,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.02s
function,5,test_place_reduces_stock -> test_fresh_stock,0,2 passed in 0.01s
function,6,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
function,7,test_place_reduces_stock -> test_fresh_stock,0,2 passed in 0.03s
function,8,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
function,9,test_place_reduces_stock -> test_fresh_stock,0,2 passed in 0.01s
function,10,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.01s
function,11,test_place_reduces_stock -> test_fresh_stock,0,2 passed in 0.02s
function,12,test_fresh_stock -> test_place_reduces_stock,0,2 passed in 0.02s
```
