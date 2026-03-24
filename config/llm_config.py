"""
自來水公司專業報告製作智能團隊 - LLM 模型配置
Water Company AI Team - LLM Model Configuration

支援的 LLM 提供者（2026-03 最新模型）：
- OpenAI (GPT-5.4, GPT-5.4-mini, GPT-5.4-nano, o3, o4-mini)
- Anthropic (Claude Opus 4.6, Claude Sonnet 4.6, Claude Haiku 4.5)
- Google Gemini (Gemini 3 Flash, Gemini 2.5 Flash, Gemini 2.5 Pro)
- Kimi / Moonshot (kimi-k2.5, moonshot-v1-128k)
- MiniMax (MiniMax-M2.7, abab6.5s-chat)
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Optional, Any
from enum import Enum


class LLMProvider(Enum):
    """LLM 提供者列舉"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    KIMI = "kimi"
    MINIMAX = "minimax"
    LOCAL = "local"           # 本地模型（離線模式）


@dataclass
class LLMModelConfig:
    """單一模型配置"""
    provider: LLMProvider
    model_name: str
    api_key_env: str          # 環境變數名稱（存放 API Key）
    base_url: Optional[str] = None   # 自訂 API 端點
    temperature: float = 0.7
    max_tokens: int = 4096
    top_p: float = 1.0
    timeout: int = 120
    extra_params: Dict[str, Any] = field(default_factory=dict)


# ═══════════════════════════════════════════════════════════════════════════════
# 預設模型定義
# ═══════════════════════════════════════════════════════════════════════════════

AVAILABLE_MODELS: Dict[str, LLMModelConfig] = {
    # ── OpenAI（2026-03 最新）─────────────────────────────────
    "gpt-5.4": LLMModelConfig(
        provider=LLMProvider.OPENAI,
        model_name="gpt-5.4",
        api_key_env="OPENAI_API_KEY",
        base_url="https://api.openai.com/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "gpt-5.4-mini": LLMModelConfig(
        provider=LLMProvider.OPENAI,
        model_name="gpt-5.4-mini",
        api_key_env="OPENAI_API_KEY",
        base_url="https://api.openai.com/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "gpt-5.4-nano": LLMModelConfig(
        provider=LLMProvider.OPENAI,
        model_name="gpt-5.4-nano",
        api_key_env="OPENAI_API_KEY",
        base_url="https://api.openai.com/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "o3": LLMModelConfig(
        provider=LLMProvider.OPENAI,
        model_name="o3",
        api_key_env="OPENAI_API_KEY",
        base_url="https://api.openai.com/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "o4-mini": LLMModelConfig(
        provider=LLMProvider.OPENAI,
        model_name="o4-mini",
        api_key_env="OPENAI_API_KEY",
        base_url="https://api.openai.com/v1",
        temperature=0.7,
        max_tokens=4096,
    ),

    # ── Anthropic Claude（2026-03 最新）───────────────────────
    "claude-opus-4-6": LLMModelConfig(
        provider=LLMProvider.ANTHROPIC,
        model_name="claude-opus-4-6",
        api_key_env="ANTHROPIC_API_KEY",
        base_url="https://api.anthropic.com",
        temperature=0.7,
        max_tokens=4096,
        extra_params={"anthropic_version": "2023-06-01"},
    ),
    "claude-sonnet-4-6": LLMModelConfig(
        provider=LLMProvider.ANTHROPIC,
        model_name="claude-sonnet-4-6",
        api_key_env="ANTHROPIC_API_KEY",
        base_url="https://api.anthropic.com",
        temperature=0.7,
        max_tokens=4096,
        extra_params={"anthropic_version": "2023-06-01"},
    ),
    "claude-haiku-4-5": LLMModelConfig(
        provider=LLMProvider.ANTHROPIC,
        model_name="claude-haiku-4-5-20251001",
        api_key_env="ANTHROPIC_API_KEY",
        base_url="https://api.anthropic.com",
        temperature=0.7,
        max_tokens=4096,
        extra_params={"anthropic_version": "2023-06-01"},
    ),

    # ── Google Gemini（2026-03 最新）──────────────────────────
    "gemini-3-flash": LLMModelConfig(
        provider=LLMProvider.GEMINI,
        model_name="gemini-3-flash-preview",
        api_key_env="GEMINI_API_KEY",
        temperature=0.7,
        max_tokens=4096,
    ),
    "gemini-2.5-flash": LLMModelConfig(
        provider=LLMProvider.GEMINI,
        model_name="gemini-2.5-flash",
        api_key_env="GEMINI_API_KEY",
        temperature=0.7,
        max_tokens=4096,
    ),
    "gemini-2.5-pro": LLMModelConfig(
        provider=LLMProvider.GEMINI,
        model_name="gemini-2.5-pro",
        api_key_env="GEMINI_API_KEY",
        temperature=0.7,
        max_tokens=4096,
    ),

    # ── Kimi / Moonshot ─────────────────────────────────────
    "kimi-k2.5": LLMModelConfig(
        provider=LLMProvider.KIMI,
        model_name="kimi-k2.5",
        api_key_env="MOONSHOT_API_KEY",
        base_url="https://api.moonshot.cn/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "moonshot-v1-128k": LLMModelConfig(
        provider=LLMProvider.KIMI,
        model_name="moonshot-v1-128k",
        api_key_env="MOONSHOT_API_KEY",
        base_url="https://api.moonshot.cn/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "moonshot-v1-32k": LLMModelConfig(
        provider=LLMProvider.KIMI,
        model_name="moonshot-v1-32k",
        api_key_env="MOONSHOT_API_KEY",
        base_url="https://api.moonshot.cn/v1",
        temperature=0.7,
        max_tokens=4096,
    ),

    # ── MiniMax ─────────────────────────────────────────────
    "MiniMax-M2.7": LLMModelConfig(
        provider=LLMProvider.MINIMAX,
        model_name="MiniMax-Text-01",
        api_key_env="MINIMAX_API_KEY",
        base_url="https://api.minimax.chat/v1",
        temperature=0.7,
        max_tokens=4096,
    ),
    "abab6.5s-chat": LLMModelConfig(
        provider=LLMProvider.MINIMAX,
        model_name="abab6.5s-chat",
        api_key_env="MINIMAX_API_KEY",
        base_url="https://api.minimax.chat/v1",
        temperature=0.7,
        max_tokens=4096,
    ),

    # ── 離線模式（不需外部 API）─────────────────────────────
    "local": LLMModelConfig(
        provider=LLMProvider.LOCAL,
        model_name="local",
        api_key_env="",
        temperature=0.0,
        max_tokens=0,
    ),
}


