"""Native file ownership probes using only synthetic temporary workspaces."""
from __future__ import annotations

import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from opencollab.adapters import _env_local
from opencollab.adapters.env import LocalEnvironment


@pytest.mark.asyncio
async def test_failed_exclusive_temporary_create_does_not_claim_an_existing_file(tmp_path, monkeypatch):
    name = 'reserved-' + '1' * 32 + '.txt'
    sentinel = tmp_path / name
    sentinel.write_text('UNOWNED ORIGINAL')
    # Deterministic O_EXCL collision: the existing file is never framework-owned.
    monkeypatch.setattr(_env_local.uuid, 'uuid4', lambda: SimpleNamespace(hex='1' * 32))
    env = LocalEnvironment(str(tmp_path))
    with pytest.raises(FileExistsError):
        await env.write_temp_file('candidate', prefix='reserved-', suffix='.txt')
    assert sentinel.read_text() == 'UNOWNED ORIGINAL'
    await env.cleanup()
    assert sentinel.exists() and sentinel.read_text() == 'UNOWNED ORIGINAL'


@pytest.mark.asyncio
@pytest.mark.parametrize('cleanup', ['remove_file', 'cleanup'])
async def test_temporary_name_reuse_does_not_delete_an_unowned_successor(tmp_path, cleanup):
    env = LocalEnvironment(str(tmp_path))
    temporary = Path(await env.write_temp_file('OWNED', prefix='candidate-', suffix='.txt'))
    moved = tmp_path / 'original-moved-aside.txt'
    temporary.rename(moved)
    successor = tmp_path / 'successor.txt'
    successor.write_text('UNOWNED SUCCESSOR')
    os.replace(successor, temporary)
    try:
        if cleanup == 'remove_file':
            try:
                await env.remove_file(str(temporary))
            except OSError:
                pass  # Explicit refusal is acceptable; removing the successor is not.
        else:
            try:
                await env.cleanup()
            except OSError:
                pass
        assert temporary.exists() and temporary.read_text() == 'UNOWNED SUCCESSOR'
        assert moved.read_text() == 'OWNED'
    finally:
        # This helper can fail closed; the probe never removes the user's files.
        try:
            await env.cleanup()
        except OSError:
            pass
