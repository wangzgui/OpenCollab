"""SDK cleanup must retain model closure after its bounded wait expires."""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from opencollab import OpenCollab, RunControl, RunError
from opencollab.application.workflow import WorkflowContext
from opencollab.bootstrap import agent_runtime, container
from opencollab.bootstrap._workflow_runtime_cleanup import _abort_session_environments
from tests.support.session_characterization_test_support import FakeLLMClient, llm_response


@pytest.mark.parametrize("boundary", ["agent", "workflow", "workflow_waiter"])
async def test_bounded_sdk_cleanup_preserves_transport_owner(tmp_path, monkeypatch, boundary):
    started, release, finished = asyncio.Event(), asyncio.Event(), asyncio.Event()
    events, sessions, models = [], [], []
    build = agent_runtime.build_session

    def observe(**kwargs):
        session = build(**kwargs)
        sessions.append(session)
        return session

    class Model(FakeLLMClient):
        supports_close_continuation = True

        def __init__(self, **kwargs):
            super().__init__([llm_response(content="finished")])
            self.close_calls = 0
            models.append(self)

        async def close(self):
            self.close_calls += 1
            started.set()
            await release.wait()
            finished.set()

    monkeypatch.setattr(container, "LLMClient", Model)
    monkeypatch.setattr(agent_runtime, "build_session", observe)
    operation = asyncio.create_task(OpenCollab(tmp_path, model="fixture").agent2(
        "finish", system_prompt="sys", tools=(), trace=False, cleanup_timeout=0.01,
        run_control=RunControl(on_event=events.append),
    ))
    try:
        await asyncio.wait_for(started.wait(), 2)
        with pytest.raises(RunError, match="cleanup or persistence"):
            await asyncio.wait_for(asyncio.shield(operation), 2)
        session = sessions[0]
        assert session.pending_close_tasks
        assert not finished.is_set()
        assert not any(event.type == "cleanup_completed" for event in events)
        if boundary == "workflow":
            ctx = SimpleNamespace(
                sessions=sessions, pending_cleanup_tasks=session.pending_cleanup_tasks,
                _cleanup_environment=False,
            )
            assert await _abort_session_environments(ctx, timeout=0.01) is True
        if boundary == "workflow_waiter":
            checking = asyncio.Event()

            class Context:
                @property
                def pending_cleanup_tasks(self):
                    checking.set()
                    return session.pending_cleanup_tasks

            waiter = asyncio.create_task(WorkflowContext.wait_for_pending_cleanup(Context()))
            await checking.wait()
            waiter.cancel()
            with pytest.raises(asyncio.CancelledError):
                await waiter
        assert await agent_runtime._terminate_session_tasks(session, 0.01) is False
        assert session.pending_close_tasks
        release.set()
        await session.aclose()
        assert finished.is_set() and models[0].close_calls == 1
        assert not session.pending_cleanup_tasks
        assert len([event for event in events if event.type == "cleanup_completed"]) == 1
    finally:
        release.set()
        await asyncio.gather(operation, return_exceptions=True)
        for session in sessions:
            await session.aclose()
