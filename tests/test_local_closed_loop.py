"""Credential-free acceptance: real agent loop and tools, scripted model decisions."""
import asyncio
import json
import socket
import pytest
from types import SimpleNamespace

from shared.agent import core
from shared.agent.tools import ToolRegistry
from shared.agent.types import AgentContext
from shared.llm import LLMResponse
from planning_bot.app.agent_tools import apply_kanban_task, get_kanban
from planning_bot.core.config import KANBAN_COLUMNS
from planning_bot.services.kanban import KanbanBoard


def test_agent_creates_reads_completes_and_reopens_board(tmp_path, monkeypatch):
    monkeypatch.setenv('KANBAN_AGENT_WRITES', '1')
    monkeypatch.setenv('VAULT_PATH', str(tmp_path))
    monkeypatch.setenv('AGENT_ROOT', str(tmp_path))
    monkeypatch.setattr(socket, 'create_connection', lambda *a, **k: (_ for _ in ()).throw(AssertionError('Network forbidden')))
    monkeypatch.setattr('shared.agent.trace.start_run', lambda **kwargs: None)
    monkeypatch.setattr('shared.agent.verify.verify_enabled', lambda: False)
    monkeypatch.setattr(core, 'cascade_enabled', lambda: False)
    path = tmp_path / 'board.md'
    path.write_text('\n\n'.join('## ' + column + '\n' for column in KANBAN_COLUMNS) + '\n', encoding='utf-8')
    board = KanbanBoard(path)
    board.state_file = tmp_path / 'state.json'
    registry = ToolRegistry()
    registry.register(apply_kanban_task)
    registry.register(get_kanban)

    async def select(*args, **kwargs):
        return ['apply_kanban_task', 'get_kanban']
    monkeypatch.setattr(core, 'select_tools', select)
    title = 'Offline acceptance task'

    class ScriptedModel:
        """Test fixture only; no claim to natural-language model intelligence."""
        calls = 0
        async def chat_with_tools(self, *args, **kwargs):
            self.calls += 1
            if self.calls > 1:
                assert any(message.get('role') == 'tool' for message in args[0])
            tasks = board.get_tasks(exclude_today=False, include_archive=False)
            if self.calls == 1:
                name, arguments = 'apply_kanban_task', {'action': 'create', 'title': title}
            elif self.calls == 2:
                assert len(tasks) == 1 and tasks[0]['title'] == title
                name, arguments = 'get_kanban', {}
            elif self.calls == 3:
                name, arguments = 'apply_kanban_task', {'action': 'complete', 'task_id': tasks[0]['task_id']}
            elif self.calls == 4:
                assert tasks[0]['completed']
                name, arguments = 'get_kanban', {}
            else:
                return LLMResponse(text='Local acceptance finished.', tool_calls=[], raw={})
            return LLMResponse(text='', tool_calls=[{'id': str(self.calls), 'type': 'function',
                'function': {'name': name, 'arguments': json.dumps(arguments)}}], raw={})

    ctx = AgentContext(user_id=1, domain='planning', question='Run the local acceptance scenario',
                       system_prompt='Test fixture', extras={'bot': SimpleNamespace(kanban=board, logger=None)})
    model = ScriptedModel()
    answer = asyncio.run(core.run_agent(ctx, registry, model, max_iters=6))
    assert answer and model.calls == 5
    reopened = KanbanBoard(path)
    reopened.state_file = board.state_file
    tasks = reopened.get_tasks(exclude_today=False, include_archive=False)
    assert len(tasks) == 1 and tasks[0]['title'] == title and tasks[0]['completed']


def test_failed_replace_keeps_previous_board(tmp_path, monkeypatch):
    path = tmp_path / 'board.md'
    path.write_text('original board', encoding='utf-8')
    board = KanbanBoard(path)
    board.content = 'updated board'
    def fail(*args):
        raise OSError('simulated filesystem failure')
    monkeypatch.setattr('planning_bot.services.kanban.os.replace', fail)
    with pytest.raises(OSError):
        board.save()
    assert path.read_text(encoding='utf-8') == 'original board'
    assert list(tmp_path.iterdir()) == [path]
