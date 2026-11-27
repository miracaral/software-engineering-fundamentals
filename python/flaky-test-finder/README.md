# Flaky test finder

A small tool I built to practise one idea from CI work: finding flaky tests in test results.

A **flaky test** passes and fails on the same code. Nothing changed, but the result did. It usually means the problem is in the test (timing, shared state, network), not in the code.

## How it works

Each CI run is a row: `commit, test, passed`.

1. Group the results by `(commit, test)`. Each group keeps a set of the results it has seen.
2. If a group's set is `{True, False}`, that test passed and failed on the same commit, so it is flaky.
3. For each flaky test, the failure rate is `failed runs / all runs`. Tests are ranked worst first.

Why group by commit and not only by test name? If a test passes on commit `abc1` and fails on `def2`, the code changed between them. That can be a real bug, so it should not be hidden as "flaky".

Time is O(n) for grouping (one pass, set and dict operations are O(1)), plus O(k log k) to sort the k flaky tests.

## Run it

```bash
cd python/flaky-test-finder
python flaky_tests.py sample_runs.csv
```

Output:

```
Flaky tests (worst first):
  test_checkout        fails 67% of runs
  test_login           fails 25% of runs
```

`test_cart` is not listed: it passed on `abc1` and failed on `def2`, which points to a real change, not a flaky test.

Tests:

```bash
pip install pytest
pytest
```

## What to do once a flaky test is found

Finding it is only the first step. Adding automatic retries is not a fix, because retries can also hide real bugs.

1. **Quarantine it.** Keep running it, but stop it from blocking merges. Otherwise people start ignoring red builds, including real failures.
2. **Give it an owner.** Open a ticket for the team that owns the test, with a deadline, so quarantine does not become a place where tests are forgotten.
3. **Find the cause.** Run the test many times on the same commit to reproduce it. Common causes:
   - timing, like `sleep(1)` and hoping the work is done
   - shared state between tests (database rows, global variables)
   - real network calls or outside services
   - random values without a fixed seed
   - dates, time zones, end of month
   - a race condition, which can be a real bug in the code, not only in the test
4. **Fix it properly.** Wait for a condition with a timeout instead of sleeping, let each test create and clean its own data, mock outside services, fix the random seed and the clock.
5. **Measure.** Track the flaky rate over time. This tool is the starting point for that number.
