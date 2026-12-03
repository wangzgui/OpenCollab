"""Native HTTP transport and a real loopback socket, with an explicit close gate.

This is fault scheduling, not an uninstrumented production failure rate estimate.
The only HTTP request is a local GET /probe; no model API is invoked.
"""
import argparse
import asyncio
import json
import tempfile
from unittest.mock import patch

import httpx
import openai

from opencollab.adapters.env import LocalEnvironment
from opencollab.bootstrap import build_session
from opencollab.domain.agent import Agent


async def reproduce_loopback(inject_gate=True):
    handlers = set()
    socket_closed = asyncio.Event()

    async def serve(reader, writer):
        task = asyncio.current_task()
        handlers.add(task)
        try:
            await reader.readuntil(b"\r\n\r\n")
            writer.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\nConnection: keep-alive\r\n\r\nok")
            await writer.drain()
            await reader.read()
            socket_closed.set()
        finally:
            writer.close()
            await writer.wait_closed()
            handlers.discard(task)

    server = await asyncio.start_server(serve, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]
    entered, release = asyncio.Event(), asyncio.Event()
    factory = openai.AsyncOpenAI
    operation = None
    native_stream_close = None
    with tempfile.TemporaryDirectory(prefix="c1-loopback-") as root:
        env = LocalEnvironment(root)

        def native(**kwargs):
            return factory(**kwargs, http_client=httpx.AsyncClient(trust_env=False))

        with patch.object(openai, "AsyncOpenAI", native):
            session = build_session(
                agent=Agent(
                    name="offline", model="offline-close-reproduction", provider="openai",
                    api_key="offline-unused", base_url=f"http://127.0.0.1:{port}/v1",
                    system_prompt="No model requests.", tools=[],
                ), env=env,
            )
        try:
            http = session._llm._openai._client
            response = await http.get(f"http://127.0.0.1:{port}/probe")
            assert response.text == "ok"
            assert type(http._transport) is httpx.AsyncHTTPTransport
            connection = http._transport._pool.connections[0]
            stream = connection._connection._network_stream
            native_socket = stream.get_extra_info("socket")
            native_stream_close = stream.aclose

            async def gated_close():
                entered.set()
                await release.wait()
                await native_stream_close()

            if inject_gate:
                stream.aclose = gated_close
            operation = asyncio.create_task(session.aclose())
            if inject_gate:
                await asyncio.wait_for(entered.wait(), 2)
                operation.cancel("caller")
            first = await asyncio.gather(operation, return_exceptions=True)
            release.set()
            second = await asyncio.gather(session.aclose(), return_exceptions=True)
            if not inject_gate:
                await asyncio.wait_for(socket_closed.wait(), 2)
            result = {
                "transport": type(http._transport).__name__,
                "native_socket_fd_after_retry": native_socket.fileno(),
                "httpx_closed_after_retry": http.is_closed,
                "peer_observed_eof": socket_closed.is_set(),
                "first_exception": type(first[0]).__name__,
                "second_exception": type(second[0]).__name__,
                "requests": ["GET /probe (loopback only)"],
                "model_requests": 0,
                "event_gate_injected_at": type(stream).__name__ + ".aclose" if inject_gate else None,
            }
            return result
        finally:
            release.set()
            if operation is not None:
                await asyncio.gather(operation, return_exceptions=True)
            if native_stream_close is not None:
                await native_stream_close()
            await env.cleanup()
            server.close()
            await server.wait_closed()
            for handler in tuple(handlers):
                handler.cancel()
            await asyncio.gather(*tuple(handlers), return_exceptions=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--normal", action="store_true", help="Run ordinary native close without gate or cancellation")
    args = parser.parse_args()
    row = asyncio.run(reproduce_loopback(inject_gate=not args.normal))
    print(json.dumps(row, indent=2))
    raise SystemExit(1 if row["native_socket_fd_after_retry"] >= 0 else 0)
