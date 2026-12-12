"""Compatibility imports for clients written before the LexCore rename."""
from lexcore import VERSION, Dictionary, LexCore, data_path, normalized
from lexcore import audio, core, ranking, spelling, examples
import sys

for module in (audio, core, ranking, spelling, examples):
    sys.modules[f"{__name__}.{module.__name__.split('.')[-1]}"] = module

__all__ = ["VERSION", "Dictionary", "LexCore", "data_path", "normalized"]
