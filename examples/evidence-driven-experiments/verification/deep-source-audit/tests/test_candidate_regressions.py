"""Desired-behavior regressions: failures are retained as audit evidence."""
from __future__ import annotations

import asyncio
import dataclasses
import json

import pytest

from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.trace import Tracer
from opencollab.application.session import Session
from opencollab.application.session_lifecycle import close_session_resources
from opencollab.application.workflow_budget import WorkflowBudget, _BudgetLease
from opencollab.bootstrap.container import build_session_runtime
from opencollab.domain.agent import Agent


@pytest.mark.parametrize('payload_bytes', [128, 1_100_000])
def test_a_valid_record_can_be_reopened_without_losing_the_step(tmp_path, payload_bytes):
    recorder = Tracer('offline', str(tmp_path))
    recorder.log_step('tool_exec', {'content': 'x' * payload_bytes})
    recorder.close()
    original = (tmp_path / 'offline.jsonl').read_bytes()
    assert json.loads(original)['step'] == 1
    assert json.loads(original)['payload']['content'] == 'x' * payload_bytes
    # The writer accepted the complete valid record; reopening must preserve it.
    reopened = Tracer('offline', str(tmp_path))
    try:
        reopened.log_step('session_terminal', {'phase': 'done'})
    finally:
        reopened.close()
    rows = [json.loads(line) for line in (tmp_path / 'offline.jsonl').read_text().splitlines()]
    assert [row['step'] for row in rows] == [1, 2]


class ClosingProvider:
    def __init__(self):
        self.entered = asyncio.Event()
        self.release = asyncio.Event()
        self.closed = False
        self.close_calls = 0

    async def close(self):
        self.close_calls += 1
        self.entered.set()
        await self.release.wait()
        self.closed = True


def owned_session(tmp_path):
    environment = LocalEnvironment(str(tmp_path))
    provider = ClosingProvider()
    agent = Agent(name='offline', system_prompt='No model requests are made.', tools=[])
    runtime = build_session_runtime(agent=agent, env=environment, llm=provider)
    # Runtime ownership is an explicit composition-root contract, not a stub of close().
    runtime = dataclasses.replace(runtime, owns_llm=True)
    return Session(agent=agent, runtime=runtime, env=environment), provider, environment


@pytest.mark.asyncio
async def test_cancelled_close_keeps_a_transport_owner_or_allows_retry(tmp_path):
    session, provider, environment = owned_session(tmp_path)
    closer = asyncio.create_task(session.aclose())
    try:
        await asyncio.wait_for(provider.entered.wait(), 2)
        closer.cancel()
        await asyncio.sleep(0)
        provider.release.set()
        await asyncio.gather(closer, return_exceptions=True)
        retried = await asyncio.gather(session.aclose(), return_exceptions=True)
        assert provider.closed, {'close_calls': provider.close_calls, 'retry': repr(retried)}
    finally:
        provider.release.set()
        await asyncio.gather(closer, return_exceptions=True)
        await environment.cleanup()


@pytest.mark.asyncio
async def test_bounded_resource_cleanup_can_eventually_close_the_owned_transport(tmp_path):
    session, provider, environment = owned_session(tmp_path)
    bounded = asyncio.create_task(close_session_resources([session], timeout=0.02))
    try:
        await asyncio.wait_for(provider.entered.wait(), 2)
        assert not await asyncio.wait_for(bounded, 2)
        provider.release.set()
        await asyncio.sleep(0)
        retried = await close_session_resources([session], timeout=0.1)
        assert retried and provider.closed, {'retried': retried, 'closed': provider.closed}
    finally:
        provider.release.set()
        await asyncio.gather(bounded, return_exceptions=True)
        await environment.cleanup()


def test_equal_grants_keep_distinct_lease_identity():
    budget = WorkflowBudget(200, [])
    first = _BudgetLease(total=100, reserved=100, sessions=[])
    second = _BudgetLease(total=100, reserved=100, sessions=[])
    budget.reserve(first)
    budget.reserve(second)
    budget.release(second)
    assert budget._leases == [first] and budget._leases[0] is first
    budget.release(first)
    assert budget.remaining() == 200
