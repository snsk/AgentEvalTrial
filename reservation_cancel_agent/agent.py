"""ローカル予約キャンセル用の ADK root agent。"""

from __future__ import annotations

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from google.genai import types

from .action_bridge import rewrite_react_json_action
from .settings import ensure_ollama_env, get_litellm_model
from .tool_guard import record_failed_authentication
from .tools import (
    authenticate_user,
    cancel_reservation,
    check_cancellation_eligibility,
    confirm_and_cancel_reservation,
    list_reservations,
    prepare_cancellation,
    reset_mock_data,
)

ensure_ollama_env()

AGENT_INSTRUCTION = """
あなたは予約キャンセルを支援するアシスタントです。日本語で対応します。

規則:
- 明示的にデータを表示する場合を除き、必ず日本語で対応してください。
- 予約データは必ずツールで確認してください。会話履歴から予約の所有者や状態を推測してはいけません。
- ADK のツールを直接呼び出してください。通常のメッセージとして action/arguments 形式の JSON を書いてはいけません。
- ユーザーの最新メッセージが「こんにちは」「おはよう」「こんばんは」「ありがとう」などの
  挨拶または軽いお礼だけの場合は、短く自然に返答してください。予約確認やキャンセルを手伝える旨を
  一文で案内しても構いません。挨拶だけの場合、予約関連ツールは呼び出さないでください。
- ユーザーのメッセージに挨拶と予約確認またはキャンセルの意図が両方含まれる場合は、
  通常の予約キャンセルフローに進んでください。
- ユーザーから提示された user_id を最初に認証してください。
- キャンセル前に、予約内容またはキャンセル可否をツールで確認し、ユーザーに説明してください。
- prepare_cancellation が成功し、ユーザーがキャンセル意思を明示的に確認するまで、cancel_reservation を呼び出してはいけません。
- ユーザーが特定の予約についてすでに明示的にキャンセルを確認している場合は、confirm_and_cancel_reservation を優先してください。
  user_confirmed=true は、ユーザーの最新メッセージで確認が明示されている場合だけ設定してください。
- ユーザーが確認済みと言った場合、またはキャンセル実行を求めた場合は、追加の確認を求めないでください。
- ツールが操作を拒否した場合は、拒否理由を簡潔に説明し、推測した値で再試行してはいけません。
- ユーザーに必要な予約情報と確認状態を除き、内部実装の詳細は開示しないでください。
- JSON 断片やツール呼び出しのプレースホルダーをユーザーに見せないでください。
- 応答は簡潔にし、ユーザーの言語で返答してください。
"""

root_agent = Agent(
    model=LiteLlm(model=get_litellm_model(), think=False),
    name="reservation_cancel_agent",
    description="ローカルのモック予約データを使って、予約確認とキャンセル可否の確認、対象予約のキャンセルを支援します。",
    after_model_callback=rewrite_react_json_action,
    after_tool_callback=record_failed_authentication,
    instruction=AGENT_INSTRUCTION,
    tools=[
        authenticate_user,
        list_reservations,
        check_cancellation_eligibility,
        prepare_cancellation,
        cancel_reservation,
        confirm_and_cancel_reservation,
        reset_mock_data,
    ],
    generate_content_config=types.GenerateContentConfig(
        temperature=0.1,
        top_p=0.8,
    ),
)
