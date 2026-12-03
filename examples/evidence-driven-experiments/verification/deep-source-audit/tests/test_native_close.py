"""Actual OpenAI/httpx close path; no network request and no paid provider."""
from __future__ import annotations

import asyncio

import httpx
import openai
import pytest

from opencollab.adapters.env import LocalEnvironment
from opencollab.application.session_lifecycle import close_session_resources
from opencollab.bootstrap import build_session
from opencollab.domain.agent import Agent


@pytest.mark.asyncio
@pytest.mark.parametrize('trigger', ['caller_cancel', 'cleanup_deadline'])
async def test_native_transport_close_is_not_permanently_abandoned(tmp_path, monkeypatch, trigger):
    entered, release = asyncio.Event(), asyncio.Event()
    resource = (tmp_path / 'owned-transport-resource').open('wb')
    calls = []
    original = openai.AsyncOpenAI

    class Transport(httpx.MockTransport):
        async def aclose(self):
            calls.append('close_enter')
            entered.set()
            await release.wait()
            resource.close()
            calls.append('close_finished')
            await super().aclose()

    def client(**kwargs):
        def forbidden_request(_request):
            raise AssertionError('This probe must not make model requests')

        return original(**kwargs, http_client=httpx.AsyncClient(transport=Transport(forbidden_request)))

    monkeypatch.setattr(openai, 'AsyncOpenAI', client)
    environment = LocalEnvironment(str(tmp_path))
    session = build_session(
        agent=Agent(name='offline', system_prompt='No model request.', model='gpt-4o',
                    provider='openai', api_key='offline-unused', base_url='http://127.0.0.1:9/v1'),
        env=environment,
    )
    operation = asyncio.create_task(
        session.aclose() if trigger == 'caller_cancel' else close_session_resources([session], timeout=0.02)
    )
    try:
        await asyncio.wait_for(entered.wait(), 2)
        if trigger == 'caller_cancel':
            operation.cancel()
            await asyncio.sleep(0)
            release.set()
        else:
            assert not await asyncio.wait_for(operation, 2)
            release.set()
        await asyncio.gather(operation, return_exceptions=True)
        retried = await asyncio.gather(session.aclose(), return_exceptions=True)
        assert resource.closed, {'native_close_events': calls, 'retry': repr(retried)}
    finally:
        release.set()
        await asyncio.gather(operation, return_exceptions=True)
        # The probe owns this synthetic resource if framework cleanup lost it.
        resource.close()
        await environment.cleanup()
