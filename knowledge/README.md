# 知識庫使用指南

## 添加知識的三種方式

### 方法一：外部文件（推薦）
在 `knowledge/` 目錄下放置 `.txt` 或 `.md` 檔案，系統會自動載入。

**命名規則：** 檔名以 Agent ID 開頭，系統自動對應。

| 檔名範例 | 對應 Agent |
|---|---|
| `agent_001_水源開發補充.txt` | 水源開發專家 |
| `agent_002_管線設計規範.md` | 導送水管工程師 |
| `agent_003_水質標準.txt` | 水質分析師 |
| `agent_004_淨水場設計.md` | 淨水場規劃師 |
| `agent_005_工程整合.txt` | 方案總工程師 |
| `agent_006_財務分析.md` | 財務分析師 |
| `agent_007_報告撰寫.txt` | 評估報告撰寫員 |

每個 Agent 可有多個檔案，內容會自動合併。

### 方法二：程式碼動態添加
在 Python 中透過 `KnowledgeBase` API 動態添加：

```python
from config.knowledge_base import KnowledgeBase

kb = KnowledgeBase()

# 為特定 Agent 添加知識
kb.add_knowledge("agent_001", """
【新增知識】
台灣 2024 年水資源白皮書重點：
- 年降雨量呈兩極化趨勢
- 南部水庫淤積率達 30%
- 建議發展再生水利用
""")

# 查看知識庫摘要
print(kb.get_summary())
```

### 方法三：修改內建知識
編輯 `config/knowledge_base.py` 中的 `AGENT_KNOWLEDGE_MAP` 字典，
直接修改每個 Agent 的預設知識文字。

## 知識庫架構

```
知識來源優先順序（由高到低）：
1. 外部文件 (knowledge/agent_XXX_*.txt)
2. 程式碼動態添加 (kb.add_knowledge())
3. 內建知識 (AGENT_KNOWLEDGE_MAP)
```

所有知識來源會合併後注入到 LLM 的 system prompt 中，
作為 Agent 分析時的專業背景。

## 自訂知識庫目錄

在 `config/agent_model_config.yaml` 中可修改知識庫目錄：

```yaml
knowledge_base:
  enabled: true
  custom_kb_dir: "knowledge"  # 改為你的目錄路徑
```
