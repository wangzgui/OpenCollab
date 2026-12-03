"""Native-client close microbenchmark: no requests; reports instrumented overhead."""

import argparse
import asyncio
import json
import tempfile
import time
import tracemalloc
from unittest.mock import patch

import httpx
import openai

from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.llm.client import LLMClient
from opencollab.bootstrap import build_session
from opencollab.domain.agent import Agent


async def measure(count=200, entry='client'):
    native = openai.AsyncOpenAI

    def factory(**kwargs):
        def no_request(_request):
            raise AssertionError('No request permitted')
        return native(**kwargs, http_client=httpx.AsyncClient(transport=httpx.MockTransport(no_request)))

    directory = tempfile.TemporaryDirectory(prefix='c1-measure-')
    with patch.object(openai, 'AsyncOpenAI', factory):
        if entry == 'client':
            clients = [LLMClient(api_key='offline-unused') for _ in range(count)]
            models = clients
        else:
            clients = [build_session(
                agent=Agent(name='offline', system_prompt='No requests.', tools=[], api_key='offline-unused'),
                env=LocalEnvironment(directory.name),
            ) for _ in range(count)]
            models = [session._llm for session in clients]
    loop = asyncio.get_running_loop()
    previous = loop.get_task_factory()
    created = 0

    def task_factory(loop, coro, **kwargs):
        nonlocal created
        created += 1
        return asyncio.Task(coro, loop=loop, **kwargs)

    loop.set_task_factory(task_factory)
    tracemalloc.start()
    start = time.perf_counter()
    try:
        for client in clients:
            close = client.close if entry == 'client' else client.aclose
            await close()
            await close()
        elapsed = time.perf_counter() - start
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
        loop.set_task_factory(previous)
        directory.cleanup()
    return {'entry': entry, 'clients': count, 'close_calls': count * 2, 'created_tasks': created,
            'elapsed_seconds': elapsed, 'tracemalloc_peak_bytes': peak,
            'all_http_clients_closed': all(client._openai.is_closed() for client in models),
            'model_requests': 0, 'measurement': 'close phase only, native MockTransport, tracemalloc enabled'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entry', choices=['session', 'client'], default='client')
    print(json.dumps(asyncio.run(measure(entry=parser.parse_args().entry)), indent=2))
