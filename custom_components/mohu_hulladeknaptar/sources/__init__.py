"""Adatforrások.

Minden forrás ugyanazt a felületet adja, így új forrás (például a mohu.hu országos
naptára) a többi rész módosítása nélkül hozzáadható a ``SOURCES`` szótárhoz.
"""

from __future__ import annotations

from .base import (
    AddressNotFound,
    Choice,
    Schedule,
    Source,
    SourceConnectionError,
    SourceError,
    SourceFormatError,
    SourceSslError,
)
from .mohu_budapest import MohuBudapest

SOURCES: dict[str, type[Source]] = {MohuBudapest.key: MohuBudapest}

__all__ = [
    "SOURCES",
    "AddressNotFound",
    "Choice",
    "MohuBudapest",
    "Schedule",
    "Source",
    "SourceConnectionError",
    "SourceError",
    "SourceFormatError",
    "SourceSslError",
]
