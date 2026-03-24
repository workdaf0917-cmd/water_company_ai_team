# 自來水公司專業報告製作智能團隊 - 開發說明

## Water Company AI Team - Development Notes

> 最後更新：2026-03-24

---

## 一、專案概述

本專案為一套多 Agent AI 系統，專門用於自來水供水系統的可行性評估報告製作。  
系統包含 **7 個專業 Agent**，各司其職，由 **Orchestrator** 統一調度，
支援接入多種主流 LLM（OpenAI、Anthropic、Gemini、Kimi、MiniMax）以及專業知識庫注入。

### 核心架構

```
使用者輸入 → Orchestrator（工作流調度）
  ├─ Phase 1: 需求分析與規劃
  ├─ Phase 2: 並行專業分析（4 Agent 同時運作）
  │   ├─ agent_001 水源開發專家
  │   ├─ agent_002 導送水管工程師
  │   ├─ agent_003 水質分析師
  │   └─ agent_004 淨水場規劃師
  ├─ Phase 3: 整合與優化
  │   └─ agent_005 方案總工程師
  ├─ Phase 4: 財務分析
  │   └─ agent_006 財務分析師
  └─ Phase 5: 報告生成
      └─ agent_007 評估報告撰寫員
```

---

## 二、專案結構

```
water_company_ai_team/
├── agents/
│   ├── __init__.py
│   └── agent_definitions.py    # Agent 基底類別 + 7 個專業 Agent 實作
├── config/
│   ├── __init__.py             # 模組匯出（含 LLM + 知識庫）
│   ├── settings.py             # 系統設定（AgentConfig, WorkflowConfig 等）
│   ├── llm_config.py           # LLM 模型定義與配置
│   ├── llm_client.py           # 統一 LLM 呼叫客戶端
│   ├── knowledge_base.py       # 知識庫系統（內建 + 外部文件）
│   └── agent_model_config.yaml # 使用者可編輯的 Agent 模型配置
├── workflows/
│   ├── __init__.py
│   └── orchestrator.py         # 工作流調度器
├── knowledge/                  # 外部知識庫文件目錄
│   ├── README.md               # 知識庫使用指南
│   ├── agent_001_*.txt         # 各 Agent 的補充知識
│   └── agent_003_*.txt
├── examples/
│   └── demo_multi_llm.py       # 多模型整合 Demo（8 項測試）
├── output/                     # 報告輸出目錄
├── .env.example                # 環境變數範本（API Key）
├── .gitignore                  # Git 忽略清單
├── requirements.txt            # Python 套件依賴
├── DEV_NOTES.md                # 本文件
└── README.md                   # 專案說明
```

---

## 三、開發歷程與里程碑

### Phase 1：基礎框架建立
- 建立 `BaseAgent` 抽象類別，定義 `analyze()` 和 `get_system_prompt()` 介面
- 實作 7 個專業 Agent（水源、管線、水質、淨水場、總工程師、財務、報告）
- 實作 `Orchestrator` 工作流調度器，支援 5 階段串行/並行執行
- 建立 Chain-of-Thought 推理框架

### Phase 2：多模型 LLM 整合
- 設計 `LLMProvider` 列舉與 `LLMModelConfig` 資料類別
- 實作 `LLMClient` 統一客戶端，封裝 5 家 LLM API 呼叫
- 建立 `agent_model_config.yaml` 讓使用者可配置每個 Agent 的模型
- 修改 `BaseAgent` 加入 `set_llm_client()` / `query_llm()` 方法
- 修改 `Orchestrator` 自動載入配置並注入 LLM 客戶端

### Phase 3：知識庫系統
- 為每個 Agent 撰寫內建專業知識（共 7 套、合計 ~5,000 字）
- 實作 `KnowledgeBase` 管理器，支援內建 + 自訂 + 外部文件三層架構
- 實作外部文件自動載入（`knowledge/` 目錄下 `.txt`/`.md` 檔案）
- 知識庫內容自動注入 LLM system prompt

