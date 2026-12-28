"""Compatibility import for the shared style profiler's checkout path."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

path = Path(__file__).resolve().parents[1] / "skills/authentic-blog/scripts/analyze_blog.py"
spec = spec_from_file_location(__name__, path)
module = module_from_spec(spec)
sys.modules[__name__] = module
spec.loader.exec_module(module)
