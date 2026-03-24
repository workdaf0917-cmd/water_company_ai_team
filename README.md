# 自來水公司專業報告製作智能團隊

Water Company Professional Report Generation AI Team

---

## 系統概述

本系統是一個基於多Agent協作架構的專業報告生成智能體，專為自來水公司設計。系統透過7個專業領域Agent的思維鏈協作，根據用戶需求自動生成完整、專業的評估報告。

### 核心特性

- **專業分工**：7個專業Agent各自負責特定領域
- **思維鏈協作**：Sequential + Parallel 混合工作流
- **智能路由**：根據需求自動選擇參與Agent
- **質量保證**：多輪審查與驗證機制
- **可追溯性**：完整的思考過程記錄

---

## 系統架構

```
┌─────────────────────────────────────────────────────────────────┐
│                         用戶交互層                               │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         協調控制層                               │
│  ┌─────────────────────┐  ┌─────────────────────┐              │
│  │   智能任務分配器     │  │     共享記憶體       │              │
│  └─────────────────────┘  └─────────────────────┘              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         專業Agent層                              │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐               │
│  │Agent 1  │ │Agent 2  │ │Agent 3  │ │Agent 4  │               │
│  │水源開發 │ │導送水管 │ │水質分析 │ │淨水場規 │               │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘               │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐                           │
│  │Agent 5  │ │Agent 6  │ │Agent 7  │                           │
│  │方案總工 │ │財務分析 │ │報告撰寫 │                           │
│  └─────────┘ └─────────┘ └─────────┘                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Agent 角色說明

| Agent | 名稱 | 職責 |
|-------|------|------|
| Agent 1 | 水源開發專家 | 水源調查、水量評估、水源方案 |
| Agent 2 | 導送水管工程師 | 管線規劃、水力計算、管材選型 |
| Agent 3 | 水質分析師 | 水質檢測、標準符合性、淨化需求 |
| Agent 4 | 淨水場規劃師 | 淨水場規劃、處理流程、設備選型 |
| Agent 5 | 方案總工程師 | 方案整合、技術協調、風險管理 |
| Agent 6 | 財務分析師 | 成本估算、財務分析、水價評估 |
| Agent 7 | 評估報告撰寫員 | 報告撰寫、內容編輯、品質檢查 |

---

## 工作流程

```
Phase 1: 需求分析與規劃
    │
    ▼
Phase 2: 並行專業分析 (Agent 1-4 同時執行)
    │
    ▼
Phase 3: 整合與優化 (Agent 5)
    │
    ▼
Phase 4: 財務分析 (Agent 6)
    │
    ▼
Phase 5: 報告生成 (Agent 7)
```

---

## 安裝與設定

### 環境需求

- Python 3.8+
- 相依套件（待補充）

### 安裝步驟

```bash
# 複製專案
git clone [repository-url]
cd water_company_ai_team

# 安裝相依套件
pip install -r requirements.txt
```

### 目錄結構

```
water_company_ai_team/
├── README.md
├── SYSTEM_ARCHITECTURE.md      # 系統架構文件
├── agents/
│   ├── __init__.py
│   └── agent_definitions.py    # Agent定義
├── workflows/
│   ├── __init__.py
│   └── orchestrator.py         # 協調器實現
├── examples/
│   └── example_usage.py        # 使用範例
├── tests/
│   └── test_agents.py          # 測試檔案
└── output/                     # 輸出目錄
```

---

## 使用方式

### 基本使用

```python
from workflows.orchestrator import Orchestrator

# 創建協調器
orchestrator = Orchestrator()

# 定義專案需求
user_input = {
    'project_name': '北區新市鎮供水系統評估',
    'population': 50000,
    'water_demand_per_capita': 300,
    'source_type': 'river',
    'budget': 1000000000,
    'timeline': '3年'
}

# 執行工作流程
result = orchestrator.execute_workflow(user_input)

# 匯出結果
orchestrator.export_results('output/report.json')
```

### 進階設定

```python
# 自訂Agent參數
custom_config = {
    'expansion_factor': 2.0,      # 擴充倍數
    'site_area': 20000,           # 淨水場面積 (m²)
    'distance': 5,                # 輸水距離 (km)
    'elevation_diff': 15,         # 高程差 (m)
    'special_requirements': [     # 特殊需求
        '需考慮氣候變遷影響',
        '需建立智慧水務系統'
    ]
}

