"""The ``@timed`` decorator feeding the latency-budget dashboard.

Every measurement is a metric only (a float, in milliseconds) — never raw text —
so it is safe to log and to attach to a :class:`TraceEvent`. See the latency
targets in docs/architecture/03-latency-budget.md.
"""

from __future__ import annotations

import functools
import time
from collections.abc import Awaitable, Callable
from typing import ParamSpec, TypeVar

from shared.logger import get_logger

_P = ParamSpec("_P")
_R = TypeVar("_R")

_log = get_logger("timing")


def timed(label: str) -> Callable[[Callable[_P, _R]], Callable[_P, _R]]:
    """Time a sync or async callable and log its duration in milliseconds."""

    def decorator(func: Callable[_P, _R]) -> Callable[_P, _R]:
        if _is_coroutine(func):

            @functools.wraps(func)
            async def async_wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R:
                start = time.perf_counter()
                try:
                    return await func(*args, **kwargs)  # type: ignore[misc]
                finally:
                    _emit(label, start)

            return async_wrapper  # type: ignore[return-value]

        @functools.wraps(func)
        def sync_wrapper(*args: _P.args, **kwargs: _P.kwargs) -> _R:
            start = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                _emit(label, start)

        return sync_wrapper

    return decorator


def _emit(label: str, start: float) -> None:
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    _log.debug("stage=%s elapsed_ms=%.1f", label, elapsed_ms)


def _is_coroutine(func: Callable[..., object]) -> bool:
    import asyncio

    return asyncio.iscoroutinefunction(func)


class Stopwatch:
    """Context manager returning elapsed milliseconds; handy inside pipeline nodes."""

    def __init__(self) -> None:
        self.elapsed_ms: float = 0.0
        self._start: float = 0.0

    def __enter__(self) -> Stopwatch:
        self._start = time.perf_counter()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.elapsed_ms = (time.perf_counter() - self._start) * 1000.0
