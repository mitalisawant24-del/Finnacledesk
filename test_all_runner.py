"""Run all tests."""
import sys
import pytest

# Run pytest programmatically
exit_code = pytest.main(["tests/", "-v", "--tb=short"])
sys.exit(exit_code)

