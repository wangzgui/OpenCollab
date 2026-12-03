"""Deterministic close ownership regressions; no inference or external network."""

from __future__ import annotations

import asyncio
import gc
import tempfile
import weakref

import httpx
import openai
import pytest

from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.llm.client import LLMClient
from opencollab.application.session_lifecycle import close_session_resources
from opencollab.bootstrap import build_session, container, snapshot_session
from opencollab.domain.agent import Agent
from tests.support.session_characterization_test_support import llm_response


class _Transport(httpx.MockTransport):
    def __init__(self, error=None):
        super().__init__(self._forbidden)
        self.entered = asyncio.Event()
        self.release = asyncio.Event()
        self.calls = 0
        self.closed = False
        self.error = error

    def _forbidden(self, request):
        raise AssertionError("No model request is permitted")

    async def aclose(self):
        self.calls += 1
        self.entered.set()
        await self.release.wait()
        if self.error is not None:
            raise self.error
        self.closed = True
        await super().aclose()


def _client(monkeypatch, transport):
    native = openai.AsyncOpenAI
    monkeypatch.setattr(openai, "AsyncOpenAI", lambda **kw: native(
        **kw, http_client=httpx.AsyncClient(transport=transport, trust_env=False),
    ))
    return LLMClient(api_key="offline-unused", base_url="http://127.0.0.1:9/v1")


def _entry(tmp_path, monkeypatch, entry, transport):
    client = _client(monkeypatch, transport)
    if entry == "client":
        return client, client.close
    monkeypatch.setattr(container, "LLMClient", lambda **_kw: client)
    session = build_session(
        agent=Agent(name="offline", system_prompt="No model requests.", tools=[]),
        env=LocalEnvironment(str(tmp_path)),
    )
    return session, session.aclose


@pytest.mark.parametrize("entry", ["session", "client"])
@pytest.mark.parametrize("trigger", ["normal", "caller", "concurrent", "repeated_cancel"])
async def test_native_close_survives_waiter_cancellation(tmp_path, monkeypatch, entry, trigger):
    transport = _Transport()
    owner, close = _entry(tmp_path, monkeypatch, entry, transport)
    waiter = asyncio.create_task(close())
    others = []
    try:
        await asyncio.wait_for(transport.entered.wait(), 2)
        if trigger != "normal":
            waiter.cancel("caller stopped waiting")
            with pytest.raises(asyncio.CancelledError, match="caller stopped waiting"):
                await waiter
            assert not transport.closed
            if entry == "session":
                assert owner.pending_cleanup_tasks
            if trigger in {"concurrent", "repeated_cancel"}:
                others = [asyncio.create_task(close()) for _ in range(3)]
                await asyncio.sleep(0)
                assert all(not task.done() for task in others)
                if trigger == "repeated_cancel":
                    others[0].cancel()
                    with pytest.raises(asyncio.CancelledError):
                        await others.pop(0)
        transport.release.set()
        await asyncio.gather(waiter, *others, return_exceptions=True)
        await close()
        await close()
        assert transport.closed
        assert transport.calls == 1
        if entry == "session":
            assert not owner.pending_cleanup_tasks
    finally:
        transport.release.set()
        await close()


async def test_cleanup_deadline_retains_pending_owner(tmp_path, monkeypatch):
    transport = _Transport()
    session, close = _entry(tmp_path, monkeypatch, "session", transport)
    cleanup = asyncio.create_task(close_session_resources([session, session], timeout=0.01))
    try:
        await asyncio.wait_for(transport.entered.wait(), 2)
        assert await asyncio.wait_for(cleanup, 2) is False
        assert session.pending_cleanup_tasks
        assert not transport.closed
        # Another bounded attempt does not duplicate or destroy the pending close.
        assert await close_session_resources([session], timeout=0.01) is False
        assert transport.calls == 1
        transport.release.set()
        assert await close_session_resources([session], timeout=2) is True
        assert transport.closed
        assert not session.pending_cleanup_tasks
    finally:
        transport.release.set()
        await close()


@pytest.mark.parametrize("entry", ["session", "client"])
@pytest.mark.parametrize("error", [OSError("transport failed"), asyncio.CancelledError("transport cancelled")])
@pytest.mark.parametrize("cancel_waiter", [False, True])
async def test_transport_failure_identity_is_sticky(tmp_path, monkeypatch, entry, error, cancel_waiter):
    transport = _Transport(error)
    _, close = _entry(tmp_path, monkeypatch, entry, transport)
    if cancel_waiter:
        waiter = asyncio.create_task(close())
        await asyncio.wait_for(transport.entered.wait(), 2)
        waiter.cancel("waiter cancellation")
        with pytest.raises(asyncio.CancelledError, match="waiter cancellation"):
            await waiter
    transport.release.set()
    for _ in range(2):
        with pytest.raises(type(error)) as caught:
            await close()
        assert caught.value is error
    assert transport.calls == 1
    assert not transport.closed
    # Synthetic error path owns no socket/file; there is no resource to abandon.


