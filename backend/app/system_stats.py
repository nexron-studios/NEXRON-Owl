"""CPU, GPU and memory load of the PC the dashboard runs on.

CPU temperature and power stay ``None``: Windows exposes them only to admin
processes or through a sensor driver such as LibreHardwareMonitor, and neither
is worth a dependency for one number.
"""

from __future__ import annotations

import asyncio
import logging
import shutil
from datetime import datetime

import psutil

from .cli_refresh import run_quiet
from .models import CpuStats, GpuStats, MemoryStats, SystemStats
from .normalize import now

logger = logging.getLogger(__name__)

#: A polling display asks every second or two; sampling more often than this
#: only spawns more ``nvidia-smi`` processes for the same numbers.
SAMPLE_TTL_SECONDS = 2.0

NVIDIA_SMI_TIMEOUT_SECONDS = 3.0

NVIDIA_SMI_QUERY = [
    "nvidia-smi",
    "--query-gpu=name,utilization.gpu,temperature.gpu,power.draw",
    "--format=csv,noheader,nounits",
]


def _number(raw: str) -> float | None:
    """``nvidia-smi`` writes ``[N/A]`` or ``[Not Supported]`` for missing sensors."""
    try:
        return float(raw)
    except ValueError:
        return None


def parse_nvidia_smi(output: str) -> GpuStats | None:
    """Reads the first GPU from ``nvidia-smi`` CSV output."""
    lines = [line for line in output.splitlines() if line.strip()]
    if not lines:
        return None

    fields = [field.strip() for field in lines[0].split(",")]
    if len(fields) != 4 or not fields[0]:
        return None

    name, load, temperature, power = fields
    load_percent = _number(load)
    if load_percent is None:
        return None

    return GpuStats(
        name=name,
        load_percent=load_percent,
        temperature_c=_number(temperature),
        power_w=_number(power),
    )


class SystemStatsService:
    """Samples on demand and serves the last sample for ``SAMPLE_TTL_SECONDS``."""

    def __init__(self) -> None:
        # The first `cpu_percent(interval=None)` always returns 0.0; it only
        # starts the measurement interval the next call reads.
        psutil.cpu_percent(interval=None)
        self._has_nvidia_smi = shutil.which(NVIDIA_SMI_QUERY[0]) is not None
        self._lock = asyncio.Lock()
        self._stats: SystemStats | None = None

    async def stats(self) -> SystemStats:
        async with self._lock:
            stats = self._stats
            if stats is None or self._age(stats.captured_at) >= SAMPLE_TTL_SECONDS:
                self._stats = await self._sample()
            return self._stats

    @staticmethod
    def _age(captured_at: datetime) -> float:
        return (now() - captured_at).total_seconds()

    async def _sample(self) -> SystemStats:
        memory = psutil.virtual_memory()
        return SystemStats(
            cpu=CpuStats(load_percent=psutil.cpu_percent(interval=None)),
            gpu=await self._gpu(),
            memory=MemoryStats(
                used_bytes=memory.total - memory.available, total_bytes=memory.total
            ),
            captured_at=now(),
        )

    async def _gpu(self) -> GpuStats | None:
        if not self._has_nvidia_smi:
            return None

        result = await run_quiet(NVIDIA_SMI_QUERY, timeout=NVIDIA_SMI_TIMEOUT_SECONDS)
        if result is None or result[0] != 0:
            return None
        return parse_nvidia_smi(result[1].decode("utf-8", errors="replace"))
