"""Az adatforrások közös felülete."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Mapping
from datetime import date
from typing import Any, NamedTuple

import aiohttp

type Schedule = dict[date, set[str]]


class SourceError(Exception):
    """Az adatforrás hibája."""


class SourceConnectionError(SourceError):
    """A kiszolgáló nem érhető el."""


class SourceSslError(SourceConnectionError):
    """A kiszolgáló tanúsítványa nem ellenőrizhető."""


class SourceFormatError(SourceError):
    """A válasz nem a várt formájú."""


class AddressNotFound(SourceError):
    """A cím nem szerepel a forrásban."""


class Choice(NamedTuple):
    """Egy választható elem: a kiszolgálónak küldött érték és a felirat."""

    value: str
    label: str


class Source(ABC):
    """Egy cím szállítási napjainak lekérdezése."""

    key: str

    def __init__(self, session: aiohttp.ClientSession) -> None:
        """A munkamenet saját sütitárolót kell, hogy kapjon."""
        self._session = session

    @abstractmethod
    async def schedule(self, address: Mapping[str, Any]) -> Schedule:
        """A megadott cím szállítási napjai."""
