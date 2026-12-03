"""Experimental pytest plugin, NOT a production framework patch.

This isolates whether retaining a shielded close owner resolves the reproduced
cancellation failures. Public API/lifecycle design still needs separate review.
"""
import asyncio
from functools import wraps

from opencollab.adapters.llm.client import LLMClient
from opencollab.application.async_timeout import consume_task_result
from opencollab.application.session import Session


def _owned_close(original):
    @wraps(original)
    async def close(self):
        owner = getattr(self, '_audit_close_owner', None)
        if owner is None:
            async def settle():
                try:
                    await original(self)
                except BaseException as error:
                    # Preserve a transport-originated cancellation object as a
                    # value. A cancelled Task alone cannot replay its identity.
                    return error
                return None

            owner = asyncio.create_task(settle())
            self._audit_close_owner = owner
            owner.add_done_callback(consume_task_result)
        error = await asyncio.shield(owner)
        if error is not None:
            raise error
    return close


def pytest_configure(config):
    del config
    original_pending = Session.pending_cleanup_tasks.fget

    def pending(self):
        tasks = set(original_pending(self))
        owner = getattr(self, '_audit_close_owner', None)
        if owner is not None and not owner.done() and owner is not asyncio.current_task():
            tasks.add(owner)
        return tuple(tasks)

    Session.aclose = _owned_close(Session.aclose)
    Session.pending_cleanup_tasks = property(pending)
    LLMClient.close = _owned_close(LLMClient.close)
