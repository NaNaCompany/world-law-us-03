"""Validate additive source release and preserved historical assertions."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("validate_combined_v5.py")),run_name="__main__")