user_input.update(custom_config)
result = orchestrator.execute_workflow(user_input)
```

---

## 使用範例

### 範例1: 完整供水系統評估

```python
# 新開發區全面評估
user_input = {
    'project_name': '北區新市鎮供水系統評估',
    'project_description': '為北區新市鎮開發提供完整供水系統評估',
    'population': 50000,
    'water_demand_per_capita': 300,
    'source_type': 'river',
    'location': {'city': '台北市', 'district': '北投區'},
    'distance': 5,
    'elevation_diff': 15,
    'site_area': 20000,
    'expansion_factor': 2.0,
    'budget': 1000000000,
    'timeline': '3年',
    'project_type': 'full'
}
```

### 範例2: 僅水源開發評估

```python
# 地下水資源評估
user_input = {
    'project_name': '東區地下水資源開發評估',
    'population': 20000,
    'source_type': 'groundwater',
    'budget': 200000000,
    'project_type': 'source_only'
}
```

### 範例3: 管線更新評估

```python
# 老舊管線更新
user_input = {
    'project_name': '南區老舊管線更新評估',
    'population': 30000,
    'distance': 8,
    'elevation_diff': 25,
    'budget': 500000000,
    'project_type': 'pipeline_only'
}
```

### 範例4: 水質異常緊急評估

```python
# 緊急水質評估
user_input = {
    'project_name': '水源水質異常緊急評估',
    'population': 100000,
    'source_type': 'river',
    'timeline': '1個月',
    'project_type': 'water_quality_only'
}
```

### 範例5: 淨水場擴建評估

```python
# 淨水場擴建
user_input = {
    'project_name': '西區淨水場擴建評估',
    'population': 80000,
    'site_area': 30000,
    'expansion_factor': 1.5,
    'budget': 800000000,
    'project_type': 'treatment_only'
}
```

---

## 輸出說明

### 報告結構

```
1. 封面
2. 摘要
3. 目錄
4. 圖目錄
5. 表目錄
6. 第一章 計畫概述
7. 第二章 現況分析
8. 第三章 水源開發評估
9. 第四章 輸水系統規劃
10. 第五章 水質評估
11. 第六章 淨水場規劃
12. 第七章 整體規劃
13. 第八章 財務分析
14. 第九章 結論與建議
15. 附錄
```

### 交付物

- 完整評估報告（PDF）
- 執行摘要（PDF）
- 簡報檔案（PowerPoint）
- 工程概算表（Excel）
- 圖檔資料（CAD/PDF）

---

## 擴展開發

### 新增專業Agent

```python
from agents.agent_definitions import BaseAgent, AgentRole

class NewExpertAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            agent_id="agent_008",
            agent_name="新專家Agent",
            role=AgentRole.NEW_ROLE
        )
    
    def analyze(self, input_data, context=None):
        # 實現分析邏輯
        pass
```

### 自訂工作流程

```python
# 修改工作流程
workflow = {
    'phases': [
        {
            'phase_id': 'custom_phase',
            'name': '自訂階段',
            'agents': ['agent_001', 'agent_002'],
            'type': 'parallel',
            'dependencies': []
        }
    ]
}
```

---

## 技術文件

詳細的系統架構與技術文件請參考：

- [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) - 系統架構詳細說明
- [agents/agent_definitions.py](agents/agent_definitions.py) - Agent定義
- [workflows/orchestrator.py](workflows/orchestrator.py) - 協調器實現

---

## 常見問題

### Q: 系統支援哪些水源類型？

A: 系統支援地表水（河川、湖泊、水庫）和地下水兩大類水源。

### Q: 可以調整Agent的參數嗎？

A: 可以，透過user_input傳入相關參數即可自訂分析條件。

### Q: 輸出報告的格式可以自訂嗎？

A: 目前支援JSON格式輸出，可進一步轉換為PDF、Word等格式。

### Q: 系統可以處理多大規模的專案？

A: 系統設計可處理服務人口1,000至1,000,000人的供水系統評估。

---

## 授權條款

[待補充]

---

## 聯絡資訊

[待補充]

---

## 版本紀錄

| 版本 | 日期 | 說明 |
|------|------|------|
| 1.0.0 | 2024-XX-XX | 初始版本 |

---

**本系統由 AI 智能團隊開發維護**
