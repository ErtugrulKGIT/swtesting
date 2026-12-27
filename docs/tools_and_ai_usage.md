# Third-party tools and AI use

## AI use disclosure

The supplied project brief did not specify any restrictions on AI use. I therefore chose to use OpenAI ChatGPT and Codex to assist with the project, particularly where the testing work became more complex.

AI assistance included writing and revising tests and defect fixes, automating the mutation experiment, investigating test isolation, reviewing CI logs, and preparing documentation. For example, the mutation experiment exposed a gap in the validation tests. A change that rejected a valid one-cent unit price survived the initial expanded suite. AI helped add a regression test for that boundary and rerun the experiment.

I take responsibility for the submitted work and its conclusions. The expected behavior comes from the course requirements. The reported results come from test runs and recorded experiments. The [mutation log](../evidence/mutation-results.json), [CI fault and recovery records](ci_fault_demo.md), and [test isolation trials](flaky_test.md) provide the supporting evidence.

## Development and testing tools

| Tool | Role in the project |
| --- | --- |
| Python and pip | Run the application and install testing dependencies. The CI environment uses Python 3.12. |
| pytest (`>=8,<9`) | Run the test suite, supply fixtures, parameterize boundary cases, and check expected exceptions. |
| pytest-cov (`>=5,<8`) and coverage.py | Measure statement and branch coverage and generate terminal and XML reports. pytest-cov uses coverage.py as its measurement engine. |
| Git and GitHub | Preserve the starter code, track individual fixes, and host the project and its evidence. |
| GitHub Actions | Run tests on pushes and pull requests using `ubuntu-latest`. The workflow uses `actions/checkout@v4`, `actions/setup-python@v5`, and `actions/upload-artifact@v4` to check out the code, prepare Python, and retain the coverage report. |

The [dependency file](../requirements.txt) lists the direct test dependencies. The [CI workflow](../.github/workflows/tests.yml) records the automated commands. The [mutation runner](../scripts/mutation_experiment.py) uses Python standard-library modules to apply one change at a time in a temporary copy and invokes pytest for each suite.
