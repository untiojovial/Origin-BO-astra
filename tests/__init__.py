"""Tests for the ORIGIN lab package. Run: python -B -m unittest discover -s tests -t .

ORIGIN_FAST=1 shrinks the random and exhaustive sizes (used by the quality gate).
"""
import os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
FAST = os.environ.get('ORIGIN_FAST') == '1'
