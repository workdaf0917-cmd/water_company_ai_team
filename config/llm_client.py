"""
自來水公司專業報告製作智能團隊 - LLM 統一客戶端
Water Company AI Team - Unified LLM Client

統一封裝五大 LLM 提供者的 API 呼叫：
- OpenAI:    使用 openai 套件，POST /v1/chat/completions
- Anthropic: 使用 anthropic 套件，POST /v1/messages
- Gemini:    使用 google-genai 套件，models.generate_content()
- Kimi:      使用 openai 套件（OpenAI 相容），base_url=https://api.moonshot.cn/v1
- MiniMax:   使用 openai 套件（OpenAI 相容），base_url=https://api.minimax.chat/v1
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional

from config.llm_config import LLMModelConfig, LLMProvider

logger = logging.getLogger(__name__)


class LLMClient:
    """統一 LLM 客戶端 — 所有 Agent 透過此類別與外部模型交互"""

    def __init__(self, model_config: LLMModelConfig):
        self.config = model_config
        self._client = None
        self._initialized = False

    # ═══════════════════════════════════════════════════════════════════
    # 公開方法
    # ═══════════════════════════════════════════════════════════════════

    def chat(
        self,
        system_prompt: str,
        user_message: str,
        context: str = "",
        knowledge: str = "",
        temperature: float = None,
        max_tokens: int = None,
    ) -> str:
        """
        向 LLM 發送請求，取得回覆文本。

        Args:
            system_prompt: 系統提示詞（Agent 角色定義）
            user_message:  使用者/任務訊息
            context:       上下文資訊（前置 Agent 結果等）
            knowledge:     知識庫內容（注入領域知識）
            temperature:   溫度覆寫
            max_tokens:    最大 token 覆寫

        Returns:
            LLM 回覆的純文字內容
        """
        if self.config.provider == LLMProvider.LOCAL:
            return self._local_fallback(system_prompt, user_message, context, knowledge)

        # 組合完整的系統提示
        full_system = self._build_system_message(system_prompt, knowledge)
        full_user = self._build_user_message(user_message, context)

        temp = temperature if temperature is not None else self.config.temperature
        tokens = max_tokens if max_tokens is not None else self.config.max_tokens

        try:
            if self.config.provider == LLMProvider.OPENAI:
                return self._call_openai(full_system, full_user, temp, tokens)
            elif self.config.provider == LLMProvider.ANTHROPIC:
                return self._call_anthropic(full_system, full_user, temp, tokens)
            elif self.config.provider == LLMProvider.GEMINI:
                return self._call_gemini(full_system, full_user, temp, tokens)
            elif self.config.provider == LLMProvider.KIMI:
                return self._call_openai_compatible(
                    full_system, full_user, temp, tokens,
                    base_url=self.config.base_url,
                    api_key_env=self.config.api_key_env,
                    model=self.config.model_name,
                )
            elif self.config.provider == LLMProvider.MINIMAX:
                return self._call_openai_compatible(
                    full_system, full_user, temp, tokens,
                    base_url=self.config.base_url,
                    api_key_env=self.config.api_key_env,
                    model=self.config.model_name,
                )
            else:
                logger.warning(f"不支援的 provider: {self.config.provider}")
                return self._local_fallback(system_prompt, user_message, context, knowledge)
        except Exception as e:
            logger.error(f"[LLMClient] 呼叫 {self.config.provider.value} 失敗: {e}")
            logger.info("[LLMClient] 回退至 local 模式")
            return self._local_fallback(system_prompt, user_message, context, knowledge)

    # ═══════════════════════════════════════════════════════════════════
    # OpenAI
    # ═══════════════════════════════════════════════════════════════════

    def _call_openai(self, system: str, user: str, temperature: float, max_tokens: int) -> str:
        """使用 openai 套件呼叫 OpenAI API"""
        from openai import OpenAI

        api_key = os.environ.get(self.config.api_key_env, "")
        client = OpenAI(
            api_key=api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout,
        )
        response = client.chat.completions.create(
            model=self.config.model_name,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content

    # ═══════════════════════════════════════════════════════════════════
    # Anthropic (Claude)
    # ═══════════════════════════════════════════════════════════════════

    def _call_anthropic(self, system: str, user: str, temperature: float, max_tokens: int) -> str:
        """使用 anthropic 套件呼叫 Claude API"""
        from anthropic import Anthropic

        api_key = os.environ.get(self.config.api_key_env, "")
        client = Anthropic(api_key=api_key)
        message = client.messages.create(
            model=self.config.model_name,
            max_tokens=max_tokens,
            system=system,
            messages=[
                {"role": "user", "content": user},
            ],
            temperature=temperature,
        )
        # Anthropic 回傳結構：message.content 是 list[ContentBlock]
        return message.content[0].text

    # ═══════════════════════════════════════════════════════════════════
    # Google Gemini
    # ═══════════════════════════════════════════════════════════════════

    def _call_gemini(self, system: str, user: str, temperature: float, max_tokens: int) -> str:
        """使用 google-genai 套件呼叫 Gemini API"""
        from google import genai
        from google.genai import types

        api_key = os.environ.get(self.config.api_key_env, "")
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model=self.config.model_name,
            contents=f"{system}\n\n{user}",
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
        )
        return response.text

    # ═══════════════════════════════════════════════════════════════════
    # OpenAI 相容 API（Kimi / MiniMax / 其他）
    # ═══════════════════════════════════════════════════════════════════

    def _call_openai_compatible(
        self,
        system: str,
        user: str,
        temperature: float,
        max_tokens: int,
        base_url: str,
        api_key_env: str,
        model: str,
    ) -> str:
        """通用 OpenAI 相容 API 呼叫（Kimi、MiniMax 等）"""
        from openai import OpenAI

        api_key = os.environ.get(api_key_env, "")
        client = OpenAI(
            api_key=api_key,
            base_url=base_url,
            timeout=self.config.timeout,
        )
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content

    # ═══════════════════════════════════════════════════════════════════
    # 本地回退模式（不呼叫外部 API）
    # ═══════════════════════════════════════════════════════════════════

    def _local_fallback(self, system: str, user: str, context: str, knowledge: str) -> str:
        """
        本地離線模式：不呼叫外部 API，回傳空字串。
        Agent 的 analyze() 方法會自行使用內建邏輯生成結果。
        """
        return ""

    # ═══════════════════════════════════════════════════════════════════
    # 內部輔助
    # ═══════════════════════════════════════════════════════════════════

    def _build_system_message(self, system_prompt: str, knowledge: str) -> str:
        """組合系統提示 + 知識庫"""
        parts = [system_prompt]
        if knowledge:
            parts.append(f"\n\n【領域知識庫】\n{knowledge}")
        return "\n".join(parts)

    def _build_user_message(self, user_message: str, context: str) -> str:
        """組合使用者訊息 + 上下文"""
        parts = []
        if context:
            parts.append(f"【前置分析結果】\n{context}\n")
        parts.append(user_message)
        return "\n".join(parts)

    @property
    def is_external(self) -> bool:
        """是否為外部 LLM 模式"""
        return self.config.provider != LLMProvider.LOCAL

    @property
    def provider_name(self) -> str:
        """提供者名稱"""
        return self.config.provider.value

    @property
    def model_name(self) -> str:
        """模型名稱"""
        return self.config.model_name

    def __repr__(self):
        return f"LLMClient(provider={self.provider_name}, model={self.model_name})"
