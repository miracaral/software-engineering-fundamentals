"""Find flaky tests in CI results.

A flaky test passes and fails on the SAME commit, so the code did not change.
A test that passes on one commit and fails on another may be a real bug, not a flaky test.
"""

import csv
import sys
from collections import defaultdict


def load_runs(csv_path):
    """Read rows of commit,test,passed from a CSV file."""
    runs = []
    with open(csv_path, newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            did_pass = row["passed"].strip().lower() == "true"
            runs.append((row["commit"], row["test"], did_pass))
    return runs


def find_flaky(runs):
    """Return the names of tests that both passed and failed on the same commit."""
    results_by_commit_and_test = defaultdict(set)
    for commit_id, test_name, did_pass in runs:
        results_by_commit_and_test[(commit_id, test_name)].add(did_pass)

    flaky_tests = set()
    for (commit_id, test_name), seen_results in results_by_commit_and_test.items():
        if len(seen_results) == 2:  # saw both True and False
            flaky_tests.add(test_name)
    return sorted(flaky_tests)


def rank_by_failure_rate(runs):
    """Rank flaky tests by how often they fail, worst first."""
    flaky_tests = set(find_flaky(runs))
    run_count = defaultdict(int)
    fail_count = defaultdict(int)
    for commit_id, test_name, did_pass in runs:
        if test_name in flaky_tests:
            run_count[test_name] += 1
            if not did_pass:
                fail_count[test_name] += 1

    ranking = [
        (test_name, fail_count[test_name] / run_count[test_name])
        for test_name in flaky_tests
    ]
    ranking.sort(key=lambda item: (-item[1], item[0]))
    return ranking


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "sample_runs.csv"
    runs = load_runs(csv_path)
    ranking = rank_by_failure_rate(runs)
    if not ranking:
        print("No flaky tests found.")
        return
    print("Flaky tests (worst first):")
    for test_name, failure_rate in ranking:
        print(f"  {test_name:<20} fails {failure_rate:.0%} of runs")


if __name__ == "__main__":
    main()
