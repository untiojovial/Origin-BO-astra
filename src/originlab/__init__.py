"""ORIGIN lab: independent reference code, policies, bounds and experiments.

This package is new work. It never modifies the delivered prototype in src/*.py,
which stays importable as top-level modules (geometry, bridge, orders, ...)
when src/ is on sys.path.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
