"""Obsługa LAM05 bez zależności od Home Assistant.

Ramki i transport daje broadlink-async. Stan czytany jest z surowych bajtów, bo dekoder trybu
w bibliotece myli się, gdy bajt 57 wynosi 0 (tak jest w LAM05 z firmware 10026).
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

import broadlink_async

DEVTYPE = 0x4EC2
MAX_SPEED = 121

OFF, AUTO, NIGHT, TURBO, MANUAL = "off", "auto", "night", "turbo", "manual"
# Bajt 55 bez bitu 0 (norma US/CN) i bitu 6 (App Control).
_MODE_BY_STATE = {0x80: OFF, 0xA4: AUTO, 0x94: NIGHT, 0x8C: TURBO, 0x84: MANUAL}
_MODE_ARG = {OFF: 1, AUTO: 2, NIGHT: 6, TURBO: 7}
_STANDARD_ARG = {"cn": 9, "us": 10}
_GET, _SET = 2, 1
_ACTION_SPEED, _ACTION_MODE = 1, 2
_STEP_DELAY = 2.0


class NotLam05(Exception):
    """Pod tym adresem jest inne urządzenie Broadlink."""


@dataclass(frozen=True)
class State:
    """Stan odczytany ze sterownika. Pola z oczyszczacza są None, gdy go nie ma."""

    co2: int
    formaldehyde: float
    tvoc: int
    pm1: int
    pm2_5: int
    pm10: int
    standard: str
    app_control: bool
    purifier_online: bool
    mode: str | None
    speed: int | None
    temperature: float | None
    humidity: int | None
    filter_pre: int | None
    filter_hepa: int | None
    filter_carbon: int | None


def parse(data: bytes) -> State:
    """Dekoduje odpowiedź na odczyt stanu."""
    if len(data) < 58:
        raise ValueError(f"Za krótka odpowiedź: {len(data)} bajtów")

    def word(offset: int) -> int:
        return data[offset] | data[offset + 1] << 8

    online = bool(data[55] & 0x80)
    # Zaraz po połączeniu oczyszczacza temperatura i wilgotność bywają zerami.
    climate = online and (word(27) != 0 or data[29] != 0)
    return State(
        co2=word(31),
        formaldehyde=word(33) / 100,
        tvoc=word(35) * 10,
        pm1=word(37),
        pm2_5=word(39),
        pm10=word(41),
        standard="us" if data[55] & 0x01 else "cn",
        app_control=not data[55] & 0x40,
        purifier_online=online,
        mode=_MODE_BY_STATE.get(data[55] & 0xBC) if online else None,
        speed=data[56] if online else None,
        temperature=word(27) / 10 if climate else None,
        humidity=data[29] if climate else None,
        filter_pre=data[24] if online else None,
        filter_hepa=data[25] if online else None,
        filter_carbon=data[26] if online else None,
    )


class Lam05:
    """Połączenie z jednym sterownikiem."""

    def __init__(self, device) -> None:
        self._device = device
        self._lock = asyncio.Lock()

    @classmethod
    async def connect(cls, host: str) -> Lam05:
        device = await broadlink_async.hello(host)
        if device.devtype != DEVTYPE:
            await device.aclose()
            raise NotLam05(f"Typ urządzenia {device.devtype:#06x}, oczekiwano {DEVTYPE:#06x}")
        await device.auth()
        return cls(device)

    @property
    def mac(self) -> str:
        return self._device.mac.hex()

    async def close(self) -> None:
        await self._device.aclose()

    async def read(self) -> State:
        async with self._lock:
            return await self._read()

    async def set_mode(self, mode: str) -> None:
        """off, auto, night albo turbo."""
        if mode not in _MODE_ARG:
            raise ValueError(f"Nieznany tryb: {mode}")
        async with self._lock:
            if mode in (NIGHT, TURBO):
                await self._leave_off()
            await self._command(_ACTION_MODE, _MODE_ARG[mode])

    async def set_speed(self, speed: int) -> None:
        """Tryb ręczny z prędkością 0-121. Przy 0 wentylator stoi."""
        if not 0 <= speed <= MAX_SPEED:
            raise ValueError(f"Prędkość poza zakresem 0-{MAX_SPEED}: {speed}")
        async with self._lock:
            await self._leave_off()
            await self._command(_ACTION_SPEED, speed)

    async def set_standard(self, standard: str) -> None:
        """Norma jakości powietrza: us albo cn."""
        async with self._lock:
            await self._command(_ACTION_MODE, _STANDARD_ARG[standard])

    async def _read(self) -> State:
        return parse(await self._device._send(_GET))

    async def _command(self, action: int, argument: int) -> None:
        await self._device._send(_SET, action, argument)

    async def _leave_off(self) -> None:
        """Z wyłączenia sterownik przyjmuje tylko OFF i AUTO."""
        if (await self._read()).mode == OFF:
            await self._command(_ACTION_MODE, _MODE_ARG[AUTO])
            await asyncio.sleep(_STEP_DELAY)
