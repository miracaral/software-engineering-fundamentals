from flaky_tests import find_flaky, rank_by_failure_rate


def test_pass_and_fail_on_same_commit_is_flaky():
    runs = [("abc1", "test_login", True), ("abc1", "test_login", False)]
    assert find_flaky(runs) == ["test_login"]


def test_always_passing_test_is_not_flaky():
    runs = [("abc1", "test_signup", True), ("abc1", "test_signup", True)]
    assert find_flaky(runs) == []


def test_failure_on_a_different_commit_is_not_flaky():
    # the code changed between commits, so this may be a real bug
    runs = [("abc1", "test_cart", True), ("def2", "test_cart", False)]
    assert find_flaky(runs) == []


def test_flaky_on_two_commits_is_listed_once():
    runs = [
        ("abc1", "test_login", True),
        ("abc1", "test_login", False),
        ("def2", "test_login", True),
        ("def2", "test_login", False),
    ]
    assert find_flaky(runs) == ["test_login"]


def test_empty_input():
    assert find_flaky([]) == []


def test_ranking_puts_worst_test_first():
    runs = [
        ("abc1", "test_login", True),
        ("abc1", "test_login", False),
        ("abc1", "test_login", True),
        ("def2", "test_checkout", True),
        ("def2", "test_checkout", False),
        ("def2", "test_checkout", False),
    ]
    ranking = rank_by_failure_rate(runs)
    assert [test_name for test_name, rate in ranking] == ["test_checkout", "test_login"]
    assert round(ranking[0][1], 2) == 0.67