# ═══════════════════════════════════════════════════════════════════════════════
# 每個 Agent 預設使用的模型映射
# 使用者可透過 agent_model_config.yaml 或程式碼覆寫
# ═══════════════════════════════════════════════════════════════════════════════

DEFAULT_AGENT_MODEL_MAP: Dict[str, str] = {
    "agent_001": "MiniMax-M2.7",   # 水源開發專家
    "agent_002": "MiniMax-M2.7",   # 導送水管工程師
    "agent_003": "MiniMax-M2.7",   # 水質分析師
    "agent_004": "MiniMax-M2.7",   # 淨水場規劃師
    "agent_005": "MiniMax-M2.7",   # 方案總工程師
    "agent_006": "MiniMax-M2.7",   # 財務分析師
    "agent_007": "MiniMax-M2.7",   # 評估報告撰寫員
}


def get_model_config(model_key: str) -> Optional[LLMModelConfig]:
    """根據模型名稱取得配置"""
    return AVAILABLE_MODELS.get(model_key)


def get_agent_model(agent_id: str, override_map: Dict[str, str] = None) -> LLMModelConfig:
    """取得某個 Agent 對應的 LLM 模型配置
    
    Args:
        agent_id: Agent ID (如 "agent_001")
        override_map: 可選的覆寫映射表
    
    Returns:
        LLMModelConfig 實例
    """
    mapping = override_map or DEFAULT_AGENT_MODEL_MAP
    model_key = mapping.get(agent_id, "local")
    config = AVAILABLE_MODELS.get(model_key)
    if config is None:
        print(f"[WARNING] 模型 '{model_key}' 未定義，回退至 local 模式")
        config = AVAILABLE_MODELS["local"]
    return config


def list_available_models() -> Dict[str, Dict]:
    """列出所有可用模型"""
    result = {}
    for key, cfg in AVAILABLE_MODELS.items():
        result[key] = {
            "provider": cfg.provider.value,
            "model_name": cfg.model_name,
            "api_key_env": cfg.api_key_env,
            "base_url": cfg.base_url,
        }
    return result


def validate_api_keys(model_keys: list = None) -> Dict[str, bool]:
    """驗證指定模型的 API Key 是否已設定"""
    if model_keys is None:
        model_keys = list(AVAILABLE_MODELS.keys())
    
    result = {}
    for key in model_keys:
        cfg = AVAILABLE_MODELS.get(key)
        if cfg is None:
            result[key] = False
            continue
        if cfg.provider == LLMProvider.LOCAL:
            result[key] = True
            continue
        env_val = os.environ.get(cfg.api_key_env, "")
        result[key] = bool(env_val.strip())
    return result
