"""Retained asynchronous resource closure, separate from cancellable waiters."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

# asyncio keeps weak references to Tasks. Retain unfinished cleanup even when
# the caller drops its Session/client after a bounded teardown returns.
_pending_closes: set[asyncio.Task[BaseException | None]] = set()


class ResourceClose:
    """Run one close operation; let independent callers stop waiting for it.

    The owner settles to an exception *value* so a transport-originated
    CancelledError retains its identity across repeated waits. Caller cancellation
    is propagated by shield and is never stored as the resource's close outcome.
    Pending closure still requires a running event loop and a cooperative resource;
    this cannot guarantee release after loop shutdown or an indefinite provider hang.
    """

    def __init__(self) -> None:
        self._task: asyncio.Task[BaseException | None] | None = None

    @property
    def pending(self) -> tuple[asyncio.Task[BaseException | None], ...]:
        task = self._task
        return (task,) if task is not None and not task.done() else ()

    async def wait(self, close: Callable[[], Awaitable[None]]) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._settle(close), name="resource-close")
            _pending_closes.add(self._task)
            self._task.add_done_callback(_pending_closes.discard)
        error = await asyncio.shield(self._task)
        if error is not None:
            raise error

    @staticmethod
    async def _settle(close: Callable[[], Awaitable[None]]) -> BaseException | None:
        try:
            await close()
        except BaseException as error:
            return error
        return None
