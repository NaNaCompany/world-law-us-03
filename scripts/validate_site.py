"""Dispatch the source-bound Title 16 release tool."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('validate_title16_v1.py')),run_name="__main__")
