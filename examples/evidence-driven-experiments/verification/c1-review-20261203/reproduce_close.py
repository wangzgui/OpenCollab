"""Offline native-close reproduction; no model requests or real credential.

Run: python reproduce_close.py --entry session --trigger cleanup
Exit 1 demonstrates an unclosed resource after the framework close and retry.
Exit 0 is expected for --trigger normal. JSON records state before manual cleanup.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch

import httpx
import openai

from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.llm.client import LLMClient
from opencollab.application.session_lifecycle import close_session_resources
from opencollab.bootstrap import build_session
from opencollab.domain.agent import Agent


async def reproduce(entry="session", trigger="cleanup"):
    if entry == "client" and trigger == "cleanup":
        raise ValueError("close_session_resources is a Session helper; choose caller or normal for client")
    entered, release = asyncio.Event(), asyncio.Event()
    events = []
    requests = []
    native_factory = openai.AsyncOpenAI
    with tempfile.TemporaryDirectory(prefix="opencollab-close-") as directory:
        resource = (Path(directory) / "synthetic-owned-resource").open("wb")

        class Transport(httpx.MockTransport):
            async def aclose(self):
                events.append("transport_close_enter")
                entered.set()
                try:
                    await release.wait()
                except asyncio.CancelledError:
                    events.append("transport_close_interrupted")
                    raise
                resource.close()
                events.append("transport_close_complete")
                await super().aclose()

        def forbidden_request(request):
            requests.append(request.method)
            raise AssertionError("This reproduction must not send any model request")

        def factory(**kwargs):
            return native_factory(
                **kwargs, http_client=httpx.AsyncClient(transport=Transport(forbidden_request))
            )

        environment = LocalEnvironment(directory)
        with patch.object(openai, "AsyncOpenAI", factory):
            if entry == "session":
                owner = build_session(
                    agent=Agent(
                        name="offline", model="offline-close-reproduction", provider="openai",
                        api_key="offline-unused", base_url="http://127.0.0.1:9/v1",
                        system_prompt="No model request is permitted.", tools=[],
                    ),
                    env=environment,
                )
                close = owner.aclose
            else:
                owner = LLMClient(
                    model="offline-close-reproduction",
                    api_key="offline-unused", base_url="http://127.0.0.1:9/v1",
                )
                close = owner.close
        worker = None
        try:
            if trigger == "normal":
                release.set()
            worker = asyncio.create_task(
                close_session_resources([owner], timeout=0.02) if trigger == "cleanup" else close()
            )
            await asyncio.wait_for(entered.wait(), timeout=2)
            if trigger == "caller":
                worker.cancel("explicit caller cancellation")
            try:
                first = await worker
                first_status = {"returned": first}
            except asyncio.CancelledError as error:
                first_status = {"raised": type(error).__name__, "message": str(error)}
            closed_after_first = resource.closed
            release.set()
            await asyncio.sleep(0)
            try:
                second = await asyncio.wait_for(close(), timeout=2)
                second_status = {"returned": second}
            except BaseException as error:
                second_status = {"raised": type(error).__name__, "message": str(error)}
            result = {
                "entry": entry, "trigger": trigger,
                "first_close": first_status, "second_close": second_status,
                "resource_closed_after_first": closed_after_first,
                "resource_closed_after_retry": resource.closed,
                "events": events, "model_requests": len(requests),
                "synthetic_resource": True,
                "manual_cleanup_runs_after_this_observation": True,
            }
            return result
        finally:
            release.set()
            if worker is not None:
                await asyncio.gather(worker, return_exceptions=True)
            resource.close()
            await environment.cleanup()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entry", choices=["session", "client"], default="session")
    parser.add_argument("--trigger", choices=["caller", "cleanup", "normal"], default="cleanup")
    args = parser.parse_args()
    for name in ("OPENCOLLAB_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY"):
        os.environ.pop(name, None)  # Process only; never changes protected local configuration.
    result = asyncio.run(reproduce(args.entry, args.trigger))
    print(json.dumps(result, indent=2))
    return 0 if result["resource_closed_after_retry"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
