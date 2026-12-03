"""Native nonisolated pool admission cancellation, with deterministic shutdown."""
import asyncio
import os

import pytest

from opencollab.adapters import worktree_pool


@pytest.mark.asyncio
async def test_cancelled_acquire_while_release_waits_does_not_abandon_a_workspace_fd(tmp_path, monkeypatch):
    created = []
    native = worktree_pool.LocalEnvironment

    def construct(*args, **kwargs):
        environment = native(*args, **kwargs)
        created.append(environment)
        return environment

    monkeypatch.setattr(worktree_pool, 'LocalEnvironment', construct)
    pool = worktree_pool.WorktreePool(str(tmp_path), use_worktrees=False)
    current = await pool.acquire('first')
    entered, release = asyncio.Event(), asyncio.Event()
    native_cleanup = current.cleanup

    async def blocked_cleanup():
        entered.set()
        await release.wait()
        await native_cleanup()

    monkeypatch.setattr(current, 'cleanup', blocked_cleanup)
    shutdown = asyncio.create_task(pool.release())
    acquiring = None
    try:
        await asyncio.wait_for(entered.wait(), 2)
        acquiring = asyncio.create_task(pool.acquire('second'))
        for _ in range(100):
            if len(created) == 2:
                break
            await asyncio.sleep(0)
        assert not acquiring.done(), 'Acquire must be waiting behind an active pool release'
        late = created[1] if len(created) > 1 else None
        if late is not None:
            assert late._workspace_fd is not None
            os.fstat(late._workspace_fd)
        acquiring.cancel()
        outcome = await asyncio.gather(acquiring, return_exceptions=True)
        assert isinstance(outcome[0], asyncio.CancelledError)
        release.set()
        await shutdown
        assert late is None or late._workspace_fd is None, (
            'Cancelled admission left an unregistered native workspace fd open'
        )
    finally:
        release.set()
        if acquiring is not None:
            acquiring.cancel()
        await asyncio.gather(*[t for t in (shutdown, acquiring) if t is not None], return_exceptions=True)
        for environment in created:
            await environment.cleanup()
