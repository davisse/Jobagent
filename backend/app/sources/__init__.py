"""Sources de collecte branchables (spec §3 brique 1)."""

from .adzuna import AdzunaSource
from .base import Source
from .manuel import ManuelSource

__all__ = ["Source", "AdzunaSource", "ManuelSource"]
