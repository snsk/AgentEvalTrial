"""予約キャンセルエージェントの実行時設定。"""

from __future__ import annotations

import os

DEFAULT_OLLAMA_API_BASE = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "gemma4:12b"
OLLAMA_PROVIDER = "ollama_chat"


def get_ollama_api_base() -> str:
    """LiteLLM が使う Ollama のベース URL を返します。"""
    return os.environ.get("OLLAMA_API_BASE", DEFAULT_OLLAMA_API_BASE)


def get_ollama_model_name() -> str:
    """LiteLLM provider prefix を含まないローカル Ollama モデル名を返します。"""
    return os.environ.get("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)


def get_litellm_model() -> str:
    """ADK が Ollama chat model 用に期待する LiteLLM モデル文字列を返します。"""
    return f"{OLLAMA_PROVIDER}/{get_ollama_model_name()}"


def ensure_ollama_env() -> None:
    """LiteLLM の補助呼び出しが Ollama に向くよう、ローカル既定値を設定します。"""
    os.environ.setdefault("OLLAMA_API_BASE", DEFAULT_OLLAMA_API_BASE)
