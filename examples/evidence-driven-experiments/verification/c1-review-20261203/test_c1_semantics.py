"""C1 review: desired behavior plus cancellation-origin and recovery controls."""
import asyncio
import dataclasses
import importlib.util
from pathlib import Path

import pytest
from reproduce_close import reproduce

from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.llm.client import LLMClient
from opencollab.application.session import Session
from opencollab.application.session_lifecycle import close_session_resources
from opencollab.bootstrap.container import build_session_runtime
from opencollab.domain.agent import Agent


@pytest.mark.asyncio
@pytest.mark.parametrize("entry,trigger", [
    ("session", "caller"), ("session", "cleanup"), ("client", "caller"),
    ("session", "normal"), ("client", "normal"),
])
async def test_native_close_eventually_releases_resource(entry, trigger):
    row = await reproduce(entry, trigger)
    assert row["model_requests"] == 0
    assert row["resource_closed_after_retry"], row


@pytest.mark.asyncio
async def test_resetting_framework_latches_is_not_a_native_transport_recovery(monkeypatch):
    original = Session.aclose
    calls = 0

    async def reset_on_retry(self):
        nonlocal calls
        calls += 1
        if calls == 2:
            self._llm_closed = False
            self._llm_close_error = None
            self._llm._closed = False
        return await original(self)

    monkeypatch.setattr(Session, "aclose", reset_on_retry)
    row = await reproduce("session", "caller")
    assert row["second_close"] == {"returned": None}
    assert row["resource_closed_after_retry"] is False
    assert row["events"].count("transport_close_enter") == 1


async def session_with_provider(tmp_path, provider):
    env = LocalEnvironment(str(tmp_path))
    agent = Agent(name="offline", system_prompt="No requests.", tools=[])
    runtime = dataclasses.replace(build_session_runtime(agent=agent, env=env, llm=provider), owns_llm=True)
    return Session(agent=agent, runtime=runtime, env=env), env


@pytest.mark.asyncio
async def test_transport_originated_cancellation_keeps_existing_error_identity(tmp_path):
    error = asyncio.CancelledError("transport-originated")
    calls = []

    class Provider:
        async def close(self):
            calls.append(1)
            assert asyncio.current_task().cancelling() == 0
            raise error

    session, env = await session_with_provider(tmp_path, Provider())
    try:
        for _ in range(2):
            with pytest.raises(asyncio.CancelledError) as caught:
                await session.aclose()
            assert caught.value is error
        assert len(calls) == 1
    finally:
        await env.cleanup()


@pytest.mark.asyncio
async def test_ordinary_asyncio_cancel_does_not_itself_make_the_resource_unretryable():
    entered, release = asyncio.Event(), asyncio.Event()
    completed = []

    async def close():
        entered.set()
        await release.wait()
        completed.append(True)

    task = asyncio.create_task(close())
    await entered.wait()
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    assert not completed
    release.set()
    await close()
    assert completed == [True]


@pytest.mark.asyncio
async def test_same_task_lock_does_not_shield_native_close(monkeypatch):
    lock = asyncio.Lock()
    original = LLMClient.close

    async def locked(self):
        async with lock:
            return await original(self)

    monkeypatch.setattr(LLMClient, "close", locked)
    row = await reproduce("client", "caller")
    assert row["resource_closed_after_retry"] is False


@pytest.mark.asyncio
async def test_hanging_close_under_v2_is_bounded_owned_and_released_after_signal(tmp_path, monkeypatch):
    # Reuse the archived experimental policy; no production module is changed.
    path = Path(__file__).parents[1] / "deep-source-audit/continuation-20261203/experimental_close_owner.py"
    spec = importlib.util.spec_from_file_location("c1_archived_prototype", path)
    prototype = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prototype)
    monkeypatch.setattr(Session, "aclose", Session.aclose)
    monkeypatch.setattr(Session, "pending_cleanup_tasks", Session.pending_cleanup_tasks)
    monkeypatch.setattr(LLMClient, "close", LLMClient.close)
    prototype.pytest_configure(None)
    entered, release = asyncio.Event(), asyncio.Event()
    completed = []

    class Provider:
        async def close(self):
            entered.set()
            await release.wait()
            completed.append(True)

    session, env = await session_with_provider(tmp_path, Provider())
    waiter = asyncio.create_task(session.aclose())
    try:
        await asyncio.wait_for(entered.wait(), 2)
        waiter.cancel("caller")
        with pytest.raises(asyncio.CancelledError):
            await waiter
        owner = session._audit_close_owner
        assert not owner.done() and owner in session.pending_cleanup_tasks
        # A second bounded cleanup expires, but must not destroy the owner.
        assert not await asyncio.wait_for(close_session_resources([session], timeout=0.02), 2)
        assert not owner.done() and not completed
        release.set()
        await asyncio.wait_for(session.aclose(), 2)
        assert owner.done() and completed == [True]
        assert not session.pending_cleanup_tasks
    finally:
        release.set()
        await asyncio.gather(waiter, return_exceptions=True)
        await asyncio.wait_for(session.aclose(), 2)
        await env.cleanup()
