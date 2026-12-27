"""Adds project root to sys.path so tests can import project modules."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# Register the marker used by the solver performance guard so pytest stops warning about it
def pytest_configure(config):
    config.addinivalue_line("markers", "slow: timing sensitive test, skip on slow machines")
