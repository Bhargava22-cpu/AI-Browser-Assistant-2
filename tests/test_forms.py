from unittest.mock import AsyncMock

import pytest

from app.agent.runner import Runtime, manager
from app.services import extension_forms
from app.services.form_filling.models import FieldSpec, FieldType
from test_workflows import use_model, call, wait_job


async def test_failed_followup_fill_is_not_remembered(monkeypatch):
    field = FieldSpec('sport', 'Favourite sport', FieldType.TEXT)
    runtime = Runtime('task', missing_fields=[field], client_id='client')
    runtime.save_answers = AsyncMock()
    monkeypatch.setattr(extension_forms, 'match_reply_to_fields', lambda *args: {'sport': 'Football'})
    monkeypatch.setattr(extension_forms, 'apply', AsyncMock(side_effect=ValueError('Detached field')))
    with pytest.raises(ValueError, match='Detached field'):
        await extension_forms.answer(runtime, 'Football')
    runtime.save_answers.assert_not_awaited()
    assert runtime.missing_fields == [field]


async def test_paused_workflow_can_be_cancelled(client, monkeypatch):
    use_model(monkeypatch, [call('ask_user', {'question': 'Which page?'}, '1')])
    task_id = (await client.post('/command', json={'command': 'Read a page',
        'client_id': '11111111-1111-4111-8111-111111111111'})).json()['task_id']
    await wait_job()
    assert (await client.post(f'/tasks/{task_id}/cancel')).json()['status'] == 'cancelled'
    assert manager.active is None


async def test_commands_require_an_extension_client(client):
    response = await client.post('/command', json={'command': 'Read this page'})
    assert response.status_code == 422
