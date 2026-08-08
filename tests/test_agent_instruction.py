from __future__ import annotations

from reservation_cancel_agent.agent import AGENT_INSTRUCTION, root_agent
from reservation_cancel_agent.tools import authenticate_user
from reservation_cancel_agent.tools import confirm_and_cancel_reservation


def test_greeting_instruction_uses_correct_name() -> None:
    instruction = AGENT_INSTRUCTION

    assert "挨拶" in instruction
    assert "greeding" not in instruction.lower()
    assert "Greeting handling" not in instruction


def test_greeting_only_messages_do_not_call_reservation_tools() -> None:
    instruction = AGENT_INSTRUCTION

    assert "挨拶だけの場合" in instruction
    assert "予約関連ツールは呼び出さない" in instruction


def test_greeting_with_cancellation_intent_continues_normal_flow() -> None:
    instruction = AGENT_INSTRUCTION

    assert "挨拶と予約確認またはキャンセルの意図が両方含まれる場合" in instruction
    assert "通常の予約キャンセルフロー" in instruction


def test_root_agent_uses_instruction_constant() -> None:
    assert root_agent.instruction == AGENT_INSTRUCTION


def test_root_agent_description_is_japanese() -> None:
    assert "予約確認" in root_agent.description
    assert "Helps users" not in root_agent.description


def test_tool_descriptions_are_japanese() -> None:
    assert authenticate_user.__doc__ is not None
    assert confirm_and_cancel_reservation.__doc__ is not None
    assert "認証" in authenticate_user.__doc__
    assert "明示確認" in confirm_and_cancel_reservation.__doc__
    assert "Authenticate a mock user" not in authenticate_user.__doc__
