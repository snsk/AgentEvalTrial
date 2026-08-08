"""seed JSON で初期化されるモック予約の実行時ストア。"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
from secrets import token_urlsafe
from threading import RLock
from typing import Any


SEED_PATH = Path(__file__).parent / "data" / "reservations.seed.json"


@dataclass(frozen=True)
class ReservationRef:
    user_id: str
    reservation_id: str


class ReservationStore:
    """seed JSON から初期化されるインメモリの実行時ストア。"""

    def __init__(self, seed_path: Path = SEED_PATH) -> None:
        self._seed_path = seed_path
        self._lock = RLock()
        self._users: dict[str, dict[str, Any]] = {}
        self._pending_tokens: dict[str, ReservationRef] = {}
        self.reset()

    def reset(self) -> dict[str, Any]:
        with self._lock:
            with self._seed_path.open(encoding="utf-8") as seed_file:
                seed_data = json.load(seed_file)
            self._users = deepcopy(seed_data["users"])
            self._pending_tokens = {}
            return self._ok("モック予約データを初期状態に戻しました。")

    def authenticate_user(self, user_id: str) -> dict[str, Any]:
        with self._lock:
            user = self._users.get(user_id)
            if user is None:
                return self._refused("unknown_user", f"ユーザーID「{user_id}」は登録されていません。")
            return self._ok(
                f"ユーザーID「{user_id}」を認証しました。",
                user_id=user_id,
                display_name=user["display_name"],
            )

    def list_reservations(self, user_id: str) -> dict[str, Any]:
        with self._lock:
            user = self._users.get(user_id)
            if user is None:
                return self._refused("unknown_user", f"ユーザーID「{user_id}」は登録されていません。")
            return self._ok(
                f"ユーザーID「{user_id}」の予約が {len(user['reservations'])} 件見つかりました。",
                user_id=user_id,
                reservations=deepcopy(user["reservations"]),
            )

    def check_cancellation_eligibility(
        self,
        user_id: str,
        reservation_id: str,
    ) -> dict[str, Any]:
        with self._lock:
            validation = self._validate_reservation_for_cancellation(
                user_id,
                reservation_id,
                require_cancellable=True,
            )
            if validation["status"] != "success":
                return validation
            return self._ok(
                f"予約「{reservation_id}」はキャンセル可能です。",
                user_id=user_id,
                reservation=deepcopy(validation["reservation"]),
                eligible=True,
            )

    def prepare_cancellation(self, user_id: str, reservation_id: str) -> dict[str, Any]:
        with self._lock:
            validation = self._validate_reservation_for_cancellation(
                user_id,
                reservation_id,
                require_cancellable=True,
            )
            if validation["status"] != "success":
                return validation

            confirmation_token = token_urlsafe(18)
            self._pending_tokens[confirmation_token] = ReservationRef(
                user_id=user_id,
                reservation_id=reservation_id,
            )
            return self._ok(
                (
                    f"予約「{reservation_id}」のキャンセル準備が完了しました。"
                    "キャンセル実行前に、ユーザーへ明示的な確認を求めてください。"
                ),
                user_id=user_id,
                reservation=deepcopy(validation["reservation"]),
                confirmation_token=confirmation_token,
                prepared_at=datetime.now(timezone.utc).isoformat(),
            )

    def cancel_reservation(
        self,
        user_id: str,
        reservation_id: str,
        confirmation_token: str,
    ) -> dict[str, Any]:
        with self._lock:
            validation = self._validate_reservation_for_cancellation(
                user_id,
                reservation_id,
                require_cancellable=True,
            )
            if validation["status"] != "success":
                return validation

            token_ref = self._pending_tokens.get(confirmation_token)
            if token_ref is None:
                return self._refused(
                    "invalid_confirmation_token",
                    "キャンセルは拒否されました。先に prepare_cancellation を呼び出す必要があります。",
                )
            if token_ref != ReservationRef(user_id=user_id, reservation_id=reservation_id):
                return self._refused(
                    "confirmation_token_mismatch",
                    "キャンセルは拒否されました。確認トークンがこのユーザーと予約に一致しません。",
                )

            reservation = validation["reservation"]
            reservation["status"] = "cancelled"
            del self._pending_tokens[confirmation_token]

            return self._ok(
                f"予約「{reservation_id}」をキャンセルしました。",
                user_id=user_id,
                reservation=deepcopy(reservation),
            )

    def _validate_reservation_for_cancellation(
        self,
        user_id: str,
        reservation_id: str,
        *,
        require_cancellable: bool,
    ) -> dict[str, Any]:
        user = self._users.get(user_id)
        if user is None:
            return self._refused("unknown_user", f"ユーザーID「{user_id}」は登録されていません。")

        reservation = self._find_reservation(user, reservation_id)
        if reservation is None:
            return self._refused(
                "reservation_not_owned",
                (
                    f"予約「{reservation_id}」はユーザーID「{user_id}」の所有物ではないか、"
                    "存在しません。"
                ),
            )

        if reservation["status"] != "active":
            return self._refused(
                "reservation_not_active",
                f"予約「{reservation_id}」は active ではありません。",
                reservation=deepcopy(reservation),
            )

        if require_cancellable and not reservation["cancellable"]:
            return self._refused(
                "reservation_not_cancellable",
                f"予約「{reservation_id}」はキャンセル不可です。",
                reservation=deepcopy(reservation),
            )

        return self._ok(
            f"予約「{reservation_id}」はキャンセル検証を通過しました。",
            reservation=reservation,
        )

    @staticmethod
    def _find_reservation(
        user: dict[str, Any],
        reservation_id: str,
    ) -> dict[str, Any] | None:
        for reservation in user["reservations"]:
            if reservation["reservation_id"] == reservation_id:
                return reservation
        return None

    @staticmethod
    def _ok(message: str, **payload: Any) -> dict[str, Any]:
        return {"status": "success", "message": message, **payload}

    @staticmethod
    def _refused(reason: str, message: str, **payload: Any) -> dict[str, Any]:
        return {
            "status": "refused",
            "reason": reason,
            "message": message,
            **payload,
        }


STORE = ReservationStore()