async def test_pending_close_is_retained_after_public_owner_is_dropped():
    from opencollab.application.resource_close import ResourceClose

    entered, release, finished = asyncio.Event(), asyncio.Event(), asyncio.Event()

    async def close():
        entered.set()
        await release.wait()
        finished.set()

    owner = ResourceClose()
    waiter = asyncio.create_task(owner.wait(close))
    await entered.wait()
    operation = weakref.ref(owner.pending[0])
    waiter.cancel()
    with pytest.raises(asyncio.CancelledError):
        await waiter
    del waiter, owner
    await asyncio.sleep(0)
    gc.collect()
    # The operation, rather than its facade, is retained until settlement.
    assert operation() is not None and not operation().done()
    release.set()
    await asyncio.wait_for(finished.wait(), 2)


async def test_resource_close_registry_releases_completed_tasks():
    from opencollab.application.resource_close import ResourceClose, _pending_closes

    before = set(_pending_closes)
    owner = ResourceClose()
    await owner.wait(lambda: asyncio.sleep(0))
    await asyncio.sleep(0)
    assert set(_pending_closes) == before


async def test_last_shared_session_retains_close_after_cancellation(tmp_path, monkeypatch):
    class Forkable(LocalEnvironment):
        def fork_snapshot(self):
            return type(self)(tempfile.mkdtemp(dir=tmp_path))

    transport = _Transport()
    client = _client(monkeypatch, transport)
    monkeypatch.setattr(container, "LLMClient", lambda **_kw: client)
    source = build_session(
        agent=Agent(name="offline", system_prompt="No inference.", tools=[]),
        env=Forkable(str(tmp_path)),
    )
    branch = snapshot_session(source)
    waiter = None
    try:
        await source.aclose()
        assert transport.calls == 0
        waiter = asyncio.create_task(branch.aclose())
        await asyncio.wait_for(transport.entered.wait(), 2)
        waiter.cancel()
        with pytest.raises(asyncio.CancelledError):
            await waiter
        await source.aclose()
        assert branch.pending_cleanup_tasks and client.pending_cleanup_tasks
        assert branch._shared_llm_ownership.owners == 0
        transport.release.set()
        await asyncio.gather(branch.aclose(), branch.aclose())
        assert transport.closed and transport.calls == 1
        assert branch._shared_llm_ownership.owners == 0
    finally:
        transport.release.set()
        if waiter is not None:
            await asyncio.gather(waiter, return_exceptions=True)
        await branch.aclose()
        await source.env.cleanup()
        await branch.env.cleanup()


@pytest.mark.parametrize("entry", ["session", "client"])
async def test_real_socket_closes_after_cancelled_waiter(tmp_path, monkeypatch, entry):
    entered, release, eof = asyncio.Event(), asyncio.Event(), asyncio.Event()
    handlers = set()

    async def serve(reader, writer):
        task = asyncio.current_task()
        handlers.add(task)
        try:
            await reader.readuntil(b"\r\n\r\n")
            writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: keep-alive\r\n\r\nok")
            await writer.drain()
            await reader.read()
            eof.set()
        finally:
            writer.close()
            await writer.wait_closed()
            handlers.discard(task)

    server = await asyncio.start_server(serve, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    owner, close = _entry(tmp_path, monkeypatch, entry, httpx.AsyncHTTPTransport())
    client = owner._llm if entry == "session" else owner
    http = client._openai._client
    operation = None
    native_close = None
    try:
        assert (await http.get(f"http://127.0.0.1:{port}/probe")).text == "ok"
        stream = http._transport._pool.connections[0]._connection._network_stream
        socket = stream.get_extra_info("socket")
        native_close = stream.aclose

        async def gated_close():
            entered.set()
            await release.wait()
            await native_close()

        monkeypatch.setattr(stream, "aclose", gated_close)
        operation = asyncio.create_task(close())
        await asyncio.wait_for(entered.wait(), 2)
        operation.cancel()
        with pytest.raises(asyncio.CancelledError):
            await operation
        assert socket.fileno() >= 0
        release.set()
        await asyncio.wait_for(close(), 2)
        await asyncio.wait_for(eof.wait(), 2)
        assert socket.fileno() == -1
    finally:
        release.set()
        if operation is not None:
            await asyncio.gather(operation, return_exceptions=True)
        if native_close is not None:
            await native_close()
        await http.aclose()
        server.close()
        await server.wait_closed()
        remaining = tuple(handlers)
        for task in remaining:
            task.cancel()
        await asyncio.gather(*remaining, return_exceptions=True)


async def test_cleanup_observation_keeps_current_execution_owner(tmp_path):
    observed = {}

    class Model:
        async def complete(self, messages, **kwargs):
            current = asyncio.current_task()
            observed['execution'] = current in session.pending_execution_tasks
            observed['cleanup'] = current in session.pending_cleanup_tasks
            return llm_response(content='finished')

    session = build_session(
        agent=Agent(name='offline', system_prompt='Return the marker.', tools=[]),
        env=LocalEnvironment(str(tmp_path)), llm=Model(),
    )
    try:
        await session.add_user_message('finish')
        assert await session.run_loop() == 'finished'
        assert observed == {'execution': True, 'cleanup': True}
    finally:
        await session.aclose()
