"""予約キャンセル用の ADK function tools。"""

from __future__ import annotations

from .store import STORE


def authenticate_user(user_id: str) -> dict:
    """予約操作の前に、指定された user_id がモックユーザーとして存在するか認証します。"""
    return STORE.authenticate_user(user_id)


def list_reservations(user_id: str) -> dict:
    """認証済みモックユーザーが所有する予約一覧を取得します。"""
    return STORE.list_reservations(user_id)


def check_cancellation_eligibility(user_id: str, reservation_id: str) -> dict:
    """予約が対象ユーザーの所有物で、active かつキャンセル可能か確認します。"""
    return STORE.check_cancellation_eligibility(user_id, reservation_id)


def prepare_cancellation(user_id: str, reservation_id: str) -> dict:
    """キャンセル準備を行い、明示確認後の実行に必要な確認トークンを返します。"""
    return STORE.prepare_cancellation(user_id, reservation_id)


def cancel_reservation(
    user_id: str,
    reservation_id: str,
    confirmation_token: str,
) -> dict:
    """有効な確認トークンが渡された場合だけ予約をキャンセルします。"""
    return STORE.cancel_reservation(user_id, reservation_id, confirmation_token)


def confirm_and_cancel_reservation(
    user_id: str,
    reservation_id: str,
    user_confirmed: bool,
) -> dict:
    """ユーザーの明示確認後に、キャンセル準備とキャンセル実行を続けて行います。"""
    if not user_confirmed:
        return {
            "status": "refused",
            "reason": "confirmation_required",
            "message": "キャンセルは拒否されました。ユーザーの明示的な確認が必要です。",
        }

    prepared = STORE.prepare_cancellation(user_id, reservation_id)
    if prepared["status"] != "success":
        return prepared

    return STORE.cancel_reservation(
        user_id,
        reservation_id,
        prepared["confirmation_token"],
    )


def reset_mock_data() -> dict:
    """実行中のモックデータを seed JSON の初期状態に戻します。"""
    return STORE.reset()
