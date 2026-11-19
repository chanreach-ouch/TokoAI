"""Reject test controls outside an explicitly selected test runtime."""
import os


def validate_test_controls(app_env, environment=None):
    environment = os.environ if environment is None else environment
    test_prefixes = ("TOKOAI_TEST_", "TOKOAI_CRASH_")
    test_flags = {"TOKOAI_CI_NETWORK", "TOKOAI_SYNTHETIC_ONLY", "TOKOAI_SIMULATOR_ENABLED", "TOKOAI_KEEP_TEST_SCHEMAS", "TOKOAI_RUNTIME_FIXTURE"}
    active = any(value not in {"", "0", "false", "False"} and (name in test_flags or name.startswith(test_prefixes)) for name, value in environment.items())
    if app_env != "test" and active:
        raise RuntimeError("Test-only runtime controls require APP_ENV=test")
