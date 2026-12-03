"""Local and SQLite ownership controls; no Git, Docker or VM service needed."""
import asyncio

import pytest

from opencollab.adapters._vm_leases import VMCapacityError, _VMLeases
from opencollab.adapters.env import LocalEnvironment
from opencollab.adapters.vm_config import VMConnection, VMResource
from opencollab.adapters.worktree_pool import WorktreePool


@pytest.mark.asyncio
async def test_pool_closes_its_own_environment_but_not_a_borrowed_one(tmp_path):
    owned_pool = WorktreePool(str(tmp_path), use_worktrees=False)
    owned = await owned_pool.acquire('owned')
    await owned_pool.release()
    assert owned._workspace_fd is None
    borrowed = LocalEnvironment(str(tmp_path))
    borrowed_pool = WorktreePool(str(tmp_path), use_worktrees=False, base_environment=borrowed)
    try:
        assert await borrowed_pool.acquire('borrower') is borrowed
        await borrowed_pool.release()
        assert borrowed._workspace_fd is not None and not borrowed.revoked
    finally:
        await borrowed.cleanup()


@pytest.mark.asyncio
async def test_vm_lease_identity_survives_wrong_owner_and_releases_for_peer(tmp_path):
    resource = VMResource('synthetic', VMConnection('localhost', 'offline'), '/workspace', '/state')
    database = str(tmp_path/'leases.sqlite')
    first = _VMLeases(database, [resource], wait_timeout=0)
    peer = _VMLeases(database, [resource], wait_timeout=0)
    assert await first.acquire('owner-a') == resource
    try:
        with pytest.raises(VMCapacityError):
            await peer.acquire('owner-b')
        with pytest.raises(RuntimeError):
            peer.release(resource, 'owner-b')
        with pytest.raises(VMCapacityError):
            await peer.acquire('owner-b')
    finally:
        first.release(resource, 'owner-a')
    assert await peer.acquire('owner-b') == resource
    peer.release(resource, 'owner-b')


@pytest.mark.asyncio
async def test_closing_vm_pool_does_not_claim_capacity(tmp_path):
    resource = VMResource('synthetic', VMConnection('localhost', 'offline'), '/workspace', '/state')
    leases = _VMLeases(str(tmp_path/'leases.sqlite'), [resource], wait_timeout=0)
    closing = asyncio.Event()
    closing.set()
    with pytest.raises(RuntimeError):
        await leases.acquire('cancelled-owner', closing)
    assert await leases.acquire('next-owner') == resource
    leases.release(resource, 'next-owner')


@pytest.mark.asyncio
async def test_pool_constructor_failure_does_not_leave_inflight_admission(tmp_path, monkeypatch):
    from opencollab.adapters import worktree_pool

    def fail(*_args, **_kwargs):
        raise OSError('offline injected constructor failure')

    pool = WorktreePool(str(tmp_path), use_worktrees=False)
    monkeypatch.setattr(worktree_pool, 'LocalEnvironment', fail)
    with pytest.raises(OSError):
        await pool.acquire('failed')
    await asyncio.wait_for(pool.release(), 1)
