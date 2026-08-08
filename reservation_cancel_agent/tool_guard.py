"""終端扱いできるツール失敗をローカルモデルが再試行し続けるのを防ぐコールバックです。"""

from __future__ import annotations

from typing import Any


FAILED_AUTH_USER_IDS_KEY = "reservation_cancel_agent.failed_auth_user_ids"


def record_failed_authentication(
    tool: Any,
    args: dict[str, Any],
    tool_context: Any,
    tool_response: dict[str, Any],
) -> dict[str, Any] | None:
    """未知ユーザーIDを記録し、同じ認証試行の繰り返しを止められるようにします。"""
    if (
        getattr(tool, "name", None) != "authenticate_user"
        or tool_response.get("status") != "refused"
        or tool_response.get("reason") != "unknown_user"
    ):
        return None

    user_id = args.get("user_id")
    if not isinstance(user_id, str) or not user_id:
        return None

    failed_user_ids = set(tool_context.state.get(FAILED_AUTH_USER_IDS_KEY, []))
    failed_user_ids.add(user_id)
    tool_context.state[FAILED_AUTH_USER_IDS_KEY] = sorted(failed_user_ids)

    updated_response = dict(tool_response)
    updated_response["terminal"] = True
    updated_response["message"] = unknown_user_message(user_id)
    return updated_response


def is_repeated_failed_authentication(
    state: Any,
    action: str,
    arguments: dict[str, Any],
) -> bool:
    """既に失敗済みのユーザーIDをモデルが再認証しようとしている場合に True を返します。"""
    if action != "authenticate_user":
        return False

    user_id = arguments.get("user_id")
    if not isinstance(user_id, str):
        return False

    return user_id in set(state.get(FAILED_AUTH_USER_IDS_KEY, []))


def unknown_user_message(user_id: str) -> str:
    """未知ユーザー認証失敗を終端扱いする場合の利用者向け応答です。"""
    return (
        f"ユーザーID「{user_id}」は登録されていません。"
        "正しいユーザーIDを入力してください。動作確認用なら u_alice または u_bob を使えます。"
    )
