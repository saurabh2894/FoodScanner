"""Throwaway CI canary test that always fails."""


def test_ci_canary_always_fails():
    assert False, "CI canary: intentional failure to verify CI catches failing tests"
