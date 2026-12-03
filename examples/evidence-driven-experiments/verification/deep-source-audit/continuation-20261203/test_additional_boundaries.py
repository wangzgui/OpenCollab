"""Additional offline boundary checks; no model transport requests."""
import asyncio
import dataclasses

import httpx
import openai
import pytest

from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.llm.client import LLMClient
from opencollab.application.session import Session
from opencollab.bootstrap.container import build_session_runtime
from opencollab.domain.agent import Agent


@pytest.mark.asyncio
async def test_concurrent_close_cannot_report_completion_before_transport_settles(tmp_path):
    entered, release = asyncio.Event(), asyncio.Event()

    class Provider:
        closed = False

        async def close(self):
            entered.set()
            await release.wait()
            self.closed = True

    env = LocalEnvironment(str(tmp_path))
    provider = Provider()
    agent = Agent(name='offline', system_prompt='No model request.', tools=[])
    runtime = dataclasses.replace(build_session_runtime(agent=agent, env=env, llm=provider), owns_llm=True)
    session = Session(agent=agent, runtime=runtime, env=env)
    first = asyncio.create_task(session.aclose())
    second = None
    try:
        await asyncio.wait_for(entered.wait(), 2)
        second = asyncio.create_task(session.aclose())
        await asyncio.sleep(0)
        assert not second.done() or provider.closed, 'Second close returned while the first transport close is blocked'
    finally:
        release.set()
        await asyncio.gather(*[t for t in (first, second) if t is not None], return_exceptions=True)
        await env.cleanup()


@pytest.mark.asyncio
async def test_direct_native_client_close_keeps_an_owner_after_cancellation(monkeypatch):
    entered, release = asyncio.Event(), asyncio.Event()
    finished = []
    original = openai.AsyncOpenAI

    class Transport(httpx.MockTransport):
        async def aclose(self):
            entered.set()
            await release.wait()
            finished.append(True)
            await super().aclose()

    def factory(**kwargs):
        def forbidden(_request):
            raise AssertionError('No model request is permitted')
        return original(**kwargs, http_client=httpx.AsyncClient(transport=Transport(forbidden)))

    monkeypatch.setattr(openai, 'AsyncOpenAI', factory)
    client = LLMClient(api_key='offline-unused', base_url='http://127.0.0.1:9/v1')
    closer = asyncio.create_task(client.close())
    try:
        await asyncio.wait_for(entered.wait(), 2)
        closer.cancel()
        await asyncio.sleep(0)
        release.set()
        await asyncio.gather(closer, return_exceptions=True)
        await client.close()
        assert finished, 'Client claims closed, but native transport close never completed'
    finally:
        release.set()
        await asyncio.gather(closer, return_exceptions=True)