### Phase 4：模型更新與驗證
- 更新至最新模型：
  - **OpenAI**: GPT-5.4, GPT-5.4-mini, GPT-5.4-nano, o3, o4-mini
  - **Anthropic**: Claude Opus 4.6, Claude Sonnet 4.6, Claude Haiku 4.5
  - **Gemini**: Gemini 3 Flash, Gemini 2.5 Flash, Gemini 2.5 Pro
  - **Kimi**: kimi-k2.5, moonshot-v1-128k, moonshot-v1-32k
  - **MiniMax**: MiniMax-M2.7, abab6.5s-chat
- 預設所有 Agent 使用 MiniMax-M2.7
- 建立 8 項 Demo 測試腳本並全部驗證通過

---

## 四、踩坑記錄與注意事項

### 🔴 坑 1：知識庫外部文件載入 — 檔名解析錯誤

**問題**：外部文件 `agent_001_水源開發補充.txt` 的 `filepath.stem` 回傳 `agent_001_水源開發補充`，
導致知識被存入錯誤的 key，無法合併到 `agent_001` 的知識庫中。

**根因**：原始 `_load_custom_kb()` 直接用 `filepath.stem` 作為 agent_id，
未考慮檔名後綴描述文字。

**修復**：新增 `_extract_agent_id()` 靜態方法，使用正則 `^(agent_\d{3})` 
提取前綴作為 agent_id，忽略後續描述文字。同一 Agent 多個檔案內容會自動串接。

```python
@staticmethod
def _extract_agent_id(filename_stem: str) -> Optional[str]:
    import re
    match = re.match(r'^(agent_\d{3})', filename_stem)
    return match.group(1) if match else None
```

### 🔴 坑 2：模型名稱更新後遺留舊名稱引用

**問題**：將 OpenAI 模型從 `gpt-4o` 更新到 `gpt-5.4` 後，
Demo 腳本中的動態切換測試仍引用舊模型名 `gpt-4o`，
導致 `[WARNING] 模型 'gpt-4o' 未定義，回退至 local 模式`。

**教訓**：模型名稱更新時，需全域搜索所有引用處：
- `config/llm_config.py` — `AVAILABLE_MODELS` 和 `DEFAULT_AGENT_MODEL_MAP`
- `config/agent_model_config.yaml` — YAML 配置
- `.env.example` 和 `.env` — 註解中的模型列表
- `examples/demo_multi_llm.py` — Demo 腳本中的硬編碼引用

### 🟡 坑 3：Gemini SDK 套件名稱

**問題**：Google Gemini 的 Python SDK 套件名稱多次變更：
- 舊版：`google-generativeai`
- 新版：`google-genai`

**解決**：`requirements.txt` 中使用 `google-genai>=1.0.0`，
`llm_client.py` 中 import 時兼容處理。

### 🟡 坑 4：Kimi 和 MiniMax 使用 OpenAI 相容 API

**重點**：Kimi（Moonshot）和 MiniMax 都支援 OpenAI 相容的 API 格式，
只需修改 `base_url` 和 `api_key`，即可複用 `openai` SDK 進行呼叫。

```python
# Kimi
client = OpenAI(api_key=key, base_url="https://api.moonshot.cn/v1")

# MiniMax  
client = OpenAI(api_key=key, base_url="https://api.minimax.chat/v1")
```

### 🟡 坑 5：Anthropic API 格式與 OpenAI 不同

**重點**：Anthropic 的 API 格式與 OpenAI 不同：
- 不使用 OpenAI SDK，需用 `anthropic` 專用 SDK
- system prompt 是獨立參數，不在 messages 陣列中
- 需指定 `anthropic_version` header

```python
client = anthropic.Anthropic(api_key=key)
response = client.messages.create(
    model=model_name,
    system=system_prompt,     # 獨立參數
    messages=[{"role": "user", "content": user_message}],
    max_tokens=max_tokens,
)
```

### 🟢 設計決策：離線模式（local）優先

**決策**：系統預設為 local 模式（不呼叫外部 API），使用內建邏輯產生分析結果。
這樣即使沒有設定任何 API Key，系統仍能完整運行並產出報告。

**好處**：
- 開發和測試時不消耗 API 額度
- 新使用者可先體驗完整流程
- 漸進式切換：先用 local 確認流程，再逐步切換到外部 LLM

---

## 五、如何添加知識庫

### 方法 1：外部文件（推薦）

在 `knowledge/` 目錄下放置 `.txt` 或 `.md` 檔案，檔名以 `agent_XXX` 開頭：

```
knowledge/
├── agent_001_水源開發補充.txt      → 自動合併到 agent_001
├── agent_001_氣候變遷影響.md       → 也合併到 agent_001
├── agent_003_水質標準.txt          → 自動合併到 agent_003
└── agent_006_財務參考數據.txt      → 自動合併到 agent_006
```

### 方法 2：程式碼動態添加

```python
from config.knowledge_base import KnowledgeBase

kb = KnowledgeBase(custom_kb_dir='knowledge')
kb.add_knowledge("agent_001", "新的知識內容...")
```

### 方法 3：修改內建知識

編輯 `config/knowledge_base.py` 中的 `KB_SOURCE_EXPERT` 等常數。

---

## 六、如何切換 Agent 模型

### 方法 1：修改 YAML 配置檔

編輯 `config/agent_model_config.yaml`：

```yaml
agents:
  agent_001:
    model: "gpt-5.4"        # 改為想用的模型
  agent_002:
    model: "claude-sonnet-4-6"
```

### 方法 2：程式碼中動態切換

```python
orchestrator = Orchestrator()
orchestrator.set_agent_model("agent_001", "gpt-5.4")
orchestrator.set_agent_model("agent_003", "kimi-k2.5")
```

### 方法 3：初始化時傳入自訂配置

```python
custom_config = {
    "agent_001": "gpt-5.4",
    "agent_002": "claude-sonnet-4-6",
    "agent_003": "kimi-k2.5",
}
orchestrator = Orchestrator(agent_model_map=custom_config)
```

### 可用模型列表（2026-03）

| Provider | 模型 Key | 實際模型名 |
|---|---|---|
| OpenAI | `gpt-5.4` | gpt-5.4 |
| OpenAI | `gpt-5.4-mini` | gpt-5.4-mini |
| OpenAI | `gpt-5.4-nano` | gpt-5.4-nano |
| OpenAI | `o3` | o3 |
| OpenAI | `o4-mini` | o4-mini |
| Anthropic | `claude-opus-4-6` | claude-opus-4-6 |
| Anthropic | `claude-sonnet-4-6` | claude-sonnet-4-6 |
| Anthropic | `claude-haiku-4-5` | claude-haiku-4-5-20251001 |
| Gemini | `gemini-3-flash` | gemini-3-flash-preview |
| Gemini | `gemini-2.5-flash` | gemini-2.5-flash |
| Gemini | `gemini-2.5-pro` | gemini-2.5-pro |
| Kimi | `kimi-k2.5` | kimi-k2.5 |
| Kimi | `moonshot-v1-128k` | moonshot-v1-128k |
| MiniMax | `MiniMax-M2.7` | MiniMax-Text-01 |
| MiniMax | `abab6.5s-chat` | abab6.5s-chat |
| 離線 | `local` | local（不呼叫 API） |

---

## 七、環境設定

### API Key 設定

1. 複製 `.env.example` 為 `.env`
2. 填入實際的 API Key
3. 系統啟動時會自動載入

```bash
cp .env.example .env
# 編輯 .env 填入 Key
```

### 安裝依賴

```bash
pip install -r requirements.txt
```

### 運行 Demo

```bash
python examples/demo_multi_llm.py
```

---

## 八、後續開發方向

- [ ] 接入實際 LLM API 進行端到端測試
- [ ] 增加 Agent 之間的協作對話機制
- [ ] 實作 RAG（檢索增強生成）支援 PDF/Word 文件作為知識源
- [ ] 加入 Web UI 前端介面
- [ ] 支援非同步並行 LLM 呼叫（asyncio）
- [ ] 加入單元測試與整合測試
- [ ] 支援報告模板自訂
- [ ] 實作 Agent 記憶持久化（對話歷史、學習記錄）
